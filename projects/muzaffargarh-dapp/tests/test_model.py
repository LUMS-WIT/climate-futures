import copy
import os
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mzg import load_config, run, tipping_points  # noqa: E402
from mzg.energy import kwh_per_m3  # noqa: E402
from mzg.measures import schedule  # noqa: E402
from mzg.montecarlo import latin_hypercube  # noqa: E402


@pytest.fixture(scope="module")
def cfg():
    return load_config()


def test_runs_full_horizon(cfg):
    df = run(cfg)
    d = cfg["district"]
    assert df.index[0] == d["base_year"] and df.index[-1] == d["end_year"]
    assert df[["water_sr", "food_sr", "energy_sr"]].notna().all().all()


def test_pumping_energy_physics():
    # lifting 1 m3 by 1 m at 100% efficiency = 9810 J = 0.002725 kWh
    assert kwh_per_m3(1.0, 1.0) == pytest.approx(0.002725, rel=1e-3)


def test_more_people_less_food_per_person(cfg):
    c2 = copy.deepcopy(cfg)
    c2["district"]["population"]["base"] *= 1.5
    assert run(c2)["food_sr"].iloc[0] < run(cfg)["food_sr"].iloc[0]


def test_hotter_scenario_not_better(cfg):
    mid, hot = run(cfg, "SSP2-4.5"), run(cfg, "SSP5-8.5")
    assert hot["food_sr"].iloc[-1] <= mid["food_sr"].iloc[-1]


def test_groundwater_bucket_closes(cfg):
    df = run(cfg)
    sy = cfg["district"]["groundwater"]["specific_yield"]
    area = cfg["district"]["area_km2"] * 1e6
    dd = df["gw_depth_m"].diff().iloc[1]
    assert dd == pytest.approx(df["net_abstraction_m3"].iloc[0] / (area * sy))


def test_pumping_cap_respected(cfg):
    cfg = copy.deepcopy(cfg)
    for eff in cfg["measures"]["M5"]["effects"]:
        if eff["param"] == "water.pumping_cap_compliance":
            eff["value"] = 1.0               # full compliance -> hard cap
    df = run(cfg, measures=["M5"])
    start = cfg["district"]["base_year"] + cfg["measures"]["M5"]["lead_time_years"]
    after = df.loc[start:]
    floor = after["domestic_m3"] + after["livestock_m3"]
    assert ((after["pumping_m3"] <= after["recharge_m3"] + 1) | (after["pumping_m3"] <= floor + 1)).all()


def test_solar_safeguards_pump_less(cfg):
    base, safeguarded = run(cfg), run(cfg, measures=["M3"])
    assert safeguarded["pumping_m3"].iloc[-1] < base["pumping_m3"].iloc[-1]


def test_rebound_raises_pumping(cfg):
    c = copy.deepcopy(cfg)
    c["district"]["water"]["pumping_rebound"] = 0.0
    assert run(cfg)["pumping_m3"].iloc[0] > run(c)["pumping_m3"].iloc[0]


def test_measure_lead_time(cfg):
    lead = cfg["measures"]["M1"]["lead_time_years"]
    assert schedule([("M1", 2030)], cfg["measures"], 2023) == [(2030 + lead, "M1")]


def test_partial_compliance_between_none_and_full(cfg):
    start = cfg["district"]["base_year"] + cfg["measures"]["M5"]["lead_time_years"]
    none = run(cfg).loc[start, "pumping_m3"]
    partial = run(cfg, measures=["M5"]).loc[start, "pumping_m3"]
    assert partial <= none


def test_lhs_within_ranges(cfg):
    ranges = cfg["scenarios"]["uncertainty"]
    for d in latin_hypercube(ranges, 50):
        for k, (lo, hi) in ranges.items():
            assert lo <= d[k] <= hi


def test_pathway_ensemble_shape(cfg):
    from mzg.pathways import pathway_ensemble
    r = pathway_ensemble(cfg, ("M3", "M7"), "SSP2-4.5", "medium", n=4, horizon=2040)
    assert r["sell_by_p10"] <= r["sell_by_median"] <= r["sell_by_p90"]
    assert 0.0 <= r["ok_in_2040"] <= 1.0


def test_prim_finds_planted_box():
    import numpy as np
    import pandas as pd
    from mzg.discovery import prim, rank_drivers
    rng = np.random.default_rng(0)
    df = pd.DataFrame({"a": rng.random(400), "b": rng.random(400)})
    bad = df["a"] > 0.7                      # failure depends only on a
    traj = prim(df, ["a", "b"], bad)
    best = max(traj, key=lambda t: t["density"])
    assert best["lo"]["a"] > 0.6 and best["density"] > 0.9
    assert rank_drivers(df.assign(y=-df["a"]), ["a", "b"], "y").iloc[0]["input"] == "a"


