"""Presentation figures: large type, labelled axes with units, and a source line on each.

Font sizes are set so that text is at least ~24 px once the figure is placed on a 1920x1080 slide
(px on slide = pt / 72 x displayed width / figure width in inches).

Usage:  python scripts/make_slide_figures.py
Writes: outputs/figures/slides/fig_sufficiency.png, fig_pathways.png, fig_drivers.png
        (fig_alphaearth.png is written by alphaearth_zones.py)
Reads:  model runs (src/mzg), outputs/tables/pathways_scorecard.csv, discovery_drivers.csv
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

from make_pathways_map import DEFAULT_PATHWAYS  # noqa: E402
from mzg import load_config, plots, run, tipping_points  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

OUT = ROOT / "outputs" / "figures" / "slides"
INK, SOFT, BLUE, ORANGE, RED = "#14213D", "#5B6475", "#1B6CA8", "#E07A1F", "#C0392B"
BASE = {"font.size": 19, "axes.titlesize": 22, "axes.labelsize": 20, "xtick.labelsize": 19,
        "ytick.labelsize": 19, "legend.fontsize": 19, "axes.edgecolor": SOFT,
        "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK, "text.color": INK,
        "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "#FBFBF8",
        "axes.facecolor": "#FBFBF8", "savefig.facecolor": "#FBFBF8"}
plt.rcParams.update(BASE)


def source(fig, text, size=18):
    fig.text(0.01, 0.012, "Source: " + text, fontsize=size, color=SOFT, ha="left", va="bottom")


def sufficiency(cfg):
    """Displayed at 1600 px wide on the slide: figure 16 in wide -> 19 pt = ~26 px."""
    fig, (a, b) = plt.subplots(1, 2, figsize=(16, 6.4))
    obj = cfg["objectives"]
    for climate, col in (("SSP2-4.5", BLUE), ("SSP5-8.5", ORANGE)):
        df = run(cfg, climate, "medium")
        a.plot(df.index, df["food_sr"], color=col, lw=3.5, label=climate)
        b.plot(df.index, df["gw_depth_m"], color=col, lw=3.5, label=climate)
    a.axhline(obj["food_sr_min"], color=RED, ls="--", lw=2.2)
    a.text(2069, obj["food_sr_min"] + 0.012, "objective 0.8", color=RED, ha="right", va="bottom", fontsize=19)
    a.axhline(1.0, color=SOFT, ls=":", lw=1.5)
    a.set_title("Food: local production ÷ basic need")
    a.set_ylabel("ratio (1.0 = need met)")
    a.set_xlabel("year")
    b.axhline(obj["gw_depth_max_m"], color=RED, ls="--", lw=2.2)
    b.text(2069, obj["gw_depth_max_m"] - 0.5, "10 m pump-switch limit", color=RED, ha="right", va="bottom",
           fontsize=19)
    b.invert_yaxis()
    b.set_title("Water table depth (current policy)")
    b.set_ylabel("metres below ground")
    b.set_xlabel("year")
    a.legend(frameon=False, loc="upper right")
    fig.subplots_adjust(left=0.075, right=0.985, wspace=0.28, bottom=0.26, top=0.9)
    source(fig, "model runs, population medium (UN WPP 2024); inputs: Census 2023, Punjab Development Statistics,\n"
                "World Bank CCKP CMIP6, BGS wells, ADB TA 49048, Agricultural Census 2024")
    fig.savefig(OUT / "fig_sufficiency.png", dpi=150)
    plt.close(fig)


def pathways(cfg):
    """Displayed at 1226 px wide: figure 12 in wide -> 19 pt = ~27 px."""
    score = pd.read_csv(ROOT / "outputs" / "tables" / "pathways_scorecard.csv")
    climate = "SSP5-8.5"
    m0 = tipping_points(run(cfg, climate, "medium"))["first"]
    pws = []
    for seq in [tuple(p.split(",")) for p in DEFAULT_PATHWAYS.split(";")]:
        r = evaluate(cfg, seq, climate, "medium")
        s = score[(score["climate"] == climate) & (score["pathway"] == " -> ".join(seq))].iloc[0]
        pws.append({"decisions": r["decisions"], "sell_by": r["sell_by"],
                    "label": f"{' → '.join(seq)}: {r['sell_by']}  |  {s['sell_by_median']:.0f} "
                             f"({s['sell_by_p10']:.0f}–{s['sell_by_p90']:.0f})"})
    path = plots.pathways_map([{"title": f"{climate}: current policy misses an objective in {m0}",
                                "m0_sell_by": m0, "pathways": pws}],
                              cfg, OUT / "fig_pathways.png", legend=False, small=18, figsize=(12, 6.4),
                              suptitle=False, xlabel="year", gap_label="adaptation\ngap")
    img = plt.imread(path)
    fig = plt.figure(figsize=(img.shape[1] / 160, img.shape[0] / 160 + 0.4))
    fig.figimage(img, 0, int(0.4 * 160))
    source(fig, "model; 150 Monte Carlo runs per pathway; measures, lead times in config/measures.yaml", size=17)
    fig.savefig(path, dpi=160)
    plt.close(fig)


LABELS = {
    "population.growth_base": "population growth",
    "crops.wheat.heat_sensitivity_per_degC": "wheat heat sensitivity",
    "climate_multiplier": "amount of warming",
    "population.adult_equivalent_factor": "adult-equivalent factor",
    "water.pumping_rebound": "solar pumping rebound",
    "groundwater.specific_yield": "aquifer storage",
    "groundwater.depth_base_m": "starting depth",
    "climate.canal_change_by_end": "upstream canal supply",
    "groundwater.observed_trend_m_per_year": "observed decline trend",
    "water.conveyance_loss": "canal conveyance loss",
}


def drivers():
    """Displayed at 1664 px wide: figure 19 in wide -> 20 pt = ~24 px."""
    d = pd.read_csv(ROOT / "outputs" / "tables" / "discovery_drivers.csv")
    titles = {"M0_food_tips": "When food fails",
              "M0_depth_tips": "When the water table passes 10 m",
              "pathway_sell_by": "How long M3 → M7 lasts"}
    with plt.rc_context({"xtick.labelsize": 20, "ytick.labelsize": 21}):
        fig, axes = plt.subplots(1, 3, figsize=(19, 5.9))
        for ax, (key, title) in zip(axes, titles.items()):
            s = d[d["outcome"] == key].head(4).iloc[::-1]
            names = [LABELS.get(i, i) for i in s["input"]]
            ax.barh(names, s["spearman_rho"], color=[RED if v < 0 else BLUE for v in s["spearman_rho"]])
            ax.axvline(0, color=INK, lw=1)
            ax.set_xlim(-1, 1)
            ax.set_xticks([-1, -0.5, 0, 0.5, 1])
            ax.set_title(title, fontsize=23)
            ax.set_xlabel("rank correlation with year\n(negative = earlier failure)", fontsize=20)
        fig.subplots_adjust(left=0.135, right=0.985, wspace=0.95, bottom=0.3, top=0.88)
        source(fig, "500 Monte Carlo runs, SSP5-8.5; Spearman rank correlation and PRIM", size=20)
        fig.savefig(OUT / "fig_drivers.png", dpi=150, bbox_inches="tight", pad_inches=0.25)
        plt.close(fig)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = load_config()
    sufficiency(cfg)
    drivers()
    pathways(cfg)
    print("Wrote:", ", ".join(p.name for p in sorted(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
