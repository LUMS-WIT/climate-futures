# usage: python3 project_outputs/run_scenarios.py LEVER BASE_SCENARIO [OUT_NAME]
import sys, numpy as np, pandas as pd
from message_ix_models.project.nest_pakistan.config import load_config, open_platform
from message_ix_models.project.nest_pakistan.workflow import load, solve

AREA = {"12|PAKISTAN":.99,"13|PAKISTAN":.54,"14|PAKISTAN":.95,"15|PAKISTAN":1.0,
        "16|PAKISTAN":.96,"18|PAKISTAN":.48,"20|PAKISTAN":.32}
CORE = ["12|PAKISTAN","14|PAKISTAN","15|PAKISTAN","16|PAKISTAN"]
PUMP = ["extract_groundwater","extract_gw_fossil","irrigation_gw_diversion","smart_irrigation_gw_diversion"]
LIFT = ["extract_groundwater","extract_gw_fossil"]
GWA_PER_M = 0.0091 * 1e6 / 8.76e9      # +1 m lift (30% pump efficiency) in GWa per MCM

cen = pd.read_csv("project_outputs/node_census_shares.csv").set_index("node")
OFF_CEN = 1 - cen["electric_pct"]/100

SCEN = {
 "OFF_25": dict(off=.25), "OFF_50": dict(off=.50), "OFF_90": dict(off=.90),
 "OFF_CENSUS": dict(off="census"),
 "CAP_F0": dict(cap="F0"),
 "OFF_90_CAP_F0": dict(off=.90, cap="F0"),
 "OFF_90_FREEZE": dict(off=.90, cap="FREEZE", mult=1.0),
 "DEEP_10": dict(deep=10), "DEEP_25": dict(deep=25),
 "OFF_90_DEEP_25": dict(off=.90, deep=25),
}
lever, base_name = sys.argv[1], sys.argv[2]
out_name = sys.argv[3] if len(sys.argv) > 3 else lever
sp = SCEN[lever]
strip = lambda col: col.str.replace(r"^B", "", regex=True)

cfg = load_config(None, []); mp = open_platform(cfg)
base = load(mp, cfg, base_name)
s = base.clone(scenario=out_name, keep_solution=False)
s.check_out()

# ---- electricity coefficients -------------------------------------------
df = s.par("input", filters={"technology": PUMP, "commodity": "electr"})
node = strip(df.node_loc); old = df.value.copy(); new = old.copy()
w = node.map(AREA).fillna(0)
if sp.get("deep"):
    m = df.technology.isin(LIFT)
    new[m] = new[m] + sp["deep"] * GWA_PER_M * w[m]
if sp.get("off") is not None:
    o = node.map(OFF_CEN).fillna(0) if sp["off"] == "census" else sp["off"]
    new = new * (1 - w * o)
chg = ~np.isclose(new, old)
if chg.any():
    df["value"] = new
    print("mean coefficient before/after (changed rows):")
    print(pd.DataFrame({"before": old[chg], "after": new[chg], "tech": df.technology[chg]}).groupby("tech").mean())
    s.add_par("input", df[chg])

# ---- extraction caps (Punjab core only) ----------------------------------
def bounds(tech, value_fn):
    o = s.par("output", filters={"technology": tech})
    o = o[strip(o.node_loc).isin(CORE)][["node_loc","technology","year_act","mode","time","unit"]].drop_duplicates()
    o["value"] = value_fn(o); return o

if sp.get("cap"):
    b = [bounds("extract_gw_fossil", lambda o: 0.0)]
    if sp["cap"] == "FREEZE":
        a = base.var("ACT", filters={"technology": "extract_groundwater"})
        a = a[strip(a.node_loc).isin(CORE)]
        a = a.groupby(["node_loc","year_act","mode","time"], as_index=False).lvl.sum()
        y0 = 2025 if 2025 in a.year_act.values else a.year_act.min()
        ref = a[a.year_act == y0][["node_loc","mode","time","lvl"]]
        o = bounds("extract_groundwater", lambda o: 0.0).drop(columns="value")
        o = o.merge(ref, on=["node_loc","mode","time"])
        o["value"] = o.pop("lvl") * 1.001 * sp.get("mult", 1.0)
        b.append(o)
    for x in b:
        print("cap", x.technology.iloc[0], "rows:", len(x)); s.add_par("bound_activity_up", x)

s.commit(f"{lever}: {sp}")
solve(s, cfg)
mp.close_db()
print("DONE", out_name)
