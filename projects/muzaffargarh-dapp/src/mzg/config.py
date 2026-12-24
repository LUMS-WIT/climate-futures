"""Load YAML configuration and build the parameter dictionary for one run."""
from __future__ import annotations

import copy
import os
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = ROOT / "config"
CONFIG_FILES = ("district", "needs", "scenarios", "measures", "objectives", "costs")


def config_dir_default() -> Path:
    """config/ by default; set MZG_CONFIG_DIR to run every script for another district's config folder."""
    return Path(os.environ.get("MZG_CONFIG_DIR", CONFIG_DIR))


def load_config(config_dir: Path | str | None = None) -> dict:
    """Read the YAML files into one dict keyed by file name."""
    config_dir = Path(config_dir) if config_dir else config_dir_default()
    cfg = {}
    for name in CONFIG_FILES:
        with open(config_dir / f"{name}.yaml", encoding="utf-8") as fh:
            cfg[name] = yaml.safe_load(fh)
    return cfg


def load_spatial(config_dir: Path | str | None = None) -> dict:
    """The district's spatial settings (boundary names, boxes, projection) used by the data scripts."""
    config_dir = Path(config_dir) if config_dir else config_dir_default()
    with open(config_dir / "district.yaml", encoding="utf-8") as fh:
        return yaml.safe_load(fh)["spatial"]


def get_dotted(d: dict, key: str):
    for part in key.split("."):
        d = d[part]
    return d


def set_dotted(d: dict, key: str, value) -> None:
    """Set d['a']['b']['c'] = value for key 'a.b.c'. The path must already exist."""
    parts = key.split(".")
    for part in parts[:-1]:
        d = d[part]
    if parts[-1] not in d:
        raise KeyError(f"Unknown parameter: {key}")
    d[parts[-1]] = value


def build_params(cfg: dict, climate: str, population: str, overrides: dict | None = None) -> dict:
    """Merge district + needs + chosen scenarios, then apply overrides (e.g. Monte Carlo draws)."""
    p = copy.deepcopy(cfg["district"])
    p["needs"] = copy.deepcopy(cfg["needs"])
    p["climate"] = copy.deepcopy(cfg["scenarios"]["climate"][climate])
    p["population"]["growth_end"] = cfg["scenarios"]["population"][population]["growth_end"]
    p["climate_multiplier"] = 1.0
    p["scenario"] = {"climate": climate, "population": population}
    for key, value in (overrides or {}).items():
        set_dotted(p, key, value)
    return p
