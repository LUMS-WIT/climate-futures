# Adaptation Pathways and Resource Sufficiency — Greater Muzaffargarh

An open, config-driven model that applies Dynamic Adaptive Policy Pathways (DAPP; Haasnoot et al., 2013)
to greater Muzaffargarh, South Punjab (pre-2022 district = Muzaffargarh + Kot Addu). For each year from
2023 to 2070 it compares water, energy and food supply with basic needs. It then finds the year each
adaptation measure stops working (its tipping point) and chains measures into pathways.

Individual course project, ENGG562 / ENV462 Climate Governance, LUMS, 2026. Author: Alber Abbas (25280010).

Every input is listed with its source, link and access date in `data/raw/SOURCES.md`. The remaining
assumptions are at the end of that file and are varied in the Monte Carlo runs where they matter.

## Quick start

```powershell
python -m venv .venv                 # keep the project on a short path (Windows path-length limit)
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q                            # 22 tests
python scripts/run_baseline.py                 # M1: sufficiency ratios, current policy, 2x2 scenarios
python scripts/run_tipping_points.py --n 300   # M2: Monte Carlo tipping point per measure
python scripts/run_tipping_points.py --n 300 --climate SSP2-4.5
python scripts/run_pathways.py                 # M2: enumerate pathways of up to 3 measures
python scripts/run_pathways.py --climate SSP2-4.5
python scripts/make_pathways_map.py            # pathways map + Monte Carlo scorecard (key figure)
python scripts/make_signposts.py               # trigger values for the governance table
python scripts/objectives_sensitivity.py       # how tipping years move with each objective threshold
python scripts/scenario_discovery.py --n 500   # RQ3: drivers of early failure (Spearman + PRIM)
python scripts/pathway_costs.py                # cost vs robustness of pathways (after make_pathways_map.py)
python scripts/stress_tests.py                 # drought / flood analogues, census crop areas
python scripts/affordability.py                # food access: cost of basic calories vs incomes
python scripts/paper_checks.py                 # extra checks reported in the term paper
python scripts/make_paper_figures.py           # the four term-paper figures (outputs/figures/paper/)

# The next two need a (free) Google Earth Engine account. Their results are already in outputs/.
python scripts/satellite_checks.py --project <your-ee-project>   # WorldCover cropland, GRACE regional trend
python scripts/alphaearth_flood_exposure.py --project <your-ee-project>   # 2022 flood-changed cropland per zone -> flood stress test
```

Run the scripts in this order: some read tables written by earlier ones. Outputs go to `outputs/tables/` and
`outputs/figures/`. On macOS or Linux, activate with `source .venv/bin/activate`; the rest is the same.

Checked on 23 Dec 2026 in a fresh copy (Windows 11, Python 3.12.10, numpy 2.5.5, pandas 2.3.3, matplotlib 3.11.2):
all 22 tests pass and the model scripts reproduce the tables. The Earth Engine scripts were not rerun in that check.

Input data scripts (results are already in `data/raw/`; rerun to refresh):

```powershell
python scripts/fetch_cckp_climate.py     # CMIP6 district values from World Bank CCKP files
python scripts/fetch_wpp_pakistan.py     # UN WPP 2024 Pakistan, all variants
python scripts/summarise_bgs_wells.py    # measured water table depths (BGS well dataset; needs openpyxl)
python scripts/ee_signin.py              # once: Earth Engine sign-in (Earth Engine + Cloud scopes only)
python scripts/alphaearth_zones.py --project <your-ee-project>   # AlphaEarth zones + 2022 flood change map
python scripts/calibrate_groundwater.py  # after changing water inputs: new lateral inflow value
```

## How the model works

```
population (Census base x growth) ─┐                 ┌─ climate (CMIP6 SSP warming, canal, rain)
                                   ▼                 ▼
 needs: domestic water, food kcal, household kWh     supply: canal water, recharge, crops, grid + solar
                                   └──► water balance ──► pumping ──► groundwater bucket (depth)
                                              │               └──► pumping energy (rises with depth)
                                              └──► irrigation deficit ──► crop yield ──► food
                    sufficiency ratio SR = supply / need, per resource per year
```

