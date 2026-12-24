"""Stress tests: droughts, floods and the crop-area uncertainty.

The scenario runs follow smooth climate trends. Here, observed bad years are replayed on top
(config/scenarios.yaml -> stress_tests), and the Agricultural Census 2024 crop areas replace the
Crop Reporting Service areas as a sensitivity (-> census_2024_crop_areas).

Usage:  python scripts/stress_tests.py [--climate SSP5-8.5] [--population medium]
Writes: outputs/tables/stress_tests.csv, outputs/figures/stress_tests.png
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg.calibration import calibrate_lateral  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

PATHWAY = ("M3", "M7")


def shocks_for(test: dict) -> dict:
    s = {int(y): dict(test["shock"]) for y in test["years"]}
    for y, extra in (test.get("extra") or {}).items():
        s.setdefault(int(y), {}).update(extra)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--climate", default="SSP5-8.5")
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()
    cfg = load_config()
    end = cfg["district"]["end_year"]

    cases = {"no shock": ({}, None)}
    for name, test in cfg["scenarios"]["stress_tests"].items():
        cases[name] = ({}, shocks_for(test))
    census = dict(cfg["scenarios"]["census_2024_crop_areas"])
    # census areas change irrigation demand too, so re-calibrate the groundwater balance
    census["water.lateral_inflow_m3"] = calibrate_lateral(cfg, args.climate, args.population, census)["lateral_inflow_m3"]
    cases["census 2024 crop areas"] = (census, None)

    rows, series = [], {}
    for name, (overrides, shocks) in cases.items():
        df = run(cfg, args.climate, args.population, None, overrides or None, shocks)
        tp = tipping_points(df)
        pw = evaluate(cfg, PATHWAY, args.climate, args.population, overrides or None)
        # first measure of the pathway alone, under the same shocks
        plan = [(PATHWAY[0], cfg["district"]["base_year"])]
        pw_first = tipping_points(run(cfg, args.climate, args.population, plan, overrides or None, shocks))["first"]
        series[name] = df
        rows.append({
            "case": name,
            "food_sr_2023": round(df["food_sr"].iloc[0], 3),
            "food_sr_2030": round(df.loc[2030, "food_sr"], 3),
            "food_sr_2034": round(df.loc[2034, "food_sr"], 3),
            "gw_depth_2040_m": round(df.loc[2040, "gw_depth_m"], 1),
            "gw_depth_2070_m": round(df.loc[end, "gw_depth_m"], 1),
            "M0_food_tips": tp["food_sr"] or end + 1,
            "M0_depth_tips": tp["gw_depth_m"] or end + 1,
            f"{PATHWAY[0]}_alone_first_tip": pw_first or end + 1,
            f"pathway_{'_'.join(PATHWAY)}_sell_by_without_shocks": pw["sell_by"] or end + 1,
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "outputs" / "tables" / "stress_tests.csv", index=False)
    pd.set_option("display.width", 220)
    print(out.to_string(index=False))

    fig, axes = plt.subplots(1, 2, figsize=(13, 4.2), constrained_layout=True)
    for name, df in series.items():
        axes[0].plot(df.index, df["food_sr"], label=name)
        axes[1].plot(df.index, df["gw_depth_m"], label=name)
    axes[0].axhline(cfg["objectives"]["food_sr_min"], color="red", ls="--", lw=1)
    axes[1].axhline(cfg["objectives"]["gw_depth_max_m"], color="red", ls="--", lw=1)
    axes[1].invert_yaxis()
    axes[0].set_title("Food: local production / need (current policy)")
    axes[1].set_title("Water table depth, m (current policy)")
    axes[0].legend(fontsize=8)
    for ax in axes:
        ax.axvspan(2030, 2034, color="grey", alpha=0.1)
        ax.set_xlabel("Year (shaded: shock years)")
    fig.suptitle(f"Stress tests: observed drought/flood analogues and census crop areas ({args.climate})")
    fig.savefig(ROOT / "outputs" / "figures" / "stress_tests.png", dpi=150)
    print("Figure:", ROOT / "outputs" / "figures" / "stress_tests.png")


if __name__ == "__main__":
    main()
