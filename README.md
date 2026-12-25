# Who Loses Water in a Drought? Water Accounting and Justice in Pakistan's Indus Basin Under Climate Change

ENGG 562 / ENV 462 — Climate Change Governance, LUMS
Abdul Raheem Zafar · Muhammad Noraiz Iqbal Khan

This folder contains the processing scripts and processed-data outputs behind the term paper's four Key Outputs, Table 1, the Output 2 payoff matrix, and Figures 1–4.

## Contents

**`scripts/`** — the analysis pipeline, in the order it is meant to run:
- `prov5.py`, `core7.py` — extract province-level (Punjab/Sindh) monthly and seasonal (Kharif/Rabi) actual evapotranspiration (ETa) totals from the CMRSET satellite rasters, masked to each province using the geoBoundaries Pakistan ADM1 boundary file. `core7.py` is the full seven-year (2002, 2004, 2005, 2010, 2014, 2015, 2018) version used in the final paper; `prov5.py` is an earlier five-year version, kept for the sensitivity check in `analysis5.py`.
- `rain5.py` — extracts irrigated-area-weighted rainfall totals per province from the CHIRPS rainfall dataset, for the same province masks.
- `pixel5.py` — computes pixel-level (not just province-average) annual and Kharif ETa, used as the basis for the district-level exposure analysis.
- `link7.py` — computes the central canal-cut-to-ETa-loss sensitivity ratio (the 0.38 for Punjab and 1.46 for Sindh reported in the paper's Output 2), by comparing official Kharif canal withdrawal records (Pakistan Statistical Year Book, Table 1.17) against the measured ETa change.
- `analysis5.py` — an independent cross-check of the headline percentages against the five-year dataset and rainfall data, run as a second, separate script per the paper's stated verification approach.
- `popalign.py` — reprojects the WorldPop 2020 Pakistan population raster onto the ETa grid (sum-preserving), producing a population-per-pixel surface aligned with the satellite data.
- `popexp.py`, `popexp2.py` — overlay the aligned population raster on the 2018 ETa-loss grid to compute the share of each province's population living in districts with severe water loss (Output 3's 7.6 million figure and the named-district breakdown).
- `figs7.py`, `newfigs.py`, `future_fig.py`, `rcp_fig.py`, `water_balance_fig.py` — generate the paper's figures (water balance by source, the 2018 same-cut comparison, population exposure, and the climate projection Key Figure) from the processed outputs below.

**`outputs/`** — the processed data these scripts produce, which the paper's figures, tables and reported numbers trace back to:
- `province_eta_7yr.json`, `province_eta_5yr.json` — province-level annual/Kharif/Rabi ETa totals per study year.
- `rain_irrigated_weighted.json` — province-level rainfall totals per study year.
- `district_exposure_2018_v2.json`, `pop_exposure.json` — district- and province-level population exposure shares behind Output 3.
- `findings7.json`, `pixel_results.json` — intermediate summary statistics used across the analysis.
- `fig_rcp_trajectory.png` (the paper's Key Figure), `fig_water_balance.png`, `fig_key_samecut.png`, `fig_population.png` — the four output figures as rendered.

## Dependencies

Python 3, with `rasterio`, `numpy`, `scipy` (only `popexp2.py` uses `scipy.ndimage`), and `matplotlib` (for the `*_fig.py` scripts).

## Data sources (raw inputs, not included here due to size)

1. Satellite actual evapotranspiration: CSIRO's MODIS ReScaled EvapoTranspiration (CMRSET) product, 500 m resolution, Indus Basin Irrigated System, monthly rasters, March 2000 – December 2018. Access date: December 2026.
2. Rainfall: Climate Hazards Group InfraRed Precipitation with Station data (CHIRPS v2.0), 2000–2019 (https://www.chc.ucsb.edu/data/chirps). Access date: December 2026.
3. Official canal withdrawals: Pakistan Bureau of Statistics, Pakistan Statistical Year Book, Table 1.17 (https://www.pbs.gov.pk). Access date: December 2026.
4. Legal entitlement and population: the 1991 Indus Water Accord's text (pro-rata drought clause) and WorldPop's 2020 Pakistan population estimates, 100 m resolution (https://www.worldpop.org). Access date: December 2026.
5. Administrative boundaries: geoBoundaries Pakistan ADM1 (provincial) GeoJSON, used to mask Punjab and Sindh in the raster-processing scripts above.
6. Warming projections for the Key Figure: Asian Development Bank & World Bank (2021), Climate Risk Country Profile: Pakistan. Access date: December 2026.

The raw monthly satellite rasters and the raw population/rainfall grids are large binary files (tens of MB to low GB) and are not included in this repository; they are publicly available from the sources above at the access dates given.

## Reproducing the main results

1. Obtain the raw data sources listed above and place them in a local `uploads/` folder.
2. Run `prov5.py`/`core7.py` to produce `province_eta_7yr.json` (and `province_eta_5yr.json` for the cross-check), and `rain5.py` for `rain_irrigated_weighted.json`.
3. Run `link7.py` to reproduce the paper's central 0.38 / 1.46 sensitivity ratios and Table 1.
4. Run `analysis5.py` as an independent check against the five-year dataset.
5. Run `popalign.py` then `popexp.py`/`popexp2.py` to reproduce the Output 3 district and province exposure shares.
6. Run the `*_fig.py` scripts to regenerate Figures 1–4 from the JSON outputs in `outputs/`.

## AI use disclaimer

An AI assistant (Anthropic's Claude) was used to help draft and format the term paper, this README, and the companion Code and Data Documentation file, and to write the plotting code in the `*_fig.py` scripts to content and data the authors specified. All data collection, the raster-processing and statistical scripts above, the underlying analysis, and the paper's argument are the authors' own work.
