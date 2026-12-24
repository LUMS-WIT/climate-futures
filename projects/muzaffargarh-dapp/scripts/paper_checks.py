"""Extra sensitivity checks reported in the term paper (central parameter values).

1. Agricultural Census 2024 crop areas: does "groundwater first" survive, and which measures then work?
2. First decision taken in 2026 instead of the base year 2023.
3. Solar pumping rebound: when does current policy miss each groundwater objective?

Usage:  python scripts/paper_checks.py
Writes: outputs/tables/paper_checks.csv
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg.calibration import calibrate_lateral  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

KEYS = ["food_sr", "gw_depth_m", "gw_decline_m_per_year", "first"]


def main():
    cfg, rows = load_config(), []

    def add(check, climate, case, tp, rate=None):
        rows.append({"check": check, "climate": climate, "case": case, **{k: tp.get(k) for k in KEYS},
                     "decline_2023_m_per_year": rate})

    def rate(df):
        return round(df["gw_depth_m"].iloc[1] - df["gw_depth_m"].iloc[0], 3)

    for climate in ("SSP2-4.5", "SSP5-8.5"):
        census = dict(cfg["scenarios"]["census_2024_crop_areas"])
        census["water.lateral_inflow_m3"] = calibrate_lateral(cfg, climate, "medium", census)["lateral_inflow_m3"]
        df = run(cfg, climate, "medium", None, census)
        add("census crop areas", climate, "M0", tipping_points(df), rate(df))
        for seq in (("M5", "M7"), ("M3", "M7"), ("M3", "M5")):
            r = evaluate(cfg, seq, climate, "medium", census)
            add("census crop areas", climate, r["pathway"], {"first": r["sell_by"]})
        for start in (2023, 2026):
            plan = [("M5", start), ("M7", 2030 if climate == "SSP2-4.5" else 2029)]
            add("first decision year", climate, f"M5 -> M7 from {start}",
                tipping_points(run(cfg, climate, "medium", plan)))
        for rebound in (0.0, 0.075, 0.15, 0.225):
            df = run(cfg, climate, "medium", None, {"water.pumping_rebound": rebound})
            add("solar rebound", climate, f"M0, rebound {rebound:.1%}", tipping_points(df), rate(df))
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "outputs" / "tables" / "paper_checks.csv", index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
