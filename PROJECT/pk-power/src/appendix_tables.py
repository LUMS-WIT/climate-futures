"""Write markdown results tables for the term-paper appendix from results/summary.csv.

Usage: python src/appendix_tables.py > results/appendix_results.md
"""
from pathlib import Path
import pandas as pd

RES = Path(__file__).resolve().parents[1] / "results"
S = pd.read_csv(RES / "summary.csv")
s = S.set_index(["run", "period"])
LAB = {"LC": "Least cost (LC)", "CP": "IGCEP pace (CP)", "NDC": "NDC 60% RE", "DEEP": "Deep decarbonisation"}
rows = []
for dem in ["SSP3", "SSP2", "SSP5"]:
    for pol in ["LC", "CP", "NDC", "DEEP"]:
        rows.append((f"{pol}_{dem}", f"{LAB[pol]}, {dem}"))
for r, lab in [("CP_SSP2_ROOF", "CP, SSP2 + rooftop surge"), ("NDC_SSP2_ROOF", "NDC, SSP2 + rooftop surge"),
               ("DEEP_SSP2_ROOF", "DEEP, SSP2 + rooftop surge"), ("CP_SSP2_HEAT", "CP, SSP2 + heat stress"),
               ("NDC_SSP2_HEAT", "NDC, SSP2 + heat stress"), ("CP_SSP2_slowbuild", "CP, SSP2 + slower solar build"),
               ("NDC_SSP2_slowbuild", "NDC, SSP2 + slower solar build"), ("LC_SSP2_nocontracts", "LC, SSP2, no LNG contracts")]:
    rows.append((r, lab))
print("| Run | NPV 2025–50 (bn USD) | Cumulative CO₂ (Mt) | RE share 2030 | CO₂ 2030 (Mt) | CO₂ 2035 (Mt) | CO₂ 2050 (Mt) | RE share 2050 |")
print("|---|---:|---:|---:|---:|---:|---:|---:|")
for r, lab in rows:
    d = S[S.run == r]
    print(f"| {lab} | {d.npv_busd.iloc[0]:.2f} | {(d.co2_Mt * 5).sum():,.0f} | {s.loc[(r, 2030), 're_share']:.0%} | "
          f"{s.loc[(r, 2030), 'co2_Mt']:.1f} | {s.loc[(r, 2035), 'co2_Mt']:.1f} | {s.loc[(r, 2050), 'co2_Mt']:.1f} | {s.loc[(r, 2050), 're_share']:.0%} |")
