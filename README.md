# Indus river dolphin and snow leopard models

Illustrative Monte Carlo models behind the ENGG 562 / ENV 462 term paper on climate change and Pakistan's endangered wildlife. They are not calibrated forecasts; every parameter is an assumption drawn from a stated range.

## Run

    pip install numpy pandas scipy matplotlib
    python3 indus_wildlife_models.py

The script takes about a few seconds and writes, in the folder where it is run:

- `adaptation_scenarios.csv`: 2075 medians and 10–90% ranges for each scenario
- `sensitivity_ranking.csv`: snow leopard one-at-a-time sensitivity
- `dolphin_sensitivity_oat.csv`: dolphin one-at-a-time sensitivity
- `snow_leopard_rcp_scenarios.png`, `dolphin_scenarios.png`: plain versions of the scenario figures

## Reproducibility

- Random seed 42, 500 runs, one generator. Snow leopard parameters are drawn first, then the warming paths, then the dolphin parameters.
- Running the script reproduces the numbers reported in the paper: snow leopard 2075 medians 162.4 (control), 134.4 and 137.5 (RCP4.5), 105.6 and 111.0 (RCP8.5); dolphin 742.5 (no action) and 956.3 (minimum flows), a difference of 213.7.

## Sources of the assumptions

- Warming ranges: IPCC AR6 very likely ranges for 2081–2100 (RCP4.5 ~ SSP2-4.5; RCP8.5 ~ SSP5-8.5), minus an assumed 1.4 °C observed warming in 2025.
- Snow leopard starting count 155–167: national survey count. Other parameters are assumed.
- Dolphin starting population 2,100: interview figure (WWF-Pakistan). Other parameters are assumed.

The figures in the paper were drawn with the analysis notebook's figure-style helpers. The PNG files here show the same data with plain styling.
