"""Run all deterministic scenarios and save results to results/.

Usage: python src/run_scenarios.py
"""
import sys, json
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from model import run, ROOT
from scenarios import scenario, CONTRACTS, CALIB_2025, merge

RES = ROOT / "results"
RES.mkdir(exist_ok=True)

RUNS = {
    # validation (2025 dispatch of existing fleet): merit order only vs with RLNG take-or-pay
    "VAL_merit": dict(build=False, periods=[2025]),
    "VAL_contracts": merge(dict(build=False, periods=[2025]), CONTRACTS),
    "VAL_calibrated": merge(dict(build=False, periods=[2025]), CONTRACTS, CALIB_2025),
}
for pol in ["LC", "CP", "NDC", "DEEP"]:
    for dem in ["SSP3", "SSP2", "SSP5"]:
        RUNS[f"{pol}_{dem}"] = scenario(pol, dem)
for pol in ["CP", "NDC"]:
    RUNS[f"{pol}_SSP2_ROOF"] = scenario(pol, "SSP2", roof=True)
    RUNS[f"{pol}_SSP2_HEAT"] = scenario(pol, "SSP2", heat=True)
RUNS["LC_SSP2_nocontracts"] = scenario("LC", "SSP2", min_rlng_share={})
RUNS["DEEP_SSP2_ROOF"] = scenario("DEEP", "SSP2", roof=True)
# robustness: slower utility-solar build limit (10 GW instead of 15 GW per five-year period)
for pol in ["CP", "NDC"]:
    RUNS[f"{pol}_SSP2_slowbuild"] = scenario(pol, "SSP2", max_add_mult={"solar": 2 / 3})


def main():
    caps, gens, sums = [], [], []
    for name, prm in RUNS.items():
        if prm.get("build") is False:
            # validation runs only need the base year; keep full horizon but read 2025
            pass
        try:
            out = run(prm)
        except RuntimeError as e:
            print(name, "FAILED", e)
            continue
        for df, store in ((out["capacity"], caps), (out["generation"], gens), (out["summary"], sums)):
            d = df.copy(); d.insert(0, "run", name); store.append(d)
        s = out["summary"].set_index("period")
        if 2030 not in s.index:
            print(name, out["generation"].round(2).to_string()); continue
        print(f"{name:22s} NPV {out['npv_busd']:6.2f} bn | RE2030 {s.loc[2030,'re_share']:.3f} | "
              f"CO2 2030 {s.loc[2030,'co2_Mt']:5.1f} 2050 {s.loc[2050,'co2_Mt']:5.1f}")
    pd.concat(caps).to_csv(RES / "capacity_MW.csv", index=False)
    pd.concat(gens).to_csv(RES / "generation_TWh.csv", index=False)
    pd.concat(sums).to_csv(RES / "summary.csv", index=False)


if __name__ == "__main__":
    main()
