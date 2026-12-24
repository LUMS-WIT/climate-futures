"""Compare pathways on cost, robustness and timing (blurb objective 3, research question 4).

Joins the order-of-magnitude measure costs (config/costs.yaml, billion PKR 2024) with the
pathway scorecard (outputs/tables/pathways_scorecard.csv from make_pathways_map.py).

Usage:  python scripts/pathway_costs.py
Writes: outputs/tables/pathway_costs.csv, outputs/figures/pathway_costs.png
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from mzg import load_config  # noqa: E402


def main():
    cfg = load_config()
    costs = cfg["costs"]
    base = cfg["district"]["base_year"]
    score = pd.read_csv(ROOT / "outputs" / "tables" / "pathways_scorecard.csv")
    score = score[~score["pathway"].str.startswith("M0")].copy()

    def total(pathway, key):
        return sum(costs[m][key] for m in pathway.split(" -> "))

    for key, col in (("cost_bn", "cost_bn_pkr2024"), ("low_bn", "cost_low"), ("high_bn", "cost_high")):
        score[col] = score["pathway"].apply(lambda p, k=key: round(total(p, k), 1))
    score["years_until_tip_median"] = score["sell_by_median"] - base
    score["bn_per_year_bought"] = (score["cost_bn_pkr2024"] / score["years_until_tip_median"]).round(2)
    cols = ["climate", "pathway", "cost_bn_pkr2024", "cost_low", "cost_high", "sell_by_central",
            "sell_by_median", "sell_by_p10", "sell_by_p90", "ok_in_2040", "bn_per_year_bought"]
    out = score[cols]
    out.to_csv(ROOT / "outputs" / "tables" / "pathway_costs.csv", index=False)
    pd.set_option("display.width", 200)
    print(out.to_string(index=False))

    measures = pd.DataFrame([{"measure": m, "name": cfg["measures"][m]["name"], **{k: v for k, v in c.items()
                              if k in ("cost_bn", "low_bn", "high_bn", "horizon", "confidence")}}
                             for m, c in costs.items()])
    measures.to_csv(ROOT / "outputs" / "tables" / "measure_costs.csv", index=False)
    print()
    print(measures[["measure", "cost_bn", "low_bn", "high_bn", "confidence"]].to_string(index=False))

    fig, ax = plt.subplots(figsize=(8, 5), constrained_layout=True)
    for climate, marker in (("SSP2-4.5", "o"), ("SSP5-8.5", "s")):
        d = out[out["climate"] == climate]
        ax.errorbar(d["cost_bn_pkr2024"], d["sell_by_median"],
                    xerr=[d["cost_bn_pkr2024"] - d["cost_low"], d["cost_high"] - d["cost_bn_pkr2024"]],
                    yerr=[d["sell_by_median"] - d["sell_by_p10"], d["sell_by_p90"] - d["sell_by_median"]],
                    fmt=marker, capsize=3, alpha=0.8, label=climate)
        for _, r in d.iterrows():
            ax.annotate(r["pathway"].replace(" -> ", "→"), (r["cost_bn_pkr2024"], r["sell_by_median"]),
                        fontsize=7, xytext=(4, 3), textcoords="offset points")
    ax.set_xlabel("Order-of-magnitude cost, billion PKR (2024), with low-high range")
    ax.set_ylabel("Sell-by year: Monte Carlo median (10-90%)")
    ax.set_title("Pathways: cost vs how long they keep objectives met")
    ax.legend()
    fig.savefig(ROOT / "outputs" / "figures" / "pathway_costs.png", dpi=150)
    print("Figure:", ROOT / "outputs" / "figures" / "pathway_costs.png")


if __name__ == "__main__":
    main()
