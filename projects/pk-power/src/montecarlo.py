"""Monte Carlo uncertainty analysis for PK-POWER.

Draws N parameter sets (Latin hypercube, seed fixed) and solves LC, CP, NDC and DEEP for each.
Outputs results/montecarlo.csv (one row per draw) used for the robustness section.

Usage: python src/montecarlo.py [N]   (default N = 200; about 20 minutes on 2 cores)
"""
import sys
from pathlib import Path
from multiprocessing import Pool
import numpy as np
import pandas as pd
from scipy.stats import qmc
sys.path.insert(0, str(Path(__file__).parent))
from model import run, ROOT
from scenarios import scenario

# name: (low, high) uniform ranges; see methods note for sources
RANGES = {
    "solar_capex_2025": (380, 600),       # USD/kW (IGCEP 489)
    "solar_decline": (0.38, 0.58),        # 2050 capex as share of 2025: NREL ATB 2024 Advanced-Conservative
    "wind_capex_2025": (850, 1300),       # USD/kW (IGCEP 996)
    "wind_decline": (0.86, 0.96),         # NREL ATB 2024 land-based wind Advanced-Conservative (to 2030)
    "bess_usd_per_kWh_2025": (150, 600),  # BNEF 2025 global turnkey 117 to IGCEP-implied 607 (NREL 2025: 325)
    "bess_decline": (0.34, 1.00),         # NREL 2025 battery update low-high cases (2050 vs 2024)
    "coal_imp_capex": (744, 1600),        # IGCEP brownfield 744 to greenfield
    "rlng_mult": (0.70, 1.40),            # RLNG price multiplier on 12.27 USD/GJ
    "coal_imp_mult": (0.70, 1.40),
    "thar_mult": (0.80, 1.50),
    "discount_rate": (0.07, 0.13),
    "growth_to_2035": (0.026, 0.044),     # SSP3-SSP5 range (IGCEP Low-High)
    "hydro_mult": (0.85, 1.10),
    "cooling_uplift": (0.00, 0.08),
}


def draw(n, seed=562):
    s = qmc.LatinHypercube(d=len(RANGES), seed=seed).random(n)
    lo = np.array([v[0] for v in RANGES.values()]); hi = np.array([v[1] for v in RANGES.values()])
    return pd.DataFrame(lo + s * (hi - lo), columns=list(RANGES))


def to_params(row):
    return dict(
        capex_override={
            "solar": (row.solar_capex_2025, row.solar_capex_2025 * row.solar_decline),
            "wind": (row.wind_capex_2025, row.wind_capex_2025 * row.wind_decline),
            "bess": (4 * row.bess_usd_per_kWh_2025, 4 * row.bess_usd_per_kWh_2025 * row.bess_decline),
            "coal_imp": (row.coal_imp_capex, row.coal_imp_capex),
        },
        fuel_mult={"rlng": row.rlng_mult, "coal_imp": row.coal_imp_mult, "coal_thar": row.thar_mult},
        discount_rate=row.discount_rate,
        growth_to_2035=row.growth_to_2035,
        growth_after_2035=0.85 * row.growth_to_2035,
        hydro_mult=row.hydro_mult,
        cooling_uplift=row.cooling_uplift,
    )


def one(args):
    i, row = args
    prm = to_params(row)
    rec = {"draw": i}
    for pol in ["LC", "CP", "NDC", "DEEP"]:
        dem = scenario(pol, "SSP2")
        dem.update(prm)  # sampled growth overrides SSP2 default
        try:
            out = run(dem)
        except RuntimeError:
            rec[f"{pol}_ok"] = 0
            continue
        s = out["summary"].set_index("period")
        cap = out["capacity"].pivot(index="tech", columns="period", values="MW")
        rec[f"{pol}_ok"] = 1
        rec[f"{pol}_npv"] = out["npv_busd"]
        for y in (2030, 2035, 2050):
            rec[f"{pol}_re{y}"] = s.loc[y, "re_share"]
            rec[f"{pol}_co2_{y}"] = s.loc[y, "co2_Mt"]
        rec[f"{pol}_cumco2"] = float((s.co2_Mt * 5).sum())
        rec[f"{pol}_coalimp_new2050"] = cap.loc["coal_imp", 2050]
        rec[f"{pol}_solar2030"] = cap.loc["solar", 2030]
        rec[f"{pol}_bess2050"] = cap.loc["bess", 2050]
        if pol == "DEEP":
            for y in (2035, 2040, 2050):
                rec[f"DEEP_cprice{y}"] = s.loc[y].get("carbon_price_usd_per_t", np.nan)
    return rec


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    X = draw(n)
    with Pool(2) as pool:
        recs = []
        for k, r in enumerate(pool.imap_unordered(one, list(X.iterrows()))):
            recs.append(r)
            if (k + 1) % 10 == 0:
                print(f"{k + 1}/{n} done", flush=True)
    out = pd.DataFrame(recs).sort_values("draw").set_index("draw")
    X.index.name = "draw"
    X.join(out).to_csv(ROOT / "results" / "montecarlo.csv")
    print("saved", len(out))
