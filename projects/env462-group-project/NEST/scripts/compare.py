import pandas as pd, matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
R = "NEST-Pakistan/NEST_IRB/reports"; BASE = "LTS_nexus_v2"
SC = [BASE,"OFF_25","OFF_50","OFF_90","OFF_CENSUS","CAP_F0","OFF_90_CAP_F0","OFF_90_FREEZE",
      "DEEP_10","DEEP_25","OFF_90_DEEP_25","LTS_nexus_v2_rcp70","OFF_90_R70","OFF_90_CAP_F0_R70"]
AREA = {"12|PAKISTAN":.99,"13|PAKISTAN":.54,"14|PAKISTAN":.95,"15|PAKISTAN":1.0,
        "16|PAKISTAN":.96,"18|PAKISTAN":.48,"20|PAKISTAN":.32}
CORE = ["12|PAKISTAN","14|PAKISTAN","15|PAKISTAN","16|PAKISTAN"]
IND = {"Withdrawal: River":"river","Withdrawal: Renewable groundwater":"renewable_gw",
       "Withdrawal: Fossil groundwater":"fossil_gw","Electricity for Irrigation supply":"elec_GWa",
       "Irrigation demand unmet":"unmet"}
LENS = {"Punjab_core": lambda n: 1.0 if n in CORE else 0,
        "Punjab_weighted": lambda n: AREA.get(n,0),
        "Pakistan": lambda n: 1.0 if n.endswith("PAKISTAN") else 0,
        "Whole_basin": lambda n: 1.0}
rows = []
for s in SC:
    try: d = pd.read_csv(f"{R}/{s}/results_nodes.csv")
    except FileNotFoundError: print("missing", s); continue
    d = d[d.indicator.isin(IND) & d.year.isin([2025,2050,2070])].copy()
    d["node"] = d.node.str.replace(r"^B","",regex=True); d["m"] = d.indicator.map(IND)
    for ln, f in LENS.items():
        d["wv"] = d.value * d.node.map(f)
        g = d.groupby(["year","m"]).wv.sum().unstack()
        g["elec_TWh"] = g.elec_GWa * 8.76
        g["gw_total"] = g.renewable_gw + g.fossil_gw
        g["gw_share_pct"] = 100*g.gw_total/(g.gw_total+g.river)
        g = g.stack().rename("value").reset_index(); g["scenario"]=s; g["lens"]=ln; rows.append(g)
L = pd.concat(rows)
P = L.pivot_table(index=["lens","year","m"], columns="scenario", values="value")
P = P[[c for c in SC if c in P.columns]]
for c in P.columns:
    if c != BASE: P[f"d_{c}"] = P[c] - P[BASE]
P.round(2).to_csv("project_outputs/comparison_all.csv")
keys = ["river","renewable_gw","fossil_gw","gw_share_pct","elec_TWh","unmet"]
for ln in ["Punjab_core","Pakistan"]:
    for y in [2050, 2070]:
        print(f"\n=== {ln} {y} ==="); print(P.loc[(ln,y)].loc[keys, [c for c in P.columns if not c.startswith('d_')]].round(1).to_string())

# accounting vs model saving (Punjab core), solar ladder only
exp = {"OFF_25":.25,"OFF_50":.50,"OFF_90":.90}
print("\n=== model grid saving vs accounting saving (Punjab core, TWh) ===")
for s,o in exp.items():
    if s in P.columns:
        for y in [2025,2050,2070]:
            b = P.loc[("Punjab_core",y,"elec_TWh"),BASE]; mdl = b - P.loc[("Punjab_core",y,"elec_TWh"),s]
            print(s, y, "accounting", round(b*o,2), "model", round(mdl,2), "ratio", round(mdl/(b*o),2))

for y in [2070]:
    x = L[(L.lens=="Punjab_core")&(L.year==y)&L.m.isin(["river","renewable_gw","fossil_gw"])]
    t = x.pivot_table(index="scenario",columns="m",values="value").reindex([c for c in SC if c in x.scenario.unique()])
    t[["river","renewable_gw","fossil_gw"]].plot(kind="bar",stacked=True,figsize=(11,5))
    plt.ylabel("MCM/yr"); plt.title("Punjab core: irrigation water sources, 2070"); plt.tight_layout()
    plt.savefig("project_outputs/fig_sources_2070.png",dpi=150); plt.close()
e = L[(L.lens=="Punjab_core")&(L.m=="elec_TWh")].pivot_table(index="scenario",columns="year",values="value")
e = e.reindex([c for c in SC if c in e.index]); e.plot(kind="bar",figsize=(11,5))
plt.ylabel("TWh/yr"); plt.title("Punjab core: electricity for irrigation supply"); plt.tight_layout()
plt.savefig("project_outputs/fig_electricity.png",dpi=150)
print("\nsaved: comparison_all.csv, fig_sources_2070.png, fig_electricity.png")
