"""Term-paper figures, sized for a 6.5 in text width so that lettering prints at about 8 pt.

Usage:  python scripts/make_paper_figures.py
Writes: outputs/figures/paper/fig1_pathways.png, fig2_sufficiency.png, fig3_drivers.png, fig4_zones.png
Reads:  model runs, outputs/tables/discovery_drivers.csv, outputs/figures/alphaearth_panel.png
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "scripts"))

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

from make_pathways_map import DEFAULT_PATHWAYS  # noqa: E402
from make_slide_figures import LABELS  # noqa: E402
from mzg import load_config, plots, run, tipping_points  # noqa: E402
from mzg.pathways import evaluate  # noqa: E402

OUT = ROOT / "outputs" / "figures" / "paper"
BLUE, ORANGE, RED = "#1B6CA8", "#E07A1F", "#C0392B"
DPI = 300
STYLE = {"font.size": 8.5, "axes.titlesize": 9.5, "axes.labelsize": 8.5, "xtick.labelsize": 8.5,
         "ytick.labelsize": 8.5, "legend.fontsize": 8.5, "figure.facecolor": "white", "axes.facecolor": "white",
         "savefig.facecolor": "white", "text.color": "black", "axes.labelcolor": "black",
         "xtick.color": "black", "ytick.color": "black", "axes.edgecolor": "#444444",
         "axes.spines.top": False, "axes.spines.right": False}


def pathways(cfg):
    seqs = [tuple(p.split(",")) for p in DEFAULT_PATHWAYS.split(";")]
    panels = []
    for climate, warming in (("SSP2-4.5", "moderate warming"), ("SSP5-8.5", "high warming")):
        pws = []
        for seq in seqs:
            r = evaluate(cfg, seq, climate, "medium")
            pws.append({"decisions": r["decisions"], "sell_by": r["sell_by"], "label": " → ".join(seq)})
        m0 = tipping_points(run(cfg, climate, "medium"))["first"]
        panels.append({"title": f"{climate} ({warming})", "m0_sell_by": m0, "pathways": pws})
    strip = 1.05  # inches added below the map for the key
    real = plt.Figure.savefig

    def with_key(self, target, **kw):
        self.canvas.draw()  # settle the constrained layout first
        self.set_layout_engine("none")
        self.set_size_inches(7.2, 6.6 + strip)
        for a in self.axes:
            p = a.get_position()
            f = 6.6 / (6.6 + strip)
            a.set_position([p.x0, p.y0 * f + (1 - f), p.width, p.height * f])
        keys = [Line2D([], [], color=plots.PATH_COLOURS[i], lw=2.6, label=" → ".join(s)) for i, s in enumerate(seqs)]
        keys += [Line2D([], [], color="#444444", marker="D", ms=5, ls="", label="decision"),
                 Line2D([], [], mec="#444444", mfc="white", mew=2, marker="o", ms=7, ls="", label="starts working"),
                 Line2D([], [], color="#444444", marker="|", ms=12, mew=3, ls="", label="objective missed")]
        self.legend(handles=keys, loc="lower center", ncol=4, frameon=False)
        self.text(0.5, 0.098, "How to read: each row is a measure. Follow one colour from left to right. A diamond marks a decision,\n"
                  "a circle the year the measure starts working, and a bar the year an objective is missed and a new\n"
                  "measure is needed. In the shaded years an objective is missed and no new measure is working yet.",
                  ha="center", va="bottom", fontsize=8.5, linespacing=1.35)
        real(self, target, dpi=DPI)

    plt.Figure.savefig = with_key
    try:
        plots.pathways_map(panels, cfg, OUT / "fig1_pathways.png", legend=False, small=8, figsize=(7.2, 6.6),
                           suptitle=False, xlabel=" ", gap_label="adaptation gap")
    finally:
        plt.Figure.savefig = real


def sufficiency(cfg):
    obj = cfg["objectives"]
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.7), constrained_layout=True)
    for climate, col in (("SSP2-4.5", BLUE), ("SSP5-8.5", ORANGE)):
        df = run(cfg, climate, "medium")
        a.plot(df.index, df["food_sr"], color=col, lw=2, label=climate)
        b.plot(df.index, df["gw_depth_m"], color=col, lw=2, label=climate)
    a.axhline(obj["food_sr_min"], color=RED, ls="--", lw=1.2)
    a.text(2070, obj["food_sr_min"] + 0.01, "objective: 0.8", color=RED, ha="right", va="bottom")
    a.set(title="(a) Food: local production / basic need", ylabel="ratio (1.0 = need met)", xlabel="year")
    b.axhline(obj["gw_depth_max_m"], color=RED, ls="--", lw=1.2)
    b.text(2070, obj["gw_depth_max_m"] - 0.4, "objective: 10 m", color=RED, ha="right", va="bottom")
    b.invert_yaxis()
    b.set(title="(b) Depth to the water table", ylabel="metres below ground", xlabel="year")
    a.legend(frameon=False, loc="upper right")
    fig.savefig(OUT / "fig2_sufficiency.png", dpi=DPI)
    plt.close(fig)


def drivers():
    d = pd.read_csv(ROOT / "outputs" / "tables" / "discovery_drivers.csv")
    titles = {"M0_food_tips": "(a) Year food fails", "M0_depth_tips": "(b) Year depth passes 10 m",
              "pathway_sell_by": "(c) Year M3 → M7 fails"}
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.1), constrained_layout=True)
    for ax, (key, title) in zip(axes, titles.items()):
        s = d[d["outcome"] == key].head(4).iloc[::-1]
        ax.barh([LABELS.get(i, i).replace(" ", "\n", 1).replace("solar\npumping rebound", "solar pumping\nrebound") for i in s["input"]], s["spearman_rho"],
                color=[RED if v < 0 else BLUE for v in s["spearman_rho"]])
        ax.axvline(0, color="black", lw=0.8)
        ax.set(xlim=(-1, 1), xticks=[-1, 0, 1], xlabel="rank correlation")
        ax.set_title(title, fontsize=8.5)
    fig.savefig(OUT / "fig3_drivers.png", dpi=DPI)
    plt.close(fig)


def zones():
    img = plt.imread(ROOT / "outputs" / "figures" / "alphaearth_panel.png")
    plt.imsave(OUT / "fig4_zones.png", img[34:])  # drop the working title; the caption carries it


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update(plt.rcParamsDefault)
    matplotlib.use("Agg")
    plt.rcParams.update(STYLE)
    cfg = load_config()
    pathways(cfg)
    sufficiency(cfg)
    drivers()
    zones()
    print("Wrote:", ", ".join(p.name for p in sorted(OUT.glob("*.png"))))


if __name__ == "__main__":
    main()
