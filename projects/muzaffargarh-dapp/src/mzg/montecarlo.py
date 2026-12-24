"""Monte Carlo over uncertain parameters (Latin hypercube sampling)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .calibration import calibrate_lateral
from .model import run
from .tipping import tipping_points


def latin_hypercube(ranges: dict[str, list[float]], n: int, seed: int = 42) -> list[dict]:
    """n draws; each parameter's range is split into n strata, one draw per stratum, shuffled."""
    rng = np.random.default_rng(seed)
    cols = {}
    for key, (lo, hi) in ranges.items():
        u = (rng.permutation(n) + rng.random(n)) / n
        cols[key] = lo + u * (hi - lo)
    return [{k: float(v[i]) for k, v in cols.items()} for i in range(n)]


def run_ensemble(cfg: dict, climate: str, population: str, measures=None,
                 n: int = 200, seed: int = 42) -> pd.DataFrame:
    """One row per run: sampled parameters + tipping year per indicator."""
    draws = latin_hypercube(cfg["scenarios"]["uncertainty"], n, seed)
    rows = []
    for i, d in enumerate(draws):
        # every run must reproduce the observed base-year water table trend
        d["water.lateral_inflow_m3"] = calibrate_lateral(cfg, climate, population, d)["lateral_inflow_m3"]
        df = run(cfg, climate, population, measures, overrides=d)
        rows.append({"run": i, **d, **{f"tp_{k}": v for k, v in tipping_points(df).items()}})
    return pd.DataFrame(rows)


def robustness(ens: pd.DataFrame) -> float:
    """Share of runs where no indicator fails before the end year."""
    return float(ens["tp_first"].isna().mean())
