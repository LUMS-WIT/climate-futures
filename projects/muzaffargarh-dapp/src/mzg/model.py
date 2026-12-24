"""Yearly sufficiency model: run(cfg, ...) -> DataFrame with one row per year."""
from __future__ import annotations

import pandas as pd

from . import energy, food, water
from .config import build_params
from .measures import apply_effects, schedule, yearly_params


def run(cfg: dict, climate: str = "SSP2-4.5", population: str = "medium",
        measures=None, overrides: dict | None = None, shocks: dict | None = None) -> pd.DataFrame:
    """Simulate base_year..end_year.

    measures: list of codes, or (code, decision_year) pairs; see measures.schedule.
    overrides: {dotted.param: value}, applied before measures (used by Monte Carlo).
    shocks: {year: {dotted.param: multiplier}} for single bad years (drought, flood); the
            model otherwise follows smooth trends with no year-to-year variability.
    """
    base_p = build_params(cfg, climate, population, overrides)
    base, end = base_p["base_year"], base_p["end_year"]
    years = list(range(base, end + 1))
    params = yearly_params(base_p, measures, cfg["measures"], years)

    pop = base_p["population"]["base"]
    depth = base_p["groundwater"]["depth_base_m"]
    rows = []
    for t in years:
        p = params[t]
        if shocks and t in shocks:
            p = apply_effects(p, [{"param": k, "op": "mul", "value": v} for k, v in shocks[t].items()])
        frac = (t - base) / (end - base)
        if t > base:
            g0, g1 = p["population"]["growth_base"], p["population"]["growth_end"]
            pop *= 1 + g0 + (g1 - g0) * frac
        dT = p["climate"]["warming_per_decade_degC"] * p["climate_multiplier"] * (t - base) / 10

        w = water.balance(p, pop, dT, frac)
        f = food.balance(p, pop, dT, w["irrigation_deficit"])
        e = energy.balance(p, pop, t - base, depth, w["pumping_m3"])
        rows.append({"year": t, "population": pop, "warming_degC": dT, "gw_depth_m": depth, **w, **f, **e})

        depth = max(0.0, depth + water.depth_change(p, w["net_abstraction_m3"]))

    df = pd.DataFrame(rows).set_index("year")
    df.attrs["objectives"] = dict(cfg["objectives"])
    # year the last scheduled measure is in force; tipping points are searched from here
    sched = schedule(measures, cfg["measures"], base)
    df.attrs["in_force_year"] = min(max([base] + [y for y, _ in sched]), end)
    return df