def test_drought_shock_deepens_water_table(cfg):
    shocks = {y: {"water.canal_diversion_m3": 0.85} for y in (2030, 2031, 2032, 2033)}
    base, dry = run(cfg), run(cfg, shocks=shocks)
    assert dry.loc[2029, "gw_depth_m"] == pytest.approx(base.loc[2029, "gw_depth_m"])   # no effect before
    assert dry.loc[2034, "gw_depth_m"] > base.loc[2034, "gw_depth_m"]


def test_stress_test_params_exist(cfg):
    from mzg.config import build_params, get_dotted
    p = build_params(cfg, "SSP2-4.5", "medium")
    for name, test in cfg["scenarios"]["stress_tests"].items():
        params = dict(test["shock"])
        for extra in (test.get("extra") or {}).values():
            params.update(extra)
        for key in params:
            get_dotted(p, key)            # raises KeyError if a shock names a missing parameter


def test_costs_cover_all_measures(cfg):
    for m in cfg["measures"]:
        if m == "M0":
            continue
        c = cfg["costs"][m]
        assert c["low_bn"] <= c["cost_bn"] <= c["high_bn"]


def test_spatial_settings_present():
    from mzg.config import load_spatial
    sp = load_spatial()
    assert {"gaul_level2", "utm_crs", "climate_box", "wells_box"} <= set(sp)


def _second_district(tmp_path):
    """A different (synthetic) district config: half the size, other canal supply and depth."""
    import shutil
    import yaml
    src = Path(__file__).resolve().parents[1] / "config"
    dst = tmp_path / "config_other"
    shutil.copytree(src, dst)
    d = yaml.safe_load((dst / "district.yaml").read_text(encoding="utf-8"))
    d["name"] = "Test district (synthetic, for the reuse test)"
    d["area_km2"] = 4000
    d["population"]["base"] = 2_000_000
    for c in d["crops"].values():
        c["area_ha"] = c["area_ha"] * 0.45
    d["water"]["canal_diversion_m3"] = 1.5e9
    d["groundwater"]["depth_base_m"] = 8.0
    d["spatial"]["gaul_level2"] = "Layyah District"
    (dst / "district.yaml").write_text(yaml.safe_dump(d, sort_keys=False), encoding="utf-8")
    return dst


def test_model_runs_for_another_district(tmp_path):
    from mzg.calibration import calibrate_lateral
    from mzg.pathways import evaluate
    other = load_config(_second_district(tmp_path))
    df = run(other)
    assert df["population"].iloc[0] == 2_000_000
    assert df["gw_depth_m"].iloc[0] == 8.0
    lat = calibrate_lateral(other)["lateral_inflow_m3"]
    assert np.isfinite(lat)
    assert "sell_by" in evaluate(other, ("M5", "M7"), "SSP2-4.5", "medium")


def test_scripts_follow_MZG_CONFIG_DIR(tmp_path):
    import subprocess
    other = _second_district(tmp_path)
    root = Path(__file__).resolve().parents[1]
    env = dict(os.environ, MZG_CONFIG_DIR=str(other))
    out = subprocess.run([sys.executable, str(root / "scripts" / "calibrate_groundwater.py")],
                         capture_output=True, text=True, env=env, timeout=120)
    assert out.returncode == 0, out.stderr
    from mzg.config import load_spatial
    assert load_spatial(other)["gaul_level2"] == "Layyah District"


def test_tipping_points_keys(cfg):
    tp = tipping_points(run(cfg))
    assert set(tp) >= {"water_sr", "food_sr", "energy_sr", "gw_depth_m", "gw_decline_m_per_year", "first"}


def test_objectives_drive_tipping(cfg):
    df = run(cfg)
    off = {k: None for k in cfg["objectives"]} | {"window_years": 5}
    assert tipping_points(df, off)["first"] is None            # no objectives -> never tips
    strict = dict(off, food_sr_min=10.0)
    tp = tipping_points(df, strict)
    assert tp["first"] == df.index[0] and tp["first_indicator"] == "food_sr"


def test_measure_judged_from_in_force_year(cfg):
    df = run(cfg, measures=["M4"])
    assert tipping_points(df)["start_year"] == cfg["district"]["base_year"] + cfg["measures"]["M4"]["lead_time_years"]
