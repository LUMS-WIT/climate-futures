"""Recompute every number quoted in the term paper from results/*.csv.

Usage: python src/report_numbers.py
"""
from pathlib import Path
import numpy as np
import pandas as pd

RES = Path(__file__).resolve().parents[1] / "results"
S = pd.read_csv(RES / "summary.csv")
C = pd.read_csv(RES / "capacity_MW.csv").set_index(["run", "period", "tech"]).MW
G = pd.read_csv(RES / "generation_TWh.csv")
s = S.set_index(["run", "period"])


def npv(run):
    return S[S.run == run].npv_busd.iloc[0]


def cum(run):
    return (S[S.run == run].co2_Mt * 5).sum()


print("== Validation (2025 shares, %) ==")
for run in ["VAL_merit", "VAL_contracts", "VAL_calibrated"]:
    g = G[G.run == run].groupby("tech").TWh.sum(); g = g / g.sum() * 100
    print(run, {k: round(v, 1) for k, v in g.items() if v > 0.05})
print("grid EF 2025 calibrated:", round(s.loc[("VAL_calibrated", 2025), "grid_ef_kg_per_kWh"], 3), "kg/kWh (IGCEP FY25: 0.278)")

print("\n== Take-or-pay ==")
for y in (2025, 2030):
    a, b = s.loc[("LC_SSP2", y)], s.loc[("LC_SSP2_nocontracts", y)]
    print(y, "extra annual cost", round(a.annual_cost_busd - b.annual_cost_busd, 2), "bn;",
          "RE share", round(a.re_share, 3), "vs", round(b.re_share, 3), "; CO2", round(a.co2_Mt, 1), "vs", round(b.co2_Mt, 1))
print("NPV difference", round(npv("LC_SSP2") - npv("LC_SSP2_nocontracts"), 2), "bn")

print("\n== Policy comparisons (NPV bn USD 2025-50, cumulative CO2 Mt 2025-50) ==")
for dem in ["SSP3", "SSP2", "SSP5"]:
    for pol in ["LC", "CP", "NDC", "DEEP"]:
        r = f"{pol}_{dem}"
        print(r, round(npv(r), 2), "| cumCO2", round(cum(r)), "| RE2030", round(s.loc[(r, 2030), "re_share"], 3),
              "| CO2 2030", round(s.loc[(r, 2030), "co2_Mt"], 1), "| CO2 2035", round(s.loc[(r, 2035), "co2_Mt"], 1),
              "| CO2 2050", round(s.loc[(r, 2050), "co2_Mt"], 1))
for a, b in [("NDC_SSP2", "CP_SSP2"), ("NDC_SSP2", "LC_SSP2"), ("CP_SSP2", "LC_SSP2"), ("DEEP_SSP2", "NDC_SSP2"),
             ("NDC_SSP3", "CP_SSP3"), ("NDC_SSP5", "CP_SSP5"), ("NDC_SSP2_HEAT", "CP_SSP2_HEAT"), ("NDC_SSP2_ROOF", "CP_SSP2_ROOF"),
             ("NDC_SSP2_slowbuild", "CP_SSP2_slowbuild")]:
    dn, de = npv(a) - npv(b), cum(a) - cum(b)
    print(f"{a} - {b}: dNPV {dn:+.2f} bn ({dn / npv(b) * 100:+.1f}%), dCO2 {de:+.0f} Mt")
print("RE-share shadow price 2030 (USD per MWh of extra RE):", round(s.loc[("NDC_SSP2", 2030), "dual_re_share"] * 1e6, 1))
print("HEAT raises CP NPV by", round(npv("CP_SSP2_HEAT") - npv("CP_SSP2"), 2), "; NDC by", round(npv("NDC_SSP2_HEAT") - npv("NDC_SSP2"), 2))
print("ROOF lowers CP NPV by", round(npv("CP_SSP2") - npv("CP_SSP2_ROOF"), 2))

print("\n== Capacity (MW) ==")
for r in ["CP_SSP2", "NDC_SSP2", "DEEP_SSP2", "CP_SSP2_ROOF", "NDC_SSP2_ROOF"]:
    for y in (2030, 2035, 2050):
        print(r, y, {t: int(round(C[(r, y, t)])) for t in ["solar", "wind", "bess", "ocgt", "ccgt", "coal_imp", "coal_thar", "nuclear"]})

