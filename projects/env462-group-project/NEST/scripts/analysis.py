"""Punjab groundwater / irrigation-energy report.  Run from nest-clones/:
   python3 project_outputs/analysis.py LTS_nexus_v2 [other_scenario ...]
First name = baseline. Writes everything into project_outputs/."""
import sys, re, pathlib, pandas as pd
try:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
except Exception:
    plt = None
OUT = pathlib.Path("project_outputs"); OUT.mkdir(exist_ok=True)
PUNJAB = {"12", "14", "15", "16"}   # nodes that are 95-100% Punjab by area (13 is only 54%, 18/20 mixed)
SCEN = sys.argv[1:] or ["LTS_nexus_v2"]; BASE = SCEN[0]
def node_id(n):
    m = re.match(r"B?(\d+)\|PAKISTAN", str(n)); return m.group(1) if m else None
def find(name):
    for root in ["NEST-Pakistan", "message-ix-models-IRB"]:
        for p in pathlib.Path(root).rglob(f"{name}/results_nodes.csv"):
            return p
    sys.exit(f"Could not find results for scenario '{name}'")
rows = []
for s in SCEN:
    p = find(s); print("reading", p)
    d = pd.read_csv(p); d["id"] = d.node.map(node_id); d = d[d.id.isin(PUNJAB)].copy(); d["scenario"] = s; rows.append(d)
d = pd.concat(rows)
FLOW = ["Withdrawal: River", "Withdrawal: Renewable groundwater", "Withdrawal: Fossil groundwater",
        "Withdrawal for: Irrigation", "Irrigation demand unmet", "Electricity for Irrigation supply"]
ts = d[d.indicator.isin(FLOW)].groupby(["scenario", "indicator", "unit", "year"]).value.sum().unstack("indicator").fillna(0)
for c in FLOW:
    if c not in ts: ts[c] = 0.0
ts = ts.reset_index().drop(columns="unit", errors="ignore").groupby(["scenario", "year"]).sum(numeric_only=True).reset_index()
ts["Groundwater total (MCM)"] = ts["Withdrawal: Renewable groundwater"] + ts["Withdrawal: Fossil groundwater"]
ts["Groundwater share of irrigation (%)"] = 100 * ts["Groundwater total (MCM)"] / ts["Withdrawal for: Irrigation"]
ts["Electricity for irrigation (TWh)"] = ts["Electricity for Irrigation supply"] * 8.76
ts["kWh per m3 irrigation water (all sources)"] = ts["Electricity for Irrigation supply"] * 8760 / ts["Withdrawal for: Irrigation"]
ts.round(3).to_csv(OUT / "punjab_timeseries.csv", index=False)
KEY = ["Withdrawal: River", "Withdrawal: Renewable groundwater", "Withdrawal: Fossil groundwater",
       "Groundwater share of irrigation (%)", "Electricity for Irrigation supply", "Electricity for irrigation (TWh)", "Irrigation demand unmet"]
yrs = [y for y in (2025, 2050, 2070) if y in set(ts.year)]
summ = ts[ts.year.isin(yrs)].set_index(["scenario", "year"])[KEY].round(2)
summ.to_csv(OUT / "punjab_summary.csv"); print("\n=== Punjab nodes 12,14,15,16 (MCM/yr, GWa, TWh) ===\n", summ.to_string())
if len(SCEN) > 1:
    b = ts[ts.scenario == BASE].set_index("year")[KEY]
    parts = []
    for s in SCEN[1:]:
        x = ts[ts.scenario == s].set_index("year")[KEY]
        dd = (x - b).dropna(how="all"); dd.columns = [c + " | change vs " + BASE for c in KEY]; dd.insert(0, "scenario", s); parts.append(dd)
    cmp_ = pd.concat(parts).round(3); cmp_.to_csv(OUT / "comparison_vs_baseline.csv"); print("\n=== change vs baseline ===\n", cmp_.loc[cmp_.index.isin(yrs)].to_string())