| Module | What it does |
|---|---|
| `src/mzg/water.py` | Irrigation need (FAO-56 style, scaled by warming), canal deliveries, pumping, recharge, optional pumping cap, water SR, bucket-model depth change |
| `src/mzg/food.py` | Food crops x yield x heat and water-deficit penalties → kcal vs 2,350 kcal/adult-equivalent/day |
| `src/mzg/energy.py` | Household Tier-3 need + pumping energy (ρgH/η) vs grid + solar supply |
| `src/mzg/model.py` | Yearly loop, population growth, warming, measures switched on over time |
| `src/mzg/measures.py` | Applies the measure effects listed in `config/measures.yaml` once their lead time has passed |
| `src/mzg/tipping.py` | Tipping point = first year (after the measure is in force) that any objective in `config/objectives.yaml` is missed: minimum food/water/energy ratios (5-year mean), maximum water table depth, maximum rate of decline |
| `src/mzg/calibration.py` | Sets net lateral inflow so the base year reproduces the observed water table trend (`scripts/calibrate_groundwater.py`) |
| `src/mzg/montecarlo.py` | Latin hypercube over the ranges in `config/scenarios.yaml`, re-calibrating each run to the observed trend; robustness = share of runs with no tipping point by 2070 |
| `src/mzg/pathways.py` | Exhaustive search over sequences of up to 3 measures; the next measure is decided at (tipping year − lead time); Monte Carlo scoring of each pathway |
| `src/mzg/discovery.py` | Scenario discovery: Spearman driver ranking and PRIM (research question 3) |
| `src/mzg/plots.py` | Sufficiency panels, tipping-point distributions, pathways metro map |

### Definitions (also in the report's methods note)
- **Water SR** = (canal water at farm + aquifer recharge) / (irrigation + domestic + livestock need).
  Recharge includes return flow from fields. This definition is a choice; discuss it.
- **Food SR** = usable local food kcal / (population × adult-equivalent factor × kcal norm × 365).
  It measures production-based availability, not affordability or access.
- **Energy SR** = electricity available / (household basic need + electric tubewell pumping).

### Objectives
Tipping points are defined against objectives in `config/objectives.yaml`, not against SR = 1.
They are policy choices (in DAPP they come from decision-makers) and must be justified in the report.

### What "food sufficiency" means here
The model tests **production-based availability**: can local crops cover the district's basic calorie need?
It does not test **access** (can households afford food?) or trade. `scripts/affordability.py` adds an access
snapshot: basic calories from atta cost a household 19-35% of a minimum wage depending on the price year, and
multidimensional poverty in Muzaffargarh (48%, 2019-20) is double Multan's. Milk and meat are not counted.
Food need is per **adult equivalent** (Pakistan's poverty-line convention: children under 18 weighted 0.8), not per person.

### Energy at household level
District energy supply is ~4× the basic need, but ~55,000 households (6.8%, ~343,000 people) have neither grid nor
solar electricity (Census 2023, Table 22): `outputs/tables/energy_access.csv`.

### Drinking water at household level
The 50 L/person/day domestic need is tiny next to supply, so the water ratio says nothing about *safe* water.
Census 2023 (Table 23): 99% of households have an "improved" source, but 97% draw tap or pumped water (mostly
groundwater) and only 1.5% use filtration plants or bottled water. Sampling studies find arsenic above the WHO
guideline in 13% of Pakistan's sources (PCRWR 2023), all sampled deep wells in Muzaffargarh above 50 µg/L
(Nickson et al. 2005), and 35% of school hand pumps above the WHO salinity limit (Sarfraz et al. 2019):
`outputs/tables/water_access.csv`. Deeper pumping as the water table falls can reach more arsenic-prone layers.

### Satellite data used
"Sentinel-2" in the original plan is covered by ESA WorldCover 2021 (built from Sentinel-1 and Sentinel-2) and the
AlphaEarth embeddings (which include Sentinel-2); GRACE/GRACE-FO is used as a regional (province) check only.

## Applying it to another district
Copy the whole `config/` folder, replace the values in `district.yaml` (including its `spatial:` block: boundary
names, extraction boxes, projection), `costs.yaml` and `affordability.yaml`, then point every script at it:

```powershell
$env:MZG_CONFIG_DIR = "C:\path\to\config_otherdistrict"
python scripts/calibrate_groundwater.py
```

Nothing district-specific is in `src/`. `tests/test_model.py` runs a second (synthetic) district end to end
(`test_model_runs_for_another_district`, `test_scripts_follow_MZG_CONFIG_DIR`).

## Licence
Code: MIT (see `LICENSE`). Data in `data/raw/` keep their own licences (see `SOURCES.md`).

## Main limits
- Yearly time step: water table depths are post-monsoon levels, not the dry-season low.
- One aquifer "bucket" for the whole district: no local differences, no salinity.
- No public water table series after about 2010, and no canal withdrawals after 1998.
- Food results depend on which crop statistics are used (Crop Reporting Service or Agricultural Census 2024).
- Solar safeguard effect, compliance with regulation and measure costs are rough estimates.
- The planned interactive dashboard was not built.
