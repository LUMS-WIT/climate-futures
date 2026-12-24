"""Signposts and trigger values (DAPP).

For each objective that fails under current policy, the measure meant to respond to it must be
DECIDED by (tipping year - lead time). The trigger value is what the monitored signpost reads in
that decision year under current policy: when monitoring shows that value, it is time to decide.

Usage:  python scripts/make_signposts.py [--population medium]
Writes: outputs/tables/signposts_triggers.csv
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402

sys.path.insert(0, str(ROOT / "scripts"))
from make_pathways_map import DEFAULT_PATHWAYS  # noqa: E402  (same pathways as the map)

# objective -> (signpost column, how it is reported, responding measures)
SIGNPOSTS = {
    "gw_decline_m_per_year": ("gw_decline", "water table decline, m/yr (3-yr mean of post-monsoon depth)", ["M3", "M5"]),
    "gw_depth_m": ("gw_depth_m", "post-monsoon depth to water table, m", ["M5", "M1"]),
    "food_sr": ("kcal_per_person_day", "local food-energy production, kcal per person per day", ["M7", "M9", "M8"]),
    "water_sr": ("water_sr", "renewable water / need", ["M1", "M5"]),
}


def annotate(df):
    df = df.copy()
    df["gw_decline"] = df["gw_depth_m"].diff().shift(-1).rolling(3, min_periods=1).mean()
    df["kcal_per_person_day"] = df["food_supply_kcal"] / (df["population"] * 365)
    return df


def pathway_triggers(cfg, sequence, climate, population):
    """Signpost and trigger for every switch in a pathway (same switching rule as pathways.evaluate).

    For each next measure: the objective that the current combination of measures fails, the year
    it fails, the decision year (fail year - lead time of the next measure) and the signpost reading
    in that decision year, from a run of the current combination.
    """
    base = cfg["district"]["base_year"]
    plan, rows = [(sequence[0], base)], []
    df = annotate(run(cfg, climate, population, plan))
    tp = tipping_points(df)
    for step, code in enumerate(list(sequence[1:]) + [None], start=1):
        ind = tp["first_indicator"]
        col, label, _ = SIGNPOSTS.get(ind, (None, ind, None))
        if code is None or tp["first"] is None or (tp["first"] <= tp["start_year"] and len(plan) > 1):
            rows.append({"climate": climate, "pathway": " -> ".join(sequence), "step": step,
                         "next_measure": "(end of pathway: new measure needed)", "fails_on": ind,
                         "fail_year": tp["first"], "decide_by": None, "signpost": label,
                         "trigger_value": None})
            break
        lead = cfg["measures"][code]["lead_time_years"]
        decide = max(base, tp["first"] - lead)
        rows.append({"climate": climate, "pathway": " -> ".join(sequence), "step": step,
                     "next_measure": f"{code} {cfg['measures'][code]['name']}", "fails_on": ind,
                     "fail_year": tp["first"], "decide_by": decide, "signpost": label,
                     "trigger_value": round(df.loc[decide, col], 2) if col else None})
        plan.append((code, decide))
        df = annotate(run(cfg, climate, population, plan))
        tp = tipping_points(df)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--population", default="medium")
    ap.add_argument("--pathways", default=DEFAULT_PATHWAYS, help="';'-separated, e.g. 'M3,M7;M5,M7'")
    args = ap.parse_args()
    cfg = load_config()
    base = cfg["district"]["base_year"]

    # per-pathway triggers (blurb: "signposts and triggers for each pathway")
    prow = []
    for climate in cfg["scenarios"]["climate"]:
        for seq in [tuple(p.split(",")) for p in args.pathways.split(";")]:
            prow += pathway_triggers(cfg, seq, climate, args.population)
    pt = pd.DataFrame(prow)
    pt.to_csv(ROOT / "outputs" / "tables" / "pathway_triggers.csv", index=False)
    pd.set_option("display.width", 240, "display.max_colwidth", 60)
    print(pt[["climate", "pathway", "step", "next_measure", "fails_on", "fail_year", "decide_by",
              "trigger_value"]].to_string(index=False))
    print()

    rows = []
    for climate in cfg["scenarios"]["climate"]:
        df = annotate(run(cfg, climate, args.population))
        tp = tipping_points(df)
        for objective, (col, label, measures) in SIGNPOSTS.items():
            year = tp.get(objective)
            if year is None:
                continue
            for m in measures:
                lead = cfg["measures"][m]["lead_time_years"]
                decide = year - lead
                late = decide < base
                rows.append({
                    "climate": climate, "objective": objective, "tipping_year_current_policy": year,
                    "measure": m, "measure_name": cfg["measures"][m]["name"], "lead_time_years": lead,
                    "decide_by": decide, "already_late": late,
                    "signpost": label,
                    "trigger_value": round(df.loc[max(decide, base), col], 2),
                    "value_in_2023": round(df.loc[base, col], 2),
                })
    out = pd.DataFrame(rows)
    path = ROOT / "outputs" / "tables" / "signposts_triggers.csv"
    out.to_csv(path, index=False)
    pd.set_option("display.width", 220)
    print(out[["climate", "objective", "tipping_year_current_policy", "measure", "lead_time_years",
               "decide_by", "already_late", "trigger_value", "value_in_2023"]].to_string(index=False))
    print("->", path)


if __name__ == "__main__":
    main()
