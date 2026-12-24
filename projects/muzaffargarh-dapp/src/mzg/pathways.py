"""Pathway generation (DAPP, Haasnoot et al. 2013).

A pathway is a sequence of measures. The first is decided in the base year; each
next one is added when the current combination reaches its tipping point, decided
early enough (tipping year - lead time) to be in force on time. Measures are
cumulative here (add-on); switching away from a measure is a possible extension.

enumerate_pathways scores pathways with central parameter values; pathway_ensemble re-runs a
pathway over Monte Carlo draws (each re-calibrated), so its switch years adapt to each future,
as an adaptive plan would.
"""
from __future__ import annotations

from itertools import permutations

import numpy as np
import pandas as pd

from .calibration import calibrate_lateral
from .model import run
from .montecarlo import latin_hypercube
from .tipping import tipping_points


def evaluate(cfg: dict, sequence: tuple[str, ...], climate: str, population: str,
             overrides: dict | None = None) -> dict:
    base_year = cfg["district"]["base_year"]
    plan = [(sequence[0], base_year)]
    switches = []
    tp = tipping_points(run(cfg, climate, population, plan, overrides))
    for code in sequence[1:]:
        if tp["first"] is None:
            break  # current combination already lasts to the end year; no switch needed
        if tp["first"] <= tp["start_year"] and len(plan) > 1:
            break  # combination fails as soon as it is in force: adding more cannot be timed
        lead = cfg["measures"][code]["lead_time_years"]
        decide = max(base_year, tp["first"] - lead)
        plan.append((code, decide))
        switches.append(tp["first"])
        tp = tipping_points(run(cfg, climate, population, plan, overrides))
    return {
        "pathway": " -> ".join(c for c, _ in plan),
        "n_measures": len(plan),
        "decisions": plan,
        "switch_years": switches,
        "sell_by": tp["first"],
        "fails_on": tp["first_indicator"],
    }


def pathway_ensemble(cfg: dict, sequence: tuple[str, ...], climate: str, population: str,
                     n: int = 200, seed: int = 42, horizon: int = 2050) -> dict:
    """Sell-by year of a pathway across Monte Carlo draws.

    Returns median and 10th/90th percentile sell-by (runs that never tip count as end_year + 1),
    the share of runs still meeting all objectives in `horizon`, and median switch years.
    """
    end = cfg["district"]["end_year"]
    sells, switches = [], []
    for d in latin_hypercube(cfg["scenarios"]["uncertainty"], n, seed):
        d["water.lateral_inflow_m3"] = calibrate_lateral(cfg, climate, population, d)["lateral_inflow_m3"]
        r = evaluate(cfg, tuple(sequence), climate, population, d)
        sells.append(end + 1 if r["sell_by"] is None else r["sell_by"])
        switches.append(r["switch_years"])
    sells = np.array(sells)
    k = max((len(s) for s in switches), default=0)
    med_switch = [float(np.median([s[i] for s in switches if len(s) > i])) for i in range(k)]
    return {
        "pathway": " -> ".join(sequence),
        "sell_by_median": float(np.median(sells)),
        "sell_by_p10": float(np.percentile(sells, 10)),
        "sell_by_p90": float(np.percentile(sells, 90)),
        f"ok_in_{horizon}": float((sells > horizon).mean()),
        "switch_years_median": med_switch,
    }


def enumerate_pathways(cfg: dict, climate: str, population: str, max_length: int = 3,
                       candidates: list[str] | None = None) -> pd.DataFrame:
    candidates = candidates or [m for m in cfg["measures"] if m != "M0"]
    seen, rows = set(), []
    for length in range(1, max_length + 1):
        for seq in permutations(candidates, length):
            r = evaluate(cfg, seq, climate, population)
            if r["pathway"] in seen:  # sequences cut short duplicate shorter ones
                continue
            seen.add(r["pathway"])
            rows.append(r)
    df = pd.DataFrame(rows)
    df["lasts_to_end"] = df["sell_by"].isna()
    return df.sort_values(["lasts_to_end", "sell_by", "n_measures"],
                          ascending=[False, False, True], na_position="first")
