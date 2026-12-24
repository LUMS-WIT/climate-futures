"""Calibrate net lateral inflow so the base year reproduces the observed water table trend.

Bucket model: depth change = (pumping - recharge) / (area * specific yield).
Recharge is linear in water.lateral_inflow_m3, so one step solves it exactly
(as long as no pumping cap is active in the base year).
"""
from __future__ import annotations

from . import water
from .config import build_params


def calibrate_lateral(cfg: dict, climate: str = "SSP2-4.5", population: str = "medium",
                      overrides: dict | None = None) -> dict:
    p = build_params(cfg, climate, population, overrides)
    # The observed trend (2007-2019) predates the solar-pump boom, so calibrate with the
    # pumping rebound that applied then, not today's.
    p["water"]["pumping_rebound"] = p["water"]["rebound_during_observed_trend"]
    storage = p["area_km2"] * 1e6 * p["groundwater"]["specific_yield"]
    w = water.balance(p, p["population"]["base"], dT=0.0, frac=0.0)
    target_net = p["groundwater"]["observed_trend_m_per_year"] * storage
    lateral_now = p["water"]["lateral_inflow_m3"]
    return {
        "lateral_inflow_m3": lateral_now + (w["net_abstraction_m3"] - target_net),
        "lateral_now_m3": lateral_now,
        "model_trend_now": w["net_abstraction_m3"] / storage,
        "observed_trend": p["groundwater"]["observed_trend_m_per_year"],
        "pumping_m3": w["pumping_m3"],
        "recharge_m3": w["recharge_m3"],
    }
