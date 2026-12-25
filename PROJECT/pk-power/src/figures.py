"""Make all figures for the term paper from results/*.csv.

Usage: python src/figures.py
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
RES, FIG = ROOT / "results", ROOT / "figures"
FIG.mkdir(exist_ok=True)

# Validated categorical palette (fixed order; dataviz reference palette, light mode)
S1, S2, S3, S4, S5, S6, S7, S8 = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
# technology groups stacked in palette order so adjacent fills are validated pairs
GROUPS = [("Hydro", S1, ["hydro"]), ("Gas (RLNG/local)", S2, ["rlng_ex", "gas_ex", "ccgt", "ocgt"]),
          ("Wind", S3, ["wind", "wind_ex"]), ("Solar", S4, ["solar", "solar_ex"]),
          ("Oil (RFO)", S5, ["rfo_ex"]), ("Bagasse", S6, ["bagasse"]),
          ("Nuclear", S7, ["nuclear", "nuclear_ex"]), ("Coal (Thar + imported)", S8, ["coal_thar", "coal_thar_ex", "coal_imp", "coal_imp_ex"])]
SCEN = {"LC": ("Least cost", S1), "CP": ("IGCEP pace (CP)", S2), "NDC": ("NDC 60% RE", S3), "DEEP": ("Deep decarbonisation", S4)}

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": "#bbbbbb",
                     "axes.labelcolor": TEXT, "xtick.color": TEXT2, "ytick.color": TEXT2,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True,
                     "legend.frameon": False, "figure.dpi": 200})

S = pd.read_csv(RES / "summary.csv"); G = pd.read_csv(RES / "generation_TWh.csv"); C = pd.read_csv(RES / "capacity_MW.csv")
MC = pd.read_csv(RES / "montecarlo.csv") if (RES / "montecarlo.csv").exists() else None
SRC = "Source: PK-POWER model (this study); inputs from IGCEP 2025-35, NEPRA, NDC 3.0."


def grouped_gen(run):
    g = G[G.run == run].pivot(index="period", columns="tech", values="TWh").fillna(0)
    return pd.DataFrame({name: g[[t for t in techs if t in g]].sum(axis=1) for name, _, techs in GROUPS})


def stacked(ax, df, width=3.2, offset=0.0):
    bottom = np.zeros(len(df))
    x = df.index.values + offset
    for name, col, _ in GROUPS:
        ax.bar(x, df[name].values, width, bottom=bottom, color=col, edgecolor="white", linewidth=1.0, label=name)
        bottom += df[name].values
    return bottom


def foot(fig, text=SRC):
    fig.text(0.01, 0.005, text, fontsize=6.5, color=TEXT2, ha="left", va="bottom")


# ---------------- Figure 1: validation ----------------
def fig_validation():
    actual = {"Hydro": 31.44, "Nuclear": 17.66, "Coal (Thar + imported)": 12.23 + 7.13, "Gas (RLNG/local)": 17.48 + 8.82,
              "Wind": 3.02, "Oil (RFO)": 0.41, "Solar": None, "Bagasse": None}
    rows = {"Actual FY25": actual}
    labels = {"VAL_merit": "Merit order only", "VAL_contracts": "+ LNG take-or-pay", "VAL_calibrated": "+ Thar & gas supply limits"}
    for run, lab in labels.items():
        g = grouped_gen(run).loc[2025]; rows[lab] = (g / g.sum() * 100).to_dict()
    cats = ["Hydro", "Nuclear", "Coal (Thar + imported)", "Gas (RLNG/local)", "Wind"]
    fig, ax = plt.subplots(figsize=(7.2, 3.3))
    w = 0.2
    cols = ["#191919", S1, S2, S3]
    for k, (lab, d) in enumerate(rows.items()):
        vals = [d[c] for c in cats]
        ax.bar(np.arange(len(cats)) + (k - 1.5) * w, vals, w * 0.92, color=cols[k], label=lab)
    ax.set_xticks(np.arange(len(cats))); ax.set_xticklabels(cats)
    ax.set_ylabel("Share of 2025 generation (%)")
    # mean absolute error
    maes = []
    for lab in list(labels.values()):
        maes.append(np.mean([abs(rows[lab][c] - actual[c]) for c in cats]))
    ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    ax.set_ylim(0, 42)
    ax.set_xticklabels(["Hydro", "Nuclear", "Coal\n(Thar + imported)", "Gas\n(RLNG + local)", "Wind"])
    foot(fig, "Actual: NEPRA FY2024-25 generation shares (127,159 GWh; solar/bagasse not reported). Model: PK-POWER 2025 dispatch of existing fleet.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig1_validation.png"); plt.close(fig)
    unconstrained = ["Hydro", "Nuclear", "Coal (Thar + imported)", "Wind"]
    maes = dict(zip(labels.values(), maes))
    maes["calibrated_unconstrained_only"] = np.mean([abs(rows["+ Thar & gas supply limits"][c] - actual[c]) for c in unconstrained])
    return maes


# ---------------- Figure 2: CP vs NDC mix + cost/CO2 deltas ----------------
def fig_ndc_vs_cp():
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.9), gridspec_kw={"width_ratios": [1.3, 1]})
    ax = axes[0]
    cp, ndc = grouped_gen("CP_SSP2"), grouped_gen("NDC_SSP2")
    yrs = [2025, 2030, 2035]
    stacked(ax, cp.loc[yrs], width=1.6, offset=-0.9)
    stacked(ax, ndc.loc[yrs], width=1.6, offset=0.9)
    for y in yrs:
        ax.text(y - 0.9, cp.loc[y].sum() + 3, "CP", ha="center", fontsize=7, color=TEXT2)
        ax.text(y + 0.9, ndc.loc[y].sum() + 3, "NDC", ha="center", fontsize=7, color=TEXT2)
    ax.set_xticks(yrs); ax.set_ylabel("Generation (TWh)"); ax.set_title("a  Generation mix, SSP2 demand", loc="left", fontsize=9)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h[:8], l[:8], fontsize=6.5, ncol=4, loc="lower left", bbox_to_anchor=(0.02, 0.04))
    ax.set_ylim(0, 215)
    ax = axes[1]
    runs = [("SSP3", "SSP3"), ("SSP2", "SSP2"), ("SSP5", "SSP5"), ("SSP2 + heat", "SSP2_HEAT"), ("SSP2 + rooftop", "SSP2_ROOF")]
    d_npv, d_co2 = [], []
    for lab, suf in runs:
        a, b = S[S.run == f"NDC_{suf}"], S[S.run == f"CP_{suf}"]
        d_npv.append(a.npv_busd.iloc[0] - b.npv_busd.iloc[0])
        d_co2.append((a.co2_Mt.sum() - b.co2_Mt.sum()) * 5)
    y = np.arange(len(runs))
    ax.barh(y, d_npv, 0.55, color=[S3 if v < 0 else S2 for v in d_npv])
    for yi, v, e in zip(y, d_npv, d_co2):
        ax.text(v + (0.08 if v >= 0 else -0.08), yi, f"{v:+.2f} bn\n({e:+.0f} Mt CO$_2$)", va="center",
                ha="left" if v >= 0 else "right", fontsize=6.5, color=TEXT)
    ax.axvline(0, color="#999999", lw=0.8)
    ax.set_yticks(y); ax.set_yticklabels([r[0] for r in runs]); ax.invert_yaxis()
    ax.set_xlim(-3.4, 2.6)
    ax.set_xlabel("NDC minus CP, NPV 2025-50 (bn USD)")
    ax.set_title("b  NDC cost relative to IGCEP pace", loc="left", fontsize=9)
    foot(fig)
    fig.tight_layout(rect=(0, 0.13, 1, 1)); fig.savefig(FIG / "fig2_ndc_vs_cp.png"); plt.close(fig)
    return dict(zip([r[0] for r in runs], zip(d_npv, d_co2)))


# ---------------- Figure 3: post-2035 rebound and carbon price ----------------
def fig_deep():
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2))
    ax = axes[0]
    for pol in ["LC", "CP", "NDC", "DEEP"]:
        s = S[S.run == f"{pol}_SSP2"]
        lab, col = SCEN[pol]
        ax.plot(s.period, s.co2_Mt, color=col, lw=2, marker="o", ms=4, label=lab,
                ls="--" if pol == "LC" else "-")
    ax.legend(fontsize=6.5, loc="lower left")
    ax.set_xlim(2023.5, 2051.5); ax.set_xticks([2025, 2030, 2035, 2040, 2045, 2050]); ax.set_ylim(0, 56)
    ax.set_ylabel("Power-sector CO$_2$ (Mt/yr)"); ax.set_title("a  Emissions by policy, SSP2", loc="left", fontsize=9)
    if MC is not None:
        for pol in ["CP", "NDC"]:
            for y in (2030, 2035, 2050):
                col = f"{pol}_co2_{y}"
                lo, hi = np.nanpercentile(MC[col], [5, 95])
                ax.vlines(y + (-0.4 if pol == "CP" else 0.4), lo, hi, color=SCEN[pol][1], lw=1.2, alpha=0.8)
        ax.text(0.98, 0.97, "Whiskers: 5-95% Monte Carlo", transform=ax.transAxes, fontsize=6.5, color=TEXT2, ha="right", va="top")
    ax = axes[1]
    for dem, col in [("SSP3", S1), ("SSP2", S2)]:
        s = S[S.run == f"DEEP_{dem}"].dropna(subset=["carbon_price_usd_per_t"])
        ax.plot(s.period, s.carbon_price_usd_per_t, color=col, lw=2, marker="o", ms=4, label=dem + " demand")
    ax.legend(fontsize=6.5, loc="upper left")
    if MC is not None:
        for y in (2035, 2040, 2050):
            v = MC[f"DEEP_cprice{y}"].replace([np.inf], np.nan)
            lo, med, hi = np.nanpercentile(v, [5, 50, 95])
            ax.vlines(y + 0.5, lo, min(hi, 290), color=TEXT2, lw=1.2); ax.plot(y + 0.5, med, "s", color=TEXT2, ms=3)
            if hi > 290:
                ax.annotate(f"95th pct {hi:,.0f}\n(build limits bind)", (y + 0.5, 290), xytext=(y - 6.8, 262),
                            fontsize=6.3, color=TEXT2, arrowprops=dict(arrowstyle="->", color=TEXT2, lw=0.7))
        ax.set_ylim(0, 300)
        ax.text(0.02, 0.80, "Grey: Monte Carlo 5-50-95%", transform=ax.transAxes, fontsize=6.5, color=TEXT2, ha="left")
    ax.set_xlim(2033, 2052); ax.set_xticks([2035, 2040, 2045, 2050])
    ax.set_ylabel("Implied carbon price (USD/tCO$_2$)"); ax.set_title("b  Shadow carbon price of the deep cap", loc="left", fontsize=9)
    foot(fig)
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig3_deep.png"); plt.close(fig)


# ---------------- Figure 4: Monte Carlo ----------------
def fig_mc():
    if MC is None:
        return {}
    ok = MC[(MC.CP_ok == 1) & (MC.NDC_ok == 1)].copy()
    ok["d_npv"] = ok.NDC_npv - ok.CP_npv
    inputs = {"solar_capex_2025": "Solar capex", "wind_capex_2025": "Wind capex", "bess_usd_per_kWh_2025": "Battery cost",
              "coal_imp_capex": "Imported-coal capex", "rlng_mult": "RLNG price", "coal_imp_mult": "Imported-coal price",
              "thar_mult": "Thar coal price", "discount_rate": "Discount rate", "growth_to_2035": "Demand growth",
              "hydro_mult": "Hydro availability", "cooling_uplift": "Cooling demand (heat)", "solar_decline": "Solar cost decline",
              "wind_decline": "Wind cost decline", "bess_decline": "Battery cost decline"}
    rho = {lab: ok[k].rank().corr(ok.d_npv.rank()) for k, lab in inputs.items()}
    rho = pd.Series(rho).sort_values(key=abs, ascending=True).tail(8)
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.2))
    ax = axes[0]
    ax.hist(ok.d_npv, bins=25, color=S3, edgecolor="white", linewidth=1)
    ax.axvline(0, color=TEXT, lw=1)
    p = (ok.d_npv < 0).mean()
    ax.set_xlabel("NDC minus CP: NPV 2025-50 (bn USD)"); ax.set_ylabel("Monte Carlo draws")
    ax.set_title("a  Cost of the NDC across uncertainty", loc="left", fontsize=9)
    ax.text(0.03, 0.95, f"NDC cheaper in {p:.0%} of {len(ok)} draws\nmedian {ok.d_npv.median():+.2f} bn", transform=ax.transAxes,
            ha="left", va="top", fontsize=7, color=TEXT)
    ax = axes[1]
    ax.barh(range(len(rho)), rho.values, 0.6, color=[S1 if v > 0 else S2 for v in rho.values])
    ax.set_yticks(range(len(rho))); ax.set_yticklabels(rho.index, fontsize=7)
    ax.axvline(0, color="#999999", lw=0.8)
    ax.set_xlabel("Spearman rank correlation with NDC-CP cost gap")
    ax.set_title("b  What drives the gap", loc="left", fontsize=9)
    ax.set_xlabel(ax.get_xlabel() + "\n(> 0: input makes the NDC relatively costlier)")
    foot(fig, "Source: PK-POWER Monte Carlo (Latin hypercube, 14 uncertain inputs; ranges in methods note).")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig4_montecarlo.png"); plt.close(fig)
    return dict(p_ndc_cheaper=p, median=ok.d_npv.median(), p5=ok.d_npv.quantile(0.05), p95=ok.d_npv.quantile(0.95), n=len(ok), rho=rho.to_dict())


# ---------------- Key figure ----------------
def fig_key():
    fig, axes = plt.subplots(1, 2, figsize=(7.6, 3.5), gridspec_kw={"width_ratios": [1.35, 1]})
    ax = axes[0]
    ndc = grouped_gen("NDC_SSP2")
    stacked(ax, ndc, width=3.4)
    s = S[S.run == "NDC_SSP2"].set_index("period")
    for y in ndc.index:
        ax.text(y, ndc.loc[y].sum() + 4, f"{s.loc[y, 're_share']:.0%} RE", ha="center", fontsize=6.8, color=TEXT)
    ax.set_xticks(ndc.index); ax.set_ylabel("Generation (TWh)")
    ax.set_title("a  Least-cost path meeting the NDC (SSP2)", loc="left", fontsize=9)
    ax.legend(fontsize=6.3, ncol=2, loc="upper left"); ax.set_ylim(0, 380)
    ax = axes[1]
    for pol in ["CP", "NDC", "DEEP"]:
        ss = S[S.run == f"{pol}_SSP2"]
        lab, col = SCEN[pol]
        ax.plot(ss.period, ss.co2_Mt, color=col, lw=2, marker="o", ms=3.5, label=lab)
        if MC is not None and pol in ("CP", "NDC"):
            for y in (2030, 2035, 2050):
                lo, hi = np.nanpercentile(MC[f"{pol}_co2_{y}"], [5, 95])
                ax.vlines(y + (-0.5 if pol == "CP" else 0.5), lo, hi, color=col, lw=1.2, alpha=0.8)
    ax.legend(fontsize=6.5, loc="lower left")
    ax.set_xlim(2023.5, 2051.5); ax.set_xticks([2025, 2035, 2045]); ax.set_ylim(0, 56)
    ax.set_ylabel("Power-sector CO$_2$ (Mt/yr)")
    ax.set_title("b  Power-sector CO$_2$ by policy (SSP2)", loc="left", fontsize=9)
    foot(fig, SRC + " Whiskers: 5-95% Monte Carlo range.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig0_key.png"); plt.close(fig)


if __name__ == "__main__":
    print("validation MAE", fig_validation())
    print("ndc vs cp", fig_ndc_vs_cp())
    fig_deep(); fig_key()
    print("mc", fig_mc())
