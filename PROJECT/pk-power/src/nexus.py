"""Ex-post water-energy-food nexus accounting (method: 'ex-post accounting' with published
intensity factors, as in Lecture 11 'Pathways and development goals', slide 32).

- Water: operational freshwater consumption of generation = sum_t generation_t x factor_t
  (Macknick et al. 2012). Low/central/high span cooling technologies. Hydropower reservoir
  evaporation is reported separately because it is identical across scenarios (hydro additions are
  exogenous) and its attribution to electricity is contested. Open-cycle gas turbines have no factor
  in the source; their generation is reported so its share can be checked (it is < 0.3%).
- Food/land: land for utility solar = solar generation x land intensity (Ong et al. 2013),
  compared with Pakistan's cultivated area (PBS Agricultural Census 2024).

Usage: python src/nexus.py  -> results/nexus.csv and figures/fig5_nexus.png
"""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
G = pd.read_csv(ROOT / "results" / "generation_TWh.csv")
F = pd.read_csv(ROOT / "data" / "nexus_factors.csv")
GAL_M3 = 0.00378541
ACRE_KM2 = 0.00404686
RUNS = ["CP_SSP2", "NDC_SSP2", "DEEP_SSP2"]
YEARS = [2025, 2030, 2035, 2050]

w = F[F.metric == "water_consumption"].set_index("tech")
land = F[(F.metric == "land_total")].iloc[0]
cult_acres = F[F.metric == "area"].central.iloc[0] * 1e6

rows = []
for r in RUNS:
    g = G[G.run == r].pivot(index="tech", columns="period", values="TWh").fillna(0)
    for y in YEARS:
        rec = dict(run=r, period=y)
        for lvl in ("low", "central", "high"):
            m3 = sum(g.loc[t, y] * 1e6 * w.loc[t, lvl] * GAL_M3 for t in g.index if t in w.index)
            rec[f"water_Mm3_{lvl}"] = m3 / 1e6
        rec["ocgt_share_pct"] = g.loc["ocgt", y] / g[y].sum() * 100 if "ocgt" in g.index else 0.0
        sol_gwh = (g.loc["solar", y] if "solar" in g.index else 0) * 1000 + g.loc["solar_ex", y] * 1000
        for lvl in ("low", "high"):
            acres = sol_gwh * land[lvl]
            rec[f"solar_land_km2_{lvl}"] = acres * ACRE_KM2
            rec[f"solar_land_pct_cultivated_{lvl}"] = acres / cult_acres * 100
        rows.append(rec)
N = pd.DataFrame(rows)
N.to_csv(ROOT / "results" / "nexus.csv", index=False)
print(N.round(3).to_string())

# hydro evaporation (same in every scenario), for context
g = G[G.run == "NDC_SSP2"].pivot(index="tech", columns="period", values="TWh")
for y in (2025, 2035):
    print(f"hydro {y}: {g.loc['hydro', y]:.1f} TWh -> evaporation {g.loc['hydro', y]*1e6*1425*GAL_M3/1e6:.0f}-"
          f"{g.loc['hydro', y]*1e6*18000*GAL_M3/1e6:.0f} Mm3 (median {g.loc['hydro', y]*1e6*4491*GAL_M3/1e6:.0f}); identical across scenarios")

# figure
S1, S2, S3, S4 = "#257de0", "#f47230", "#00b894", "#f2a600"
col = {"CP_SSP2": S2, "NDC_SSP2": S3, "DEEP_SSP2": S4}
lab = {"CP_SSP2": "IGCEP pace (CP)", "NDC_SSP2": "NDC 60% RE", "DEEP_SSP2": "Deep decarbonisation"}
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e6", "axes.axisbelow": True, "legend.frameon": False,
                     "figure.dpi": 200, "xtick.color": "#666666", "ytick.color": "#666666", "axes.edgecolor": "#bbbbbb"})
fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.4))
ax = axes[0]
x = np.arange(len(YEARS)); wd = 0.26
for k, r in enumerate(RUNS):
    d = N[N.run == r].set_index("period").loc[YEARS]
    ax.bar(x + (k - 1) * wd, d.water_Mm3_central, wd * 0.9, color=col[r], label=lab[r])
    ax.errorbar(x + (k - 1) * wd, d.water_Mm3_central,
                yerr=[d.water_Mm3_central - d.water_Mm3_low, d.water_Mm3_high - d.water_Mm3_central],
                fmt="none", ecolor="#444444", lw=0.8, capsize=2)
ax.set_xticks(x); ax.set_xticklabels(YEARS)
ax.set_ylabel("Water consumed (million m$^3$/yr)")
ax.set_title("a  Water: operational consumption", loc="left", fontsize=9)
ax.legend(fontsize=6.5, loc="upper right")
ax = axes[1]
for k, r in enumerate(RUNS):
    d = N[N.run == r].set_index("period").loc[YEARS]
    ax.bar(x + (k - 1) * wd, d.solar_land_pct_cultivated_high, wd * 0.9, color=col[r])
    ax.vlines(x + (k - 1) * wd, d.solar_land_pct_cultivated_low, d.solar_land_pct_cultivated_high, color="#444444", lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(YEARS)
ax.set_ylabel("Utility-solar land, % of cultivated area")
ax.set_title("b  Food: land for solar vs farmland", loc="left", fontsize=9)
fig.text(0.01, 0.005, "Factors: Macknick et al. (2012) water consumption (bars: tower-cooling median; whiskers: range across cooling types; hydropower excluded).\n"
         "Ong et al. (2013) solar land (bar: total area; line: down to direct area). Cultivated area 52.8 M acres (PBS Agricultural Census 2024).",
         fontsize=6, color="#666666", ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.08, 1, 1))
fig.savefig(ROOT / "figures" / "fig5_nexus.png")
