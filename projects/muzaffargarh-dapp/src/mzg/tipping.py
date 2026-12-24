"""Adaptation tipping points: the first year an objective (config/objectives.yaml) is no longer met."""
from __future__ import annotations

import pandas as pd

# indicator column -> objective key, and whether the objective is a minimum or a maximum
CHECKS = {
    "food_sr": ("food_sr_min", "min"),
    "water_sr": ("water_sr_min", "min"),
    "energy_sr": ("energy_sr_min", "min"),
    "gw_depth_m": ("gw_depth_max_m", "max"),
    "gw_decline_m_per_year": ("gw_decline_max_m_per_year", "max"),
}
SMOOTHED = {"food_sr", "water_sr", "energy_sr", "gw_decline_m_per_year"}


def indicators(df: pd.DataFrame, window: int) -> pd.DataFrame:
    """Series checked against objectives; ratios and decline rate as trailing means."""
    out = pd.DataFrame(index=df.index)
    for col in ("food_sr", "water_sr", "energy_sr", "gw_depth_m"):
        out[col] = df[col]
    out["gw_decline_m_per_year"] = df["gw_depth_m"].diff().shift(-1)  # deepening during year t
    for col in SMOOTHED:
        out[col] = out[col].rolling(window, min_periods=1).mean()
    return out


def tipping_points(df: pd.DataFrame, objectives: dict | None = None, from_year: int | None = None) -> dict:
    """First year each objective fails; None if it holds to the end year (or is switched off).

    The search starts at `from_year` (default: the year the last measure came into force),
    so a measure is judged only once it is in place. A tipping year equal to the start
    year means the objective is already missed when the measure arrives.
    """
    obj = objectives or df.attrs["objectives"]
    start = from_year if from_year is not None else df.attrs.get("in_force_year", df.index[0])
    # smooth only over years when the measure is in force, so earlier years don't count against it
    ind = indicators(df.loc[start:], obj.get("window_years", 5))

    out = {}
    for col, (key, kind) in CHECKS.items():
        limit = obj.get(key)
        if limit is None:
            out[col] = None
            continue
        s = ind[col].dropna()
        failing = s[s < limit] if kind == "min" else s[s > limit]
        out[col] = int(failing.index[0]) if len(failing) else None
    found = {k: y for k, y in out.items() if y is not None}
    out["first"] = min(found.values()) if found else None
    out["first_indicator"] = min(found, key=found.get) if found else None
    out["start_year"] = int(start)
    return out
