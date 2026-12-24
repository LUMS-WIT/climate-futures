"""Supplementary Figure S1: water by month, and water against solar output by hour.
Run after script 1:   python scripts/6_seasonal_figure.py   (needs matplotlib)"""
import os
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(f"{ROOT}/figures", exist_ok=True)
plt.rcParams.update({"font.family": ["Liberation Sans", "DejaVu Sans"], "font.size": 8.5})
INK, GREY, BLUE, ORANGE, TEAL = "#191919", "#666666", "#257de0", "#d2561a", "#00795f"
m = pd.read_csv(f"{ROOT}/results/monthly_means.csv"); h = pd.read_csv(f"{ROOT}/results/hour_of_day.csv")
fig = plt.figure(figsize=(7.2, 3.5), dpi=300)
a, b = fig.add_axes([.045, .1, .42, .72]), fig.add_axes([.565, .1, .395, .72])
a.axhspan(17, 21, color="#e3e3e3", zorder=0); a.text(12.35, 19, "needs\n17–21 L", fontsize=7.6, color=INK, va="center", ha="right", linespacing=1.05)
for site, col, mk, x, y, t in (("Gwadar", BLUE, "o", 3.2, 23.4, "Gwadar"), ("Thar", ORANGE, "s", 4.6, 13.0, "Thar"), ("Soon Valley", TEAL, "^", 6.6, 9.0, "Soon Valley")):
    d = m[m.site == site]; a.plot(d.month, d.WATER_A_L, color=col, marker=mk, ms=4.5, lw=1.7); a.text(x, y, t, color=col, fontsize=8.5, weight="bold", ha="center" if site == "Gwadar" else "left")
a.set(xlim=(.6, 12.4), ylim=(-.8, 29)); a.set_xticks(range(1, 13), "J F M A M J J A S O N D".split()); a.set_yticks([0, 5, 10, 15, 20, 25])
g = h[h.site == "Gwadar"]
b.plot(g.hour + .5, g.solar_pct, color=ORANGE, lw=1.7, ls=(0, (5, 2))); b.plot(g.hour + .5, g.water_pct, color=BLUE, lw=1.9)
b.text(15.6, 11.4, "solar panel output", color=ORANGE, fontsize=8.5, weight="bold"); b.text(.6, 6.1, "water made", color=BLUE, fontsize=8.5, weight="bold")
b.set(xlim=(0, 24), ylim=(-.4, 16)); b.set_xticks([0, 6, 12, 18, 24], ["midnight", "6 am", "noon", "6 pm", "midnight"]); b.set_yticks([0, 5, 10, 15], ["0", "5%", "10%", "15%"])
for ax in (a, b):
    ax.set_axisbelow(True); ax.grid(axis="y", color="#E4E4E4", lw=.6); ax.tick_params(length=0, colors=GREY, labelsize=8)
    for s in ax.spines.values(): s.set_visible(False)
for x, t, u in ((.005, "One machine rarely meets household need", "Litres per day by month, grid machine, 2020–2024 mean"), (.52, "Panels peak when the machine makes least", "Share of each day's total by hour, Gwadar")):
    fig.text(x, .955, t, fontsize=10, weight="bold", color=INK, va="center"); fig.text(x, .895, u, fontsize=8, color=GREY, va="center")
fig.savefig(f"{ROOT}/figures/figure_S1.png", facecolor="white")
