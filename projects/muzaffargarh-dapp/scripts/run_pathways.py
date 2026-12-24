"""Milestone M2 (part 2): enumerate pathways of up to 3 measures (central parameter values).

Usage:  python scripts/run_pathways.py [--climate SSP5-8.5] [--population medium]
Writes: outputs/tables/pathways_<climate>_<pop>.csv
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from mzg import load_config  # noqa: E402
from mzg.pathways import enumerate_pathways  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--climate", default="SSP5-8.5")
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()

    cfg = load_config()
    df = enumerate_pathways(cfg, args.climate, args.population)
    path = ROOT / "outputs" / "tables" / f"pathways_{args.climate}_{args.population}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False)
    print(df[["pathway", "switch_years", "sell_by", "fails_on"]].head(15).to_string(index=False))
    print(f"\n{len(df)} pathways -> {path}")


if __name__ == "__main__":
    main()
