# Atmospheric water harvesting in Pakistan: data and code

Supports the term paper on Gwadar, Thar (Mithi) and the Soon Valley (Naushera).

## How to run
Python 3 with numpy and pandas (and matplotlib for scripts 6 and 7). From this folder, in this order:

    python scripts/1_water_energy_emissions.py   # water, electricity, emissions (needs data/raw)
    python scripts/2_costs.py                    # cost per litre: central, best and low-water cases
    python scripts/3_local_air.py                # effect of large-scale use on local air
    python scripts/4_lab_check.py                # model against published laboratory points
    python scripts/5_decision_tests.py           # 81 emission and 270 decision-gate combinations
    python scripts/6_seasonal_figure.py          # Figure S1, drawn from the model output
    python scripts/7_paper_figures.py            # key figure and Figures 1-4, drawn from the report's tables

## Data
`data/raw`: hourly NASA POWER data (MERRA-2 weather, CERES sunlight), 1 January 2020 to 31 December 2024,
43,848 hours per site, downloaded 24 December 2026 from https://power.larc.nasa.gov.
Grid points: Gwadar 25.12 N 62.33 E; Thar 24.74 N 69.80 E; Soon Valley 32.57 N 72.15 E.
`data/processed`: daily values made from the hourly files by script 1.

## What this is
A rebuild of the project's models from the equations and inputs in the project report. It was written with
Claude (Anthropic) and is not the original model code. Files in `results` compare the two.

| Result | Agreement with the project report |
|---|---|
| Average water output | within 0.12 litres a day |
| Central cost per litre | within 2% |
| Emissions, Systems A and B | within about 10% |
| Pass/fail result for all 18 options | identical |
| Best-case and low-water costs | within 14% |

## Inputs the report did not state
- Compressor power: 0.606 kW, chosen because it reproduces the report's laboratory predictions.
- Silica-gel condenser temperature: mean air temperature, 07:00 to 18:59.
- Yearly upkeep: 2% of panel, 0.5% of inverter, 0% of battery and 2% of silica-gel hardware cost, chosen
  because they best reproduce the report's central costs. Agreement for Systems B and C is therefore partly fitted.
- Emissions from making the machines: 100 kg CO2e over 20 years.
- The four inputs varied in the 81 emission combinations and the ten prices in the 270 gate combinations.

## Not included
The multi-criteria scores behind Figure 4 (right) and the report's 20,000 random weightings. The report gives
only the totals, not the individual scores, so they cannot be rebuilt.

All results are model predictions. No device was built and nothing was measured at the sites.
