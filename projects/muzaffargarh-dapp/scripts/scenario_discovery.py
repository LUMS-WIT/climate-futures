"""Research question 3: which combinations of uncertainties drive the district into insufficiency?

Runs a Latin-hypercube ensemble (inputs and ranges from config/scenarios.yaml, re-calibrated per run)
for current policy and for one pathway, then:
  1. ranks inputs by Spearman correlation with the tipping year;
  2. runs PRIM to find the input ranges under which failure comes EARLY.

Usage:  python scripts/scenario_discovery.py [--n 500] [--climate SSP5-8.5]
Writes: outputs/tables/discovery_drivers.csv, outputs/tables/discovery_prim.csv,
        outputs/figures/discovery_drivers.png
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")  # Windows console: print symbols such as ≤ and →

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg.calibration import calibrate_lateral  # noqa: E402
from mzg.discovery import describe_box, prim, rank_drivers  # noqa: E402
from mzg.montecarlo import latin_hypercube  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

PATHWAY = ("M3", "M7")
# outcome column -> (label, "early failure" rule)
TARGETS = {
    "M0_food_tips": ("Current policy: year food objective fails", lambda s: s <= 2035),
    "M0_depth_tips": ("Current policy: year water table passes depth limit", lambda s: s <= 2040),
    "pathway_sell_by": (f"Pathway {' → '.join(PATHWAY)}: sell-by year", lambda s: s <= 2035),
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=500)
    ap.add_argument("--climate", default="SSP5-8.5")
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()

    cfg = load_config()
    end = cfg["district"]["end_year"]
    ranges = cfg["scenarios"]["uncertainty"]
    inputs = list(ranges)
    rows = []
    for d in latin_hypercube(ranges, args.n, seed=7):
        d = dict(d)
        d["water.lateral_inflow_m3"] = calibrate_lateral(cfg, args.climate, args.population, d)["lateral_inflow_m3"]
        tp = tipping_points(run(cfg, args.climate, args.population, None, d))
        pw = evaluate(cfg, PATHWAY, args.climate, args.population, d)
        rows.append({**{k: d[k] for k in inputs},
                     "M0_food_tips": tp["food_sr"] or end + 1,
                     "M0_depth_tips": tp["gw_depth_m"] or end + 1,
                     "pathway_sell_by": pw["sell_by"] or end + 1})
    ens = pd.DataFrame(rows)

    drivers, boxes = [], []
    for target, (label, rule) in TARGETS.items():
        r = rank_drivers(ens, inputs, target).assign(outcome=target)
        drivers.append(r)
        bad = rule(ens[target])
        traj = prim(ens, inputs, bad)
        # choose the densest box that still covers at least half of the early failures
        ok = [b for b in traj if b["coverage"] >= 0.5]
        box = max(ok, key=lambda b: b["density"]) if ok else traj[0]
        boxes.append({"outcome": target, "label": label, "early_failure_share": round(bad.mean(), 3),
                      "box_density": round(box["density"], 3), "box_coverage": round(box["coverage"], 3),
                      "box_support": round(box["support"], 3),
                      "conditions": "; ".join(describe_box(box, ranges)) or "(no strong restriction)"})
        print(f"\n== {label}  (early = {bad.mean():.0%} of runs)")
        print(r.head(5).to_string(index=False))
        print(f"PRIM box: {boxes[-1]['conditions']}\n  -> {box['density']:.0%} of runs in the box fail early "
              f"(vs {bad.mean():.0%} overall); covers {box['coverage']:.0%} of early failures; {box['support']:.0%} of runs")

    out = ROOT / "outputs"
    drv = pd.concat(drivers)
    drv.to_csv(out / "tables" / "discovery_drivers.csv", index=False)
    pd.DataFrame(boxes).to_csv(out / "tables" / "discovery_prim.csv", index=False)
    ens.to_csv(out / "tables" / f"discovery_ensemble_{args.climate}.csv", index=False)

    fig, axes = plt.subplots(1, len(TARGETS), figsize=(16, 4.5), constrained_layout=True)
    for ax, (target, (label, _)) in zip(axes, TARGETS.items()):
        d = drv[drv["outcome"] == target].head(7).iloc[::-1]
        ax.barh(d["input"], d["spearman_rho"], color=["#d1495b" if v < 0 else "#1b6ca8" for v in d["spearman_rho"]])
        ax.axvline(0, color="black", lw=0.8)
        ax.set_title(label, fontsize=9)
        ax.set_xlabel("Spearman ρ with tipping year (negative = earlier failure)")
    fig.suptitle(f"What drives early failure? {args.n} Monte Carlo runs, {args.climate}", fontsize=11)
    fig.savefig(out / "figures" / "discovery_drivers.png", dpi=150)
    print("\nFigure:", out / "figures" / "discovery_drivers.png")


if __name__ == "__main__":
    main()
