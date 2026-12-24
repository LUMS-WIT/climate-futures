"""Calibrate net lateral inflow so the base-year water table trend matches observations.

Usage:  python scripts/calibrate_groundwater.py
Then copy the printed value into config/district.yaml (water.lateral_inflow_m3).
Monte Carlo runs repeat this calibration for every draw (see montecarlo.run_ensemble).
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mzg import load_config  # noqa: E402
from mzg.calibration import calibrate_lateral  # noqa: E402


def main():
    c = calibrate_lateral(load_config())
    print(f"Observed trend:        {c['observed_trend']:+.3f} m/yr (positive = deepening)")
    print(f"Model trend now:       {c['model_trend_now']:+.3f} m/yr")
    print(f"Pumping / recharge:    {c['pumping_m3'] / 1e9:.2f} / {c['recharge_m3'] / 1e9:.2f} km3")
    print(f"lateral_inflow_m3 now: {c['lateral_now_m3'] / 1e9:+.3f} km3")
    print(f"lateral_inflow_m3 new: {c['lateral_inflow_m3'] / 1e9:+.3f} km3  <- put this in district.yaml")
    if c["lateral_inflow_m3"] < 0:
        print("Negative = net outflow (to rivers, drains or neighbouring aquifers), or other recharge terms are too high.")


if __name__ == "__main__":
    main()
