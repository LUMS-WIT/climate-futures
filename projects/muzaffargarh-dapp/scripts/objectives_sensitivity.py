"""How much do the results depend on the objective thresholds (config/objectives.yaml)?

Objectives are normative (in DAPP they come from decision-makers), so each threshold is varied
across a range and the tipping years are recomputed:
  - current policy (M0): the year that objective fails;
  - two representative pathways: their sell-by year (all objectives, the varied one changed).

Usage:  python scripts/objectives_sensitivity.py [--population medium]
Writes: outputs/tables/objectives_sensitivity.csv, outputs/figures/objectives_sensitivity.png
"""
import argparse
import copy
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

RANGES = {
    "food_sr_min": ("food_sr", [0.6, 0.7, 0.8, 0.9, 1.0], "Food: local production / need ≥"),
    "water_sr_min": ("water_sr", [0.80, 0.85, 0.90, 0.95, 1.0], "Water: renewable / need ≥"),
    "gw_depth_max_m": ("gw_depth_m", [8, 10, 15, 20, 30], "Water table depth ≤ (m)"),
    "gw_decline_max_m_per_year": ("gw_decline_m_per_year", [0.15, 0.20, 0.25, 0.35, 0.55],
                                  "Water table decline ≤ (m/yr)"),
}
PATHWAYS = [("M3", "M7"), ("M5", "M7")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()
    base_cfg = load_config()
    end = base_cfg["district"]["end_year"]

    rows = []
    for key, (indicator, values, _) in RANGES.items():
        for v in values:
            cfg = copy.deepcopy(base_cfg)
            cfg["objectives"][key] = v
            for climate in cfg["scenarios"]["climate"]:
                tp = tipping_points(run(cfg, climate, args.population))
                row = {"objective": key, "threshold": v, "climate": climate,
                       "M0_this_objective_fails": tp[indicator] or end + 1,
                       "M0_first_failure": tp["first"] or end + 1}
                for seq in PATHWAYS:
                    r = evaluate(cfg, seq, climate, args.population)
                    row[f"sell_by {' -> '.join(seq)}"] = r["sell_by"] or end + 1
                rows.append(row)
    df = pd.DataFrame(rows)
    out = ROOT / "outputs"
    df.to_csv(out / "tables" / "objectives_sensitivity.csv", index=False)
    pd.set_option("display.width", 200)
    print(df.to_string(index=False))

    fig, axes = plt.subplots(1, 4, figsize=(17, 4), constrained_layout=True)
    current = base_cfg["objectives"]
    for ax, (key, (_, values, label)) in zip(axes, RANGES.items()):
        d = df[(df["objective"] == key) & (df["climate"] == "SSP5-8.5")]
        ax.plot(d["threshold"], d["M0_this_objective_fails"], "o-", color="black", label="current policy: this objective fails")
        for seq, col in zip(PATHWAYS, ["#1b6ca8", "#d1495b"]):
            ax.plot(d["threshold"], d[f"sell_by {' -> '.join(seq)}"], "s--", color=col, label=f"pathway {' → '.join(seq)}: sell-by")
        ax.axvline(current[key], color="grey", ls=":", lw=1)
        ax.set_xlabel(label)
        ax.set_ylim(2020, end + 3)
        ax.set_title(f"used: {current[key]}", fontsize=9)
    axes[0].set_ylabel("Year (2071 = holds to 2070)")
    axes[0].legend(fontsize=7, loc="upper right")
    fig.suptitle("Sensitivity of tipping years to the objective thresholds (SSP5-8.5, population medium)")
    fig.savefig(out / "figures" / "objectives_sensitivity.png", dpi=150)
    print("Figure:", out / "figures" / "objectives_sensitivity.png")


if __name__ == "__main__":
    main()
