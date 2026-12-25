"""Additional figures for the term paper: model structure and workflow, capacity build-out and
cost composition, and hourly dispatch on representative days.

Usage: python src/figures_extra.py   (run after run_scenarios.py)
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

sys.path.insert(0, str(Path(__file__).parent))
from figures import S1, S2, S3, S4, S5, S6, S7, S8, TEXT, TEXT2, GROUPS, SCEN, S, C, FIG, foot, SRC
from model import run
from scenarios import scenario

BATT = "#7a7a7a"


# ---------------- Model structure and workflow ----------------
def box(ax, x, y, w, h, text, fc="#f4f6f9", ec="#9aa8b8", fs=7, bold=False, color=TEXT):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.008,rounding_size=0.012",
                                fc=fc, ec=ec, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=color,
            fontweight="bold" if bold else "normal", linespacing=1.25)


def arrow(ax, x0, y0, x1, y1, color="#7d8b99"):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="-|>", color=color, lw=0.9, shrinkA=0, shrinkB=0, mutation_scale=8))


def fig_structure():
    fig = plt.figure(figsize=(7.4, 4.6))
    # (a) reference energy system
    ax = fig.add_axes([0.0, 0.0, 0.64, 0.93]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title("a  Reference energy system of PK-POWER", loc="left", fontsize=9, x=0.02)
    cols = [0.01, 0.22, 0.52, 0.765]
    ax.text(cols[0] + 0.09, 0.95, "Resources", ha="center", fontsize=7.5, color=TEXT2, fontweight="bold")
    ax.text(cols[1] + 0.125, 0.95, "Technologies (17)", ha="center", fontsize=7.5, color=TEXT2, fontweight="bold")
    ax.text(cols[2] + 0.095, 0.95, "Grid", ha="center", fontsize=7.5, color=TEXT2, fontweight="bold")
    ax.text(cols[3] + 0.11, 0.95, "Demand", ha="center", fontsize=7.5, color=TEXT2, fontweight="bold")
    res = [("Indus water", S1), ("Imported LNG", S2), ("Domestic gas", S2), ("Sun", S4), ("Wind", S3),
           ("Furnace oil", S5), ("Bagasse", S6), ("Uranium", S7), ("Thar lignite", S8), ("Imported coal", S8)]
    tec = [("Hydro (existing +\ncommitted dams)", S1), ("RLNG CCGT / OCGT\n(existing + new)", S2), ("Local-gas plants", S2),
           ("Utility solar\n(existing + new)", S4), ("Wind (existing + new)", S3), ("RFO plants", S5),
           ("Bagasse", S6), ("Nuclear (existing + new)", S7), ("Thar coal (ex. + new)", S8), ("Imported coal (ex. + new)", S8)]
    h = 0.072; gap = 0.088
    ys = [0.86 - i * gap for i in range(len(res))]
    for (name, col), y in zip(res, ys):
        box(ax, cols[0], y, 0.18, h, name, fc="white", ec=col, fs=6.3)
    for (name, col), y in zip(tec, ys):
        box(ax, cols[1], y, 0.25, h, name, fc="white", ec=col, fs=5.8)
        arrow(ax, cols[0] + 0.18, y + h / 2, cols[1], y + h / 2)
    gy, gh = 0.36, 0.30
    box(ax, cols[2], gy, 0.19, gh, "Electricity\nhourly balance\n5 rep. days x 24 h\n\n10% reserve\nmargin", fc="#eaf2fc", ec=S1, fs=6.8, bold=False)
    for y in ys:
        arrow(ax, cols[1] + 0.25, y + h / 2, cols[2], gy + gh / 2 + (y - 0.5) * 0.25)
    box(ax, cols[2], 0.13, 0.19, 0.12, "4-hour batteries\n(existing + new)", fc="white", ec=BATT, fs=6.4)
    arrow(ax, cols[2] + 0.07, 0.25, cols[2] + 0.07, gy); arrow(ax, cols[2] + 0.13, gy, cols[2] + 0.13, 0.25)
    box(ax, cols[3], 0.42, 0.215, 0.18, "Grid demand\nSSP3 / SSP2 / SSP5\n(+ rooftop,\nheat stress)", fc="white", ec="#191919", fs=6.2)
    arrow(ax, cols[2] + 0.19, 0.51, cols[3], 0.51)
    box(ax, cols[3], 0.74, 0.215, 0.17, "Policy constraints\nRE share | CO2 cap\nLNG take-or-pay\nbuild pace", fc="#fff6e6", ec=S4, fs=6.2)
    arrow(ax, cols[3] + 0.06, 0.74, cols[2] + 0.15, gy + gh)
    box(ax, cols[3], 0.06, 0.215, 0.28, "Outputs\ncapacity, dispatch,\ncost, CO2;\nduals = carbon &\nRE-target prices;\nwater & land\n(ex post)", fc="#eefaf6", ec=S3, fs=6.0)
    arrow(ax, cols[2] + 0.19, gy + 0.03, cols[3], 0.25)

    # (b) workflow
    ax = fig.add_axes([0.655, 0.0, 0.345, 0.93]); ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    ax.set_title("b  Research workflow", loc="left", fontsize=9, x=0.02)
    steps = [("1  Data", "IGCEP plant tables (48 plants),\nNREL costs, WAPDA dams, NEPRA"),
             ("2  Model", "Least-cost LP, 2025-2050,\n~13,000 variables"),
             ("3  Validation", "Reproduce 2025 dispatch\n(error 5.7 -> 1.1 pts)"),
             ("4  Scenarios", "4 policies x 3 SSPs\n+ 8 stress tests (20 runs)"),
             ("5  Monte Carlo", "300 draws x 4 policies\n= 1,200 optimisations"),
             ("6  Nexus", "Water and land accounting\n(published factors, ranges)"),
             ("7  Governance", "4 findings for the NDC\nand IGCEP")]
    bh, bg = 0.105, 0.132
    for i, (head, body) in enumerate(steps):
        y = 0.86 - i * bg
        fc = "#eaf2fc" if i < 3 else ("#eefaf6" if i < 6 else "#fff6e6")
        ax.add_patch(FancyBboxPatch((0.03, y), 0.94, bh, boxstyle="round,pad=0.008,rounding_size=0.015", fc=fc, ec="#9aa8b8", lw=0.8))
        ax.text(0.07, y + bh * 0.70, head, fontsize=7.2, fontweight="bold", color=TEXT, va="center")
        ax.text(0.07, y + bh * 0.30, body, fontsize=6.0, color=TEXT2, va="center", linespacing=1.15)
        if i < len(steps) - 1:
            arrow(ax, 0.5, y, 0.5, y - (bg - bh))
    fig.savefig(FIG / "fig_structure.png", bbox_inches="tight"); plt.close(fig)


# ---------------- Capacity build-out and cost composition ----------------
def cap_groups(runname):
    c = C[C.run == runname].pivot(index="period", columns="tech", values="MW").fillna(0)
    out = pd.DataFrame({name: c[[t for t in techs if t in c]].sum(axis=1) for name, _, techs in GROUPS})
    out["Batteries"] = c["bess"] if "bess" in c else 0
    return out / 1000


def fig_buildout():
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.5), gridspec_kw={"width_ratios": [1.55, 1]})
    ax = axes[0]
    years = [2030, 2040, 2050]; runs = [("CP_SSP2", "CP"), ("NDC_SSP2", "NDC"), ("DEEP_SSP2", "DEEP")]
    w = 0.26
    for k, (rn, lab) in enumerate(runs):
        g = cap_groups(rn).loc[years]
        x = np.arange(len(years)) + (k - 1) * (w + 0.03)
        bottom = np.zeros(len(years))
        for name, col, _ in GROUPS + [("Batteries", BATT, [])]:
            ax.bar(x, g[name].values, w, bottom=bottom, color=col, edgecolor="white", linewidth=0.8,
                   label=name if k == 0 else None)
            bottom += g[name].values
        for xi, b in zip(x, bottom):
            ax.text(xi, b + 3, lab, ha="center", fontsize=6.3, color=TEXT2)
    ax.set_xticks(range(len(years))); ax.set_xticklabels(years)
    ax.set_ylabel("Installed capacity (GW)")
    ax.set_title("a  Installed capacity, SSP2 demand", loc="left", fontsize=9)
    ax.legend(ncol=3, fontsize=6.5, loc="upper left", bbox_to_anchor=(0.0, -0.1))
    ax.set_ylim(0, ax.get_ylim()[1] * 1.06)
    ax = axes[1]
    s = S.set_index(["run", "period"])
    yrs = [2025, 2030, 2035, 2040, 2045, 2050]
    for k, (rn, lab) in enumerate([("CP_SSP2", "CP"), ("NDC_SSP2", "NDC")]):
        inv = np.array([s.loc[(rn, y), "new_inv_annuity_busd"] for y in yrs])
        fuel = np.array([s.loc[(rn, y), "fuel_vom_busd"] for y in yrs])
        x = np.arange(len(yrs)) + (k - 0.5) * 0.4
        ax.bar(x, fuel, 0.36, color=S8, edgecolor="white", linewidth=0.8, label="Fuel + variable O&M" if k == 0 else None)
        ax.bar(x, inv, 0.36, bottom=fuel, color=S7, edgecolor="white", linewidth=0.8, label="New-build investment + fixed O&M" if k == 0 else None)
        for xi, t in zip(x, fuel + inv):
            ax.text(xi, t + 0.15, lab, ha="center", fontsize=5.6, color=TEXT2, rotation=90, va="bottom")
    ax.set_xticks(range(len(yrs))); ax.set_xticklabels(yrs, fontsize=7.5)
    ax.set_ylabel("Avoidable system cost (bn USD/yr)")
    ax.set_title("b  What the money buys", loc="left", fontsize=9)
    ax.legend(fontsize=6.5, loc="upper left", bbox_to_anchor=(0.0, -0.1))
    ax.set_ylim(0, ax.get_ylim()[1] * 1.12)
    foot(fig, SRC + " Cost excludes sunk capacity payments of existing plants.")
    fig.tight_layout(rect=(0, 0.03, 1, 1)); fig.savefig(FIG / "fig_buildout.png"); plt.close(fig)


# ---------------- Hourly dispatch ----------------
def fig_dispatch():
    r = run(scenario("NDC", "SSP2"))
    hh = r["hourly"]
    hh.to_csv(FIG.parent / "results" / "hourly_NDC_SSP2.csv", index=False)
    fig, axes = plt.subplots(1, 2, figsize=(7.4, 3.3), sharey=True)
    for ax, (p, d, title) in zip(axes, [(2035, "summer_peak", "a  2035, summer-peak day"), (2050, "summer_peak", "b  2050, summer-peak day")]):
        df = hh[(hh.period == p) & (hh.day == d)].sort_values("hour")
        hrs = df.hour.values
        bottom = np.zeros(len(df))
        for name, col, techs in GROUPS:
            v = df[[t for t in techs if t in df]].sum(axis=1).values / 1000
            ax.fill_between(hrs, bottom, bottom + v, step="mid", color=col, lw=0, label=name)
            bottom = bottom + v
        v = df.bess_dis.values / 1000
        ax.fill_between(hrs, bottom, bottom + v, step="mid", color=BATT, lw=0, label="Battery discharge")
        ax.fill_between(hrs, 0, -df.bess_ch.values / 1000, step="mid", color=BATT, alpha=0.45, lw=0, label="Battery charging")
        ax.step(hrs, df.demand.values / 1000, where="mid", color=TEXT, lw=1.4, label="Grid demand")
        ax.set_xlim(-0.5, 23.5); ax.set_xticks([0, 6, 12, 18, 23]); ax.set_xlabel("Hour of day")
        ax.set_title(title, loc="left", fontsize=9)
        ax.axhline(0, color="#999999", lw=0.6)
    axes[0].set_ylabel("Generation (GW)")
    h, l = axes[0].get_legend_handles_labels()
    fig.legend(h, l, ncol=6, fontsize=6.4, loc="lower center", bbox_to_anchor=(0.5, 0.04))
    foot(fig, "Source: PK-POWER, NDC case, SSP2 demand. Generation above the demand line charges the batteries (charging shown below zero).")
    fig.tight_layout(rect=(0, 0.16, 1, 1)); fig.savefig(FIG / "fig_dispatch.png"); plt.close(fig)


if __name__ == "__main__":
    fig_structure(); fig_buildout(); fig_dispatch()
    print("done")
