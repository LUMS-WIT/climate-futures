"""Pathways map + scorecard (DAPP).

For each climate scenario: enumerate pathways of up to 3 measures with central values, keep the
best few (latest sell-by, distinct), re-run each over Monte Carlo draws for robustness, and draw
the metro map.

Usage:  python scripts/make_pathways_map.py [--top 5] [--n 150] [--population medium]
Writes: outputs/figures/pathways_map.png, outputs/tables/pathways_scorecard.csv
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd  # noqa: E402

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg import plots  # noqa: E402
from mzg.pathways import enumerate_pathways, evaluate, pathway_ensemble  # noqa: E402

SCENARIOS = ["SSP2-4.5", "SSP5-8.5"]
HORIZON = 2040
# The same distinct, policy-relevant pathways in both panels (chosen from the best-ranked ones in
# outputs/tables/pathways_*.csv), so scenarios can be compared. Override with --pathways.
DEFAULT_PATHWAYS = "M3,M7;M5,M7;M1,M3,M7;M5,M9,M7;M8,M5,M7"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pathways", default=DEFAULT_PATHWAYS, help="';'-separated, e.g. 'M3,M7;M5,M7'")
    ap.add_argument("--n", type=int, default=150)
    ap.add_argument("--population", default="medium")
    args = ap.parse_args()
    chosen = [tuple(p.split(",")) for p in args.pathways.split(";")]

    cfg = load_config()
    panels, rows = [], []
    for climate in SCENARIOS:
        table = enumerate_pathways(cfg, climate, args.population)
        table.to_csv(ROOT / "outputs" / "tables" / f"pathways_{climate}_{args.population}.csv", index=False)
        m0 = tipping_points(run(cfg, climate, args.population))["first"]
        pathways = []
        for seq in chosen:
            ens = pathway_ensemble(cfg, seq, climate, args.population, n=args.n, horizon=HORIZON)
            central = evaluate(cfg, seq, climate, args.population)
            label = (f"{' → '.join(seq)}: {central['sell_by'] or '2070+'} | "
                     f"{ens['sell_by_median']:.0f} ({ens['sell_by_p10']:.0f}-{ens['sell_by_p90']:.0f})")
            pathways.append({"decisions": central["decisions"], "sell_by": central["sell_by"], "label": label})
            rows.append({"climate": climate, "population": args.population, "pathway": " -> ".join(seq),
                         "decisions_central": central["decisions"], "sell_by_central": central["sell_by"],
                         "fails_on_central": central["fails_on"], **ens})
        rows.append({"climate": climate, "population": args.population, "pathway": "M0 (current policy)",
                     "sell_by_central": m0})
        panels.append({"title": f"{climate}, population {args.population} "
                                f"(current policy tips in {m0})", "m0_sell_by": m0, "pathways": pathways})

    out = ROOT / "outputs"
    (out / "tables").mkdir(parents=True, exist_ok=True)
    score = pd.DataFrame(rows)
    score.to_csv(out / "tables" / "pathways_scorecard.csv", index=False)
    print(score[["climate", "pathway", "sell_by_central", "sell_by_median", "sell_by_p10", "sell_by_p90",
                 f"ok_in_{HORIZON}", "fails_on_central"]].to_string(index=False))
    print("Figure:", plots.pathways_map(panels, cfg, out / "figures" / "pathways_map.png"))


if __name__ == "__main__":
    main()