# accounting scenario: share of irrigation-supply electricity met by off-grid solar (NOT an optimisation run)
b = ts[ts.scenario == BASE].set_index("year"); acc = []
for sh in (0.25, 0.5, 0.75):
    for y in yrs:
        g = b.loc[y, "Electricity for Irrigation supply"]
        acc.append({"solar_share_assumed": sh, "year": y, "baseline_grid_GWa": round(g, 3), "grid_after_GWa": round(g * (1 - sh), 3),
                    "grid_saved_TWh": round(g * sh * 8.76, 2)})
pd.DataFrame(acc).to_csv(OUT / "solar_accounting_scenarios.csv", index=False)
print("\n=== accounting only: if X% of irrigation-supply electricity were off-grid solar ===\n", pd.DataFrame(acc).to_string(index=False))
# input-file context (reads your package data)
W = pathlib.Path("message-ix-models-IRB/message_ix_models/data/water")
try:
    h = pd.read_csv(W / "crops/historical_irrigation_withdrawals_IRB.csv"); h["id"] = h.node.map(node_id); h = h[h.id.isin(PUNJAB)]
    t = h.groupby(["node", "tec"]).value.sum().unstack("tec").fillna(0)
    t["tubewell_share_%"] = 100 * t.get("irrigation_gw_diversion", 0) / (t.sum(axis=1)); t.round(2).to_csv(OUT / "historical_canal_vs_tubewell.csv")
    print("\n=== historical canal vs tubewell split in input data (Punjab nodes) ===\n", t.round(2).to_string())
except Exception as e: print("\n(historical split skipped:", repr(e)[:150], ")")
try:
    g = pd.read_csv(W / "availability/gw_energy_intensity_depth_IRB.csv"); g = g[g.BCU_key.astype(str).str.contains("PAK")]
    g["kWh_per_m3"] = g.GW_per_MCM_per_day * 24 * 1000
    g["physical_min_kWh_per_m3"] = 9.81 * g.table_depth_m / 3600
    g.round(4)[["BCU_key", "table_depth_m", "kWh_per_m3", "physical_min_kWh_per_m3"]].to_csv(OUT / "gw_pumping_energy_check.csv", index=False)
    print("\n=== groundwater pumping energy in input file (compare with physical minimum) ===\n",
          g.round(4)[["BCU_key", "table_depth_m", "kWh_per_m3", "physical_min_kWh_per_m3"]].to_string(index=False))
except Exception as e: print("\n(gw energy check skipped:", repr(e)[:150], ")")
if plt:
    for col, title in [("Groundwater share of irrigation (%)", "Groundwater share of irrigation water"), ("Electricity for Irrigation supply", "Electricity for irrigation supply (GWa)"),
                       ("Withdrawal: Fossil groundwater", "Fossil groundwater (MCM/yr)")]:
        fig, ax = plt.subplots(figsize=(7, 4))
        for s in SCEN: x = ts[ts.scenario == s]; ax.plot(x.year, x[col], marker="o", label=s)
        ax.set_title(title + " - Punjab nodes"); ax.legend(); ax.grid(alpha=.3); fig.tight_layout()
        fig.savefig(OUT / (re.sub(r"\W+", "_", col)[:40] + ".png"), dpi=150); plt.close(fig)
    x = ts[ts.scenario == BASE]; fig, ax = plt.subplots(figsize=(7, 4))
    ax.stackplot(x.year, x["Withdrawal: River"], x["Withdrawal: Renewable groundwater"], x["Withdrawal: Fossil groundwater"], labels=["River/canal", "Renewable groundwater", "Fossil groundwater"])
    ax.set_title(f"Irrigation water sources, Punjab nodes ({BASE})"); ax.set_ylabel("MCM/yr"); ax.legend(loc="upper left"); fig.tight_layout(); fig.savefig(OUT / "baseline_sources.png", dpi=150)
print("\nSaved to", OUT.resolve()); [print(" ", p.name) for p in sorted(OUT.iterdir())]
