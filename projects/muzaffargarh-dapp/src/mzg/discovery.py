"""Scenario discovery: which uncertain inputs drive early failure (research question 3).

- rank_drivers: Spearman rank correlation between each sampled input and an outcome.
- prim: Patient Rule Induction Method (Friedman & Fisher 1999), as used for scenario discovery
  in robust decision-making (Bryant & Lempert 2010; Kwakkel 2017). It peels a small share of runs
  off one input's range at a time, each time keeping the peel that most raises the share of
  "bad" runs inside the box, and returns the trajectory of boxes.
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def rank_drivers(df: pd.DataFrame, inputs: list[str], outcome: str) -> pd.DataFrame:
    rho = df[inputs + [outcome]].rank().corr().loc[inputs, outcome]
    return (pd.DataFrame({"input": rho.index, "spearman_rho": rho.values})
            .assign(abs_rho=lambda d: d["spearman_rho"].abs())
            .sort_values("abs_rho", ascending=False).drop(columns="abs_rho").reset_index(drop=True))


def prim(df: pd.DataFrame, inputs: list[str], bad: pd.Series, alpha: float = 0.05,
         min_support: float = 0.05) -> list[dict]:
    """Return the peeling trajectory: one dict per box with bounds, coverage, density, support."""
    x = df[inputs].to_numpy(float)
    y = bad.to_numpy(bool)
    total_bad = y.sum()
    inside = np.ones(len(y), bool)
    lo, hi = x.min(axis=0).copy(), x.max(axis=0).copy()
    traj = [_box(lo, hi, inside, y, total_bad, inputs)]
    while inside.mean() > min_support:
        best = None
        for j in range(x.shape[1]):
            vals = x[inside, j]
            for side, q in (("lo", np.quantile(vals, alpha)), ("hi", np.quantile(vals, 1 - alpha))):
                keep = inside & ((x[:, j] >= q) if side == "lo" else (x[:, j] <= q))
                if keep.sum() == inside.sum() or keep.sum() == 0:
                    continue
                dens = y[keep].mean()
                if best is None or dens > best[0]:
                    best = (dens, j, side, q, keep)
        if best is None or best[0] <= y[inside].mean():
            break
        _, j, side, q, inside = best
        if side == "lo":
            lo[j] = q
        else:
            hi[j] = q
        traj.append(_box(lo, hi, inside, y, total_bad, inputs))
    return traj


def _box(lo, hi, inside, y, total_bad, inputs):
    return {"lo": dict(zip(inputs, lo.copy())), "hi": dict(zip(inputs, hi.copy())),
            "support": float(inside.mean()), "density": float(y[inside].mean()) if inside.any() else 0.0,
            "coverage": float(y[inside].sum() / total_bad) if total_bad else 0.0}


def describe_box(box: dict, ranges: dict[str, list[float]], min_cut: float = 0.10) -> list[str]:
    """Inputs whose range was cut by more than min_cut of its full width, as readable conditions."""
    out = []
    for k, (a, b) in ranges.items():
        width = b - a
        lo_cut = (box["lo"][k] - a) / width
        hi_cut = (b - box["hi"][k]) / width
        if lo_cut > min_cut and hi_cut > min_cut:
            out.append(f"{box['lo'][k]:.3g} ≤ {k} ≤ {box['hi'][k]:.3g}")
        elif lo_cut > min_cut:
            out.append(f"{k} ≥ {box['lo'][k]:.3g}")
        elif hi_cut > min_cut:
            out.append(f"{k} ≤ {box['hi'][k]:.3g}")
    return out
