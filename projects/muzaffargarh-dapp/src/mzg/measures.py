"""Adaptation measures: turn measure codes into parameter edits over time."""
from __future__ import annotations

import copy

from .config import get_dotted, set_dotted

OPS = {
    "mul": lambda old, x: old * x,
    "add": lambda old, x: old + x,
    "set": lambda old, x: x,
}


def apply_effects(p: dict, effects: list[dict]) -> dict:
    """Return a copy of p with the measure effects applied."""
    p = copy.deepcopy(p)
    for eff in effects:
        old = get_dotted(p, eff["param"])
        set_dotted(p, eff["param"], OPS[eff["op"]](old, eff["value"]))
    return p


def schedule(measures, measure_cfg: dict, base_year: int) -> list[tuple[int, str]]:
    """Normalise measures to a sorted list of (effective_year, code).

    `measures` is a list of codes (decided in the base year) or of (code, decision_year)
    pairs. A measure takes effect at decision_year + lead_time_years.
    """
    out = []
    for m in measures or []:
        code, decided = (m, base_year) if isinstance(m, str) else m
        if code not in measure_cfg:
            raise KeyError(f"Unknown measure: {code}")
        out.append((int(decided) + int(measure_cfg[code]["lead_time_years"]), code))
    return sorted(out)


def yearly_params(base_p: dict, measures, measure_cfg: dict, years: list[int]) -> dict[int, dict]:
    """Parameter set in force in each year. Snapshots are shared between years with no change."""
    sched = schedule(measures, measure_cfg, years[0])
    current, i, out = base_p, 0, {}
    for t in years:
        while i < len(sched) and sched[i][0] <= t:
            current = apply_effects(current, measure_cfg[sched[i][1]]["effects"])
            i += 1
        out[t] = current
    return out
