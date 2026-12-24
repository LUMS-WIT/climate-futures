"""Milestone M2 (part 1): Monte Carlo tipping points for each measure on its own.

Usage:  python scripts/run_tipping_points.py [--n 200] [--climate SSP5-8.5] [--population medium]
Writes: outputs/tables/ensemble_<climate>_<pop>.csv, outputs/figures/tipping_<climate>_<pop>.png
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from mzg import load_config, plots  # noqa: E402
from mzg.montecarlo import robustness, run_ensemble  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=200)
    ap.add_argument("--climate", default="SSP5-8.5")
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()

    cfg = load_config()
    end = cfg["district"]["end_year"]
    ens, rows = {}, []
    for code, m in cfg["measures"].items():
        e = run_ensemble(cfg, args.climate, args.population, [code], n=args.n)
        e["measure"] = code
        ens[code] = e
        rows.append({"measure": code, "name": m["name"], "robustness": robustness(e),
                     "median_tipping_year": e["tp_first"].median(),
                     "most_common_failure": e["tp_first_indicator"].mode().iat[0]
                     if e["tp_first_indicator"].notna().any() else None})

    tag = f"{args.climate}_{args.population}"
    out = ROOT / "outputs"
    (out / "tables").mkdir(parents=True, exist_ok=True)
    pd.concat(ens.values()).to_csv(out / "tables" / f"ensemble_{tag}.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))
    print("\nFigure:", plots.tipping_distribution(ens, end, out / "figures" / f"tipping_{tag}.png"))


if __name__ == "__main__":
    main()