print("\n== Thermal utilisation (existing + new fossil), capacity factor ==")
th = ["coal_imp_ex", "coal_thar_ex", "rlng_ex", "gas_ex", "rfo_ex", "ocgt", "ccgt", "coal_imp", "coal_thar"]
for r in ["CP_SSP2", "CP_SSP2_ROOF", "NDC_SSP2", "NDC_SSP2_ROOF"]:
    g = G[G.run == r].set_index(["period", "tech"]).TWh
    out = {}
    for y in (2030, 2035):
        e = sum(g.get((y, t), 0) for t in th); cap = sum(C.get((r, y, t), 0) for t in th)
        out[y] = round(e * 1e6 / (cap * 8760), 3)
    print(r, out)
for r, y, gw in [("CP_SSP2_ROOF", 2030, 20), ("CP_SSP2_ROOF", 2035, 30)]:
    gtot, re = s.loc[(r, y), "gen_TWh"], s.loc[(r, y), "re_share"]
    roof = gw * 0.17 * 8.76
    print(r, y, "grid RE", round(re, 3), "national RE incl. extra rooftop", round((re * gtot + roof) / (gtot + roof), 3))

print("\n== Deep decarbonisation carbon prices (USD/t) ==")
for r in ["DEEP_SSP3", "DEEP_SSP2", "DEEP_SSP5", "DEEP_SSP2_ROOF"]:
    print(r, s.loc[r].carbon_price_usd_per_t.round(1).to_dict())

mc = RES / "montecarlo.csv"
if mc.exists():
    M = pd.read_csv(mc)
    ok = M[(M.CP_ok == 1) & (M.NDC_ok == 1)].copy()
    ok["d"] = ok.NDC_npv - ok.CP_npv
    print("\n== Monte Carlo ==")
    print("draws", len(M), "both solved", len(ok), "| DEEP solved", int(M.DEEP_ok.sum()))
    print("NDC - CP NPV: median", round(ok.d.median(), 2), "5-95%", np.round(ok.d.quantile([0.05, 0.95]).values, 2),
          "P(NDC cheaper)", round((ok.d < 0).mean(), 3))
    print("LC RE2030 median", round(M.LC_re2030.median(), 3), "5-95%", np.round(M.LC_re2030.quantile([0.05, 0.95]).values, 3),
          "P(LC>=0.60)", round((M.LC_re2030 >= 0.6).mean(), 3))
    print("CO2 2030 CP 5-50-95", np.round(M.CP_co2_2030.quantile([0.05, .5, .95]).values, 1),
          "NDC", np.round(M.NDC_co2_2030.quantile([0.05, .5, .95]).values, 1))
    print("CO2 2050 NDC 5-50-95", np.round(M.NDC_co2_2050.quantile([0.05, .5, .95]).values, 1))
    print("P(new imported coal > 1 GW by 2050 in NDC)", round((M.NDC_coalimp_new2050 > 1000).mean(), 3))
    d = M[M.DEEP_ok == 1]
    for y in (2035, 2040, 2050):
        v = d[f"DEEP_cprice{y}"]
        print(f"DEEP carbon price {y}: 5-50-95", np.round(v.quantile([0.05, .5, .95]).values, 1), "| share > 500:", round((v > 500).mean(), 3))
    print("DEEP - NDC NPV median", round((d.DEEP_npv - d.NDC_npv).median(), 2))
    inputs = [c for c in M.columns[1:15]]
    rho = {k: ok[k].rank().corr(ok.d.rank()) for k in inputs}
    print("Spearman (NDC-CP gap):", {k: round(v, 2) for k, v in sorted(rho.items(), key=lambda x: -abs(x[1]))})

nx = RES / "nexus.csv"
if nx.exists():
    N = pd.read_csv(nx)
    print("\n== Nexus (water Mm3/yr central [low-high]; solar land km2 and % of cultivated area) ==")
    for _, r in N.iterrows():
        print(f"{r.run} {r.period}: water {r.water_Mm3_central:.0f} [{r.water_Mm3_low:.0f}-{r.water_Mm3_high:.0f}] | "
              f"land {r.solar_land_km2_low:.0f}-{r.solar_land_km2_high:.0f} km2 = {r.solar_land_pct_cultivated_low:.2f}-{r.solar_land_pct_cultivated_high:.2f}%")
