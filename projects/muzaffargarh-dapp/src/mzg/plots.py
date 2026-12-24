"""Figures. Every function saves a PNG and returns the path."""
from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

LABELS = {"water_sr": "Water", "food_sr": "Food", "energy_sr": "Energy"}


def sufficiency(results: dict[str, pd.DataFrame], path: Path | str) -> Path:
    """One panel per resource; one line per scenario. results: {scenario label: model output}."""
    fig, axes = plt.subplots(1, 4, figsize=(16, 4), constrained_layout=True)
    obj = next(iter(results.values())).attrs.get("objectives", {})
    for ax, col in zip(axes[:3], LABELS):
        for label, df in results.items():
            ax.plot(df.index, df[col], label=label)
        ax.axhline(1.0, color="grey", lw=0.8, ls=":")
        if obj.get(f"{col}_min") is not None:
            ax.axhline(obj[f"{col}_min"], color="red", lw=1, ls="--", label="objective")
        ax.set_title(f"{LABELS[col]} supply / need")
        ax.set_xlabel("Year")
    ax = axes[3]
    for label, df in results.items():
        ax.plot(df.index, df["gw_depth_m"], label=label)
    if obj.get("gw_depth_max_m") is not None:
        ax.axhline(obj["gw_depth_max_m"], color="red", lw=1, ls="--")
    ax.invert_yaxis()
    ax.set_title("Water table depth (m)")
    ax.set_xlabel("Year")
    axes[0].legend(fontsize=8)
    fig.suptitle("Current policy: supply / need by resource, and water table depth")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


SHORT_NAMES = {
    "M0": "Current policy", "M1": "Canal & watercourse lining", "M2": "Drip / sprinkler",
    "M3": "Solar pump safeguards", "M4": "Crop shift to maize", "M5": "Groundwater regulation",
    "M6": "Managed aquifer recharge", "M7": "Close wheat yield gap", "M8": "Heat-tolerant wheat",
    "M9": "Cut post-harvest losses",
}
PATH_COLOURS = ["#1b6ca8", "#d1495b", "#2a9d8f", "#e9a03b", "#7b5ea7", "#5c8001"]


def pathways_map(panels: list[dict], cfg: dict, path: Path | str, legend: bool = True,
                 small: float = 8, figsize: tuple | None = None, suptitle: bool = True,
                 xlabel: str | None = None,
                 gap_label: str = "adaptation gap:\nobjective missed,\nno measure in force yet") -> Path:
    """DAPP metro map. panels: [{"title", "m0_sell_by", "pathways": [{"decisions", "sell_by",
    "label"}]}]. A pathway runs on the current-policy line, moves to each measure's line when it is
    in force (transfer station), and ends with a bar at its sell-by year (arrow if it lasts).
    legend=False and a larger `small` font for slides (the scorecard then goes on the slide)."""
    base, end = cfg["district"]["base_year"], cfg["district"]["end_year"]
    used = ["M0"] + sorted({c for p in panels for pw in p["pathways"] for c, _ in pw["decisions"]})
    y = {c: i for i, c in enumerate(used)}
    fig, axes = plt.subplots(len(panels), 1, figsize=figsize or (15, 3.4 + 2.5 * len(panels)),
                             constrained_layout=True)
    axes = np.atleast_1d(axes)
    leads = cfg["measures"]
    for ax, panel in zip(axes, panels):
        for c in used:
            ax.axhline(y[c], color="#d9d9d9", lw=1, zorder=0)
        m0 = panel["m0_sell_by"]
        first_in_force = min(min(d + leads[c]["lead_time_years"] for c, d in pw["decisions"])
                             for pw in panel["pathways"])
        if m0 is not None and first_in_force > m0:
            ax.axvspan(m0, first_in_force, color="#d1495b", alpha=0.08, zorder=0)
            ax.text((m0 + first_in_force) / 2, len(used) - 0.55,
                    gap_label,
                    ha="center", va="bottom", fontsize=small, color="#a33")
        ax.plot([base, m0], [y["M0"], y["M0"]], color="black", lw=3, solid_capstyle="butt")
        ax.plot([m0], [y["M0"]], marker="|", ms=18, mew=3, color="black")
        n = len(panel["pathways"])
        for i, pw in enumerate(panel["pathways"]):
            col = PATH_COLOURS[i % len(PATH_COLOURS)]
            off = (i - (n - 1) / 2) * 0.09
            xs, ys, line = [base], [y["M0"] + off], "M0"
            stations, decisions = [], []
            in_force = [(min(d + leads[c]["lead_time_years"], end), c) for c, d in pw["decisions"]]
            for code, decided in pw["decisions"]:
                # the line the route is on when the decision is taken
                on = ([c for t_, c in in_force if t_ <= decided] or ["M0"])[-1]
                decisions.append((decided, y[on] + off))
            for code, decided in pw["decisions"]:
                t = min(decided + leads[code]["lead_time_years"], end)
                xs += [t, t]
                ys += [y[line] + off, y[code] + off]
                stations.append((t, y[code] + off))
                line = code
            stop = pw["sell_by"] if pw["sell_by"] is not None else end
            xs.append(stop)
            ys.append(y[line] + off)
            ax.plot(xs, ys, color=col, lw=2.6, label=pw["label"], solid_joinstyle="round")
            ax.plot(*zip(*stations), "o", ms=7, mfc="white", mec=col, mew=2)
            ax.plot(*zip(*decisions), "D", ms=5, color=col)
            if pw["sell_by"] is None:
                ax.annotate("", xy=(end + 1.5, y[line] + off), xytext=(end, y[line] + off),
                            arrowprops=dict(arrowstyle="->", color=col, lw=2))
            else:
                ax.plot([stop], [y[line] + off], marker="|", ms=16, mew=3, color=col)
        ax.set_yticks(range(len(used)), [f"{c}  {SHORT_NAMES.get(c, c)}" for c in used])
        last = max((pw["sell_by"] or end) for pw in panel["pathways"])
        ax.set_xlim(base - 1, min(end + 2, last + 8))
        ax.set_ylim(-0.6, len(used) - 0.4)
        ax.invert_yaxis()
        ax.set_title(panel["title"], loc="left", fontsize=small + 3)
        ax.grid(axis="x", color="#eeeeee")
        if legend:
            ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=small, framealpha=0.95,
                      title="Pathway: sell-by (central) |\nMonte Carlo median (10-90%)", title_fontsize=small)
    axes[-1].set_xlabel(xlabel or "Year    ◆ decision   ○ measure in force (after its lead time)   "
                                  "| tipping point: an objective is no longer met")
    if suptitle:
        fig.suptitle("Adaptation pathways map, greater Muzaffargarh (DAPP; objectives in config/objectives.yaml)",
                     fontsize=small + 4)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=160)
    plt.close(fig)
    return path


def tipping_distribution(ens_by_measure: dict[str, pd.DataFrame], end_year: int, path: Path | str) -> Path:
    """Box plot of first tipping year per measure; runs that never tip are plotted at end_year + 1."""
    fig, ax = plt.subplots(figsize=(9, 4), constrained_layout=True)
    labels, data = [], []
    for code, ens in ens_by_measure.items():
        labels.append(code)
        data.append(ens["tp_first"].fillna(end_year + 1).astype(float).values)
    ax.boxplot(data, vert=False, tick_labels=labels)
    ax.axvline(end_year, color="black", lw=0.8, ls="--")
    ax.set_xlabel("First adaptation tipping point (year)")
    ax.set_title("First tipping point per measure (Monte Carlo runs)")
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
