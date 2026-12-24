"""Milestone M1: base-year sufficiency + current-policy projections under 2 climate x 2 population scenarios.

Usage:  python scripts/run_baseline.py
Writes: outputs/tables/baseline_<scenario>.csv, outputs/tables/base_year_summary.csv,
        outputs/figures/sufficiency_current_policy.png
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg import plots  # noqa: E402

TABLES, FIGS = ROOT / "outputs" / "tables", ROOT / "outputs" / "figures"


def main():
    cfg = load_config()
    TABLES.mkdir(parents=True, exist_ok=True)
    results, summary = {}, []
    for climate in cfg["scenarios"]["climate"]:
        for pop in cfg["scenarios"]["population"]:
            label = f"{climate} / pop {pop}"
            df = run(cfg, climate, pop)
            df.to_csv(TABLES / f"baseline_{climate}_{pop}.csv")
            results[label] = df
            summary.append({"scenario": label, **tipping_points(df)})

    base = next(iter(results.values())).iloc[0]
    cols = ["population", "water_sr", "food_sr", "energy_sr", "gw_depth_m",
            "pumping_m3", "recharge_m3", "pumping_energy_gwh", "household_energy_gwh"]
    base[cols].to_frame("base_year").to_csv(TABLES / "base_year_summary.csv")
    pd.DataFrame(summary).to_csv(TABLES / "tipping_points_current_policy.csv", index=False)

    print(f"Base year {base.name}:")
    print(base[cols].to_string(float_format=lambda x: f"{x:,.3g}"))
    print("\nTipping points under current policy:")
    print(pd.DataFrame(summary).to_string(index=False))
    print("\nFigure:", plots.sufficiency(results, FIGS / "sufficiency_current_policy.png"))


if __name__ == "__main__":
    main()
