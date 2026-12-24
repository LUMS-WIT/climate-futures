# Data sources

One row per value used. The methods note needs links and access dates (all accessed 21 Nov 2026 unless noted).
**Open each source and check the number yourself before citing it.**
Tags: ⚠ = known problem · ASSUMPTION = no source found after searching (listed at the end).

## Population and land

| Config key | Value used | Source | URL | Notes |
|---|---|---|---|---|
| area_km2 | 8,249 | Bureau of Statistics Punjab, *Punjab Development Statistics 2023* (PDS 2023), area/population table | https://bos.punjab.gov.pk/sites/bos.punjab.gov.pk/files/Dev-2023%20.pdf | 4,778 (Muzaffargarh) + 3,471 (Kot Addu) |
| population.base | 5,015,325 | PBS 7th Census 2023 via citypopulation.de (sum of 5 tehsils); PBS Census 2023 Table 5 gives 5,012,124 | https://www.citypopulation.de/en/pakistan/punjab/admin/722__muzaffargarh ; https://www.pbs.gov.pk/wp-content/uploads/2020/07/table_5_punjab_districts.xlsx | Difference 0.06% |
| population.household_size | 6.23 | Same; 804,438 households | as above | Our calculation |
| population.growth_base | 2.47%/yr | 2017: 4,328,549 (PDS 2023: 4,329 thousand) to 2023 | as above | Our calculation. Muzaffargarh 2.85%, Kot Addu 1.65% → MC range |
| population.adult_equivalent_factor | 0.90 | Census 2023 Table 5: 5,012,124 total, 2,432,285 aged 18+ → 51.5% under 18. Weights 0.8 (<18) / 1.0 (18+): Planning Commission, *National Poverty & Inequality Report 2018-19*, section 3, p.15 (verified in full text) | PBS Table 5 URL above; https://pc.gov.pk/uploads/report/NPI-Report.pdf | 0.515×0.8 + 0.485×1 = 0.897 |
| Context: household electricity | 91.1% of 804,438 households use grid electricity for lighting, 2.1% solar (rural 89.6%) | PBS Census 2023, Table 22, Punjab districts | https://pbs.gov.pk/wp-content/uploads/census_tables/tables/table_22_punjab_districts.pdf | |
| scenarios.population.medium | 0.74%/yr in 2070 | UN WPP 2024, Pakistan LocID 586, medium: 447.9 M (2069), 451.3 M (2070), 454.5 M (2071) | https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/WPP2024_TotalPopulationBySex.csv.gz | `scripts/fetch_wpp_pakistan.py` |
| scenarios.population.high | 1.25%/yr in 2070 | Same file, high: 525.4 M (2069), 532.0 M (2070), 538.5 M (2071) | as above | Low variant 0.18%/yr (possible third scenario) |

## Crops (main crops: PDS 2023, old district; 3-year mean 2019-20 to 2021-22)

| Crop | Area (k ha) by year | Production by year | Used: area, yield | Source |
|---|---|---|---|---|
| Wheat | 260, 257, 242 | 816, 812, 736 kt | 253k ha, 3.11 t/ha | PDS 2023 Tables 1.48, 1.52 |
| Rice (cleaned = milled) | 42, 47, 41 | 74, 90, 85 kt | 43.3k ha, 1.92 t/ha | PDS 2023 Tables 1.49, 1.53. Conversion rice ÷ 0.666 = paddy: MNFSR *Agricultural Statistics of Pakistan 2024-25*, p.288, https://mnfsr.gov.pk/SiteImage/Publication/ASP%202024-25%20FINAL.pdf |
| Sugarcane | 40, 51, 52 | 2,882, 3,695, 3,812 kt | 47.7k ha, 72.6 t/ha | PDS 2023 Tables 1.51, 1.55 |
| Cotton | 137, 120, 89 | 339, 241, 324 k bales | 115.3k ha | PDS 2023 Tables 1.50, 1.54 |
| Maize | 7.4 (2023-24) | 53.3 kt | 7.4k ha, 7.2 t/ha | MNFSR, *Crops Area & Production (District-wise) 2023-24*: https://mnfsr.gov.pk/SiteImage/Downloads/Cap_2024%20updated%20Final.pdf |

**Minor crops** (Crop Reporting Service Punjab, *Final Rabi Estimates 2021-22* and *Final Kharif Estimates 2021-22*:
https://agripunjab.punjab.gov.pk/system/files/Final%20Rabi%20Estimates%202021-22.pdf ,
https://agripunjab.punjab.gov.pk/system/files/Final%20Kharif%20Estimates%202021-22.pdf)

| Config entry | Area used | Detail (2021-22) |
|---|---|---|
| fodder_rabi | 69,500 ha | Berseem 61,800; losan 3,900; other 3,800 (Rabi p.25) |
| fodder_kharif | 117,000 ha | Jowar 84k, bajra 12k, maize 4k, other 16k (Kharif p.58/61) |
| orchards | 26,000 ha | Mango 24,139; citrus ~1,470; guava, dates, pomegranate small (Kharif p.102) |
| other | 39,000 ha | Oilseeds ~21k (sesame 12,901; rapeseed/mustard 5,432; sunflower 2,885); pulses ~6.4k (moong 5,164; gram 1,210); millet grain ~6.9k; vegetables ~4k |

Total cropped area check: 728k ha (2021-22, PDS 2023 Table 1.38); 629k ha (2022-23 flood year, SPDS 2024 Table 1.33).
Irrigation source (SPDS 2024 Table 1.28, 2022-23): 616k ha irrigated: canal + tubewell 430k, canal only 84k, tubewell only 81k.

⚠ **Agricultural Census 2024** (PBS, *IAC Punjab Report*, Tables 1.0, 4.2, 4.3: https://www.pbs.gov.pk/wp-content/uploads/2020/07/IAC-Punjab-Report-25-05-2026-1.pdf), old district boundary:
cultivated 610k ha, cropped 1,044k ha (intensity 171%), wheat 443k ha, fodder 174k ha, orchards 54k ha; irrigated area: canal only 3.4%,
canal + tubewell 53.8%, tubewell only 42.8%, drip/sprinkler 337 acres. Its crop areas are much larger than Crop Reporting Service
estimates (wheat 443k vs 253k ha). The model keeps CRS areas (consistent with CRS production/yields); state this discrepancy in the report.
MNFSR *Crops Area & Production 2024-25* (https://mnfsr.gov.pk/SiteImage/Publication/CAP%202024-25.pdf) has 2023-24/2024-25 values by new district.

| Config key | Value used | Source | Notes |
|---|---|---|---|
| crops.*.net_irrigation_mm (main crops) | wheat 360, rice 1,000, sugarcane 1,300, maize 500, cotton 480 | ESTIMATE = consumptive use (PARC 1982 via PCRWR 2003, *Determination of Crop Water Requirement of Major Crops under Shallow Water-table*, Table 2) minus effective rain (~40 mm rabi, ~110 mm kharif; Hussain et al. 2023). https://pcrwr.gov.pk/wp-content/uploads/2020/Water-Management-Reports/Determination%20of%20Crop%20Water%20Requirment%20of%20Major%20Crops%20Under%20Shallow%20Water-Table%20Condition.pdf | Rice between Hussain et al. 2023 (~620 mm, labels conflict: https://doi.org/10.3390/su15031768) and PCRWR total 1,500 mm |
| crops.fodder_rabi / fodder_kharif.net_irrigation_mm | 750 / 450 | ESTIMATE from PCRWR 2003 Table 1 (berseem CWR 1,050 mm; sorghum 500 mm) and Table 4 (sorghum 370-537 mm north to south), minus effective rain | MC ranges 600-950 / 350-550 |
| crops.orchards / other.net_irrigation_mm | 900 / 350 | ASSUMPTION | MC range for orchards 700-1,200 |
| crops.*.heat_sensitivity_per_degC | wheat 0.06, rice 0.05, maize 0.07, cotton 0.08, sugarcane 0.03, fodder 0.04 | Zhao et al. (2017), PNAS 114:9326, Fig. 2-3 (wheat −6.0±2.9, rice −3.2±3.7, maize −7.4±4.5 %/°C global; India rice −6.6): https://pmc.ncbi.nlm.nih.gov/articles/PMC5584412/ . Punjab rice −15.2% by 2040-69 RCP8.5 with ~2.5 °C (AgMIP) → ~5-6.5%/°C. Cotton Bahawalpur/Khanewal DSSAT −25.7/−32.2% with Tmax +2.7/+3.8 °C (Sustainability 2021, 13:10495) → ~8.5-10%/°C. Sugarcane −3/−5/−9% at +2/+3/+4 °C (Sci. Rep. 2024, s41598-024-58771-8) | Fodder 0.04 is an ASSUMPTION (no source) |
| crops.*.ky | wheat 1.05, sugarcane 1.2, maize 1.25, cotton 0.85, sorghum 0.9, alfalfa 1.1 (used for berseem) | FAO Irrigation & Drainage Paper 66 (Steduto et al. 2012), ch. 2, Table 1 (reproducing FAO-33): http://www.fao.org/4/i2800e/i2800e02.pdf | Rice not tabulated → 1.05 ASSUMPTION |
| crops.*.kcal_per_kg | wheat flour 3,640; milled rice 3,600; sugar 3,870; maize flour 3,630 | FAO (2001), *Food Balance Sheets: A Handbook*, Annex I: https://www.fao.org/4/x9892e/X9892e05.htm | USDA FDC cross-check 168944, 168877, 169655, 170288 |
| crops.*.edible_fraction | wheat 0.97; rice 1.0; sugarcane 0.0975; maize 0.089 | Wheat → flour 97%, maize → flour 89% (FAO *Technical Conversion Factors*, Pakistan p.446: https://www.fao.org/fileadmin/templates/ess/documents/methodology/tcf.pdf). Sugar recovery Punjab 9.43-10.12%, 2020-24 (PSMA Annual Report 2024, Table 2: https://www.psmacentre.com/documents/AnnualRptPSMA2024.pdf). Maize human-food share ~10% (poultry feed 65%, wet milling 15%, dairy feed 10%): USDA FAS GAIN *Grain and Feed Annual* PK2025-0003 (8 Apr 2025) | Maize 0.089 = 0.89 × 0.10 |
| food.post_harvest_loss | 0.05 | PARC farm losses: harvesting 0.35%, threshing 1.24%, temporary storage 0.15%; farm storage 2.0% (metal bin) to 6.6% (jute bag) (Baloch et al.); public storage Punjab 2.2%. FAO INPhO, *Wheat: Post-harvest Operations*: https://www.fao.org/fileadmin/user_upload/inpho/docs/Post_Harvest_Compendium_-_WHEAT.pdf | ~1.7% + 2-6.6% storage |
| food.seed_feed_fraction | 0.035 | Wheat seed 107 kg/ha (FAO TCF, Pakistan) / 3.11 t/ha | |

## Livestock

| Config key | Value used | Source | Notes |
|---|---|---|---|
| livestock.heads | 5,081,448 | Agricultural Census 2024, IAC Punjab Report Table 7.1: cattle 1,923,757, buffalo 1,046,628, sheep 555,675, goats 1,555,388 (2010: 3.53 M) | |
| livestock.water_l_per_head_day | 28 | Cattle 35 (FAO, Pallas 1986, *Water for Animals*, Table 5: 27 L at 27 °C dry season: https://www.fao.org/4/r7488e/r7488e04.htm); buffalo 60 (UC Davis: 1 L per 10 kg + 1.5 L per L milk: https://epakag.ucdavis.edu/livestock/factsheets/fs-live-AIP12-CowBuffaloWaterNeeds.pdf); sheep/goats 5 (FAO) | Herd-weighted, our calculation |

## Water and groundwater

| Config key | Value used | Source | URL | Notes |
|---|---|---|---|---|
| groundwater.observed_trend_m_per_year | +0.06 (deepening) | ADB TA 49048 (Prathapar et al.), Tables 2, 4, 6: Muzaffargarh Canal command −0.09 m/yr, Rangpur +0.05 m/yr, 2007-2019 post-monsoon | https://www.adb.org/sites/default/files/project-documents/49048/49048-001-tacr-en.pdf | Area-weighted by CCA, our calculation |
| groundwater.specific_yield | 0.15 | Same report: Muzaffargarh 0.16, Rangpur 0.17 (Tables 1 and 5; Punjab 0.09-0.19). *Checked 23 Dec 2026: earlier note said 0.15 / 0.13.* Model keeps 0.15; 0.163 gives 0.35 m/yr and passes 10 m one year later | as above | |
| groundwater.depth_base_m | 3.5 | **Measured**: MacAllister, Krishan, Basharat & MacDonald (2021), *A century of groundwater accumulation in Pakistan and northwest India* (dataset), BGS/NERC, Open Government Licence, doi 10.5285/150c95f7-18bf-4f66-880b-8364b7257b26. October medians in the district box: 1.3-1.7 m (1984-97), 3.0-3.9 m (2003-04 drought), 2.2-2.9 m (2006-09; 120-185 wells). `scripts/summarise_bgs_wells.py` → `data/raw/bgs_wells_muzaffargarh_by_year.csv`. Projected to 2023 with +0.06 m/yr; ADB sub-basin medians 4.2-4.7 m as upper bound | https://webservices.bgs.ac.uk/accessions/download/167240?fileName=India_Pakistan_WL_NGDC.xlsx | MC 2.5-4.7 m. Waterlogged wells (≤1.5 m): 40-57% in 1986-94, 9-25% in 2006-09 |
| water.canal_diversion_m3 | 4.15 km³ | Muzaffargarh Canal 1976-98: mean 2.80 MAF (3.45 km³), min 2.15, max 3.39, drought 1999-2002 mean 2.38. Basharat (2016), *Indus Basin drought (1999-2002) impact on irrigated agriculture*, ICID 2nd World Irrigation Forum, Table 3 (citing Saeed 2009). Plus Rangpur share 0.565 MAF (0.70 km³), ADB vol. 2 Table 11-8 | https://www.icid.org/wif2_full_papers/wif2_w.2.2.17.pdf | Pre-1999 data; Rangpur is an allocation |
| water.conveyance_loss | 0.60 | World Bank (Yu et al. 2013), *The Indus Basin of Pakistan*, Table 5.1: canal 0.74 × watercourse 0.54 | https://documents1.worldbank.org/curated/en/650851468288636753/pdf/Indus-basin-of-Pakistan-impacts-of-climate-risks-on-water-and-agriculture.pdf | Punjab-wide |
| water.field_efficiency | 0.87 | Same, Table 5.1 | as above | ⚠ PIPIP PC-1 gives flood application efficiency 40-70%; definitions differ. Calibration absorbs it |
| water.seepage_recharge_fraction | 0.85 | Raheem et al. (2024), *ASSIB Punjab Groundwater Modelling Report*, CSU: 90% main canal, 80% watercourse | https://cdn.csu.edu.au/__data/assets/pdf_file/0008/4334570/Raheem-et-al-2024-ASSIB-Punjab-Groundwater-Modelling-Report.pdf | ⚠ Could not verify (blocked; open in a browser). H2Open 6(3):449 (Rechna Doab): 60% of watercourse seepage. MC 0.6-0.9 |
| water.field_loss_recharge_fraction | 0.90 | "Water budget study for groundwater recharge in Indus River Basin, Punjab", H2Open 6(3):449 (2023), Rechna Doab: deep percolation 30% of field irrigation, 90% of it reaches the aquifer (abstract) | iwaponline.com (H2Open) | MC 0.6-1.0 |
| water.pumping_rebound | 0.15 (current) | Agricultural Census 2024, Table 8.11: Muzaffargarh 101,331 tubewells = 76,471 solar, 23,756 diesel, 4,086 electric (categories overlap slightly): https://www.pbs.gov.pk/wp-content/uploads/2026/08/PunjabtablesPDF/Table8.11.pdf . Solar vs diesel farms pump 1.6 vs 1.3 ×10³ mm/yr (Jamil et al. 2025, abstract, verified on research-portal.uu.nl) → +23%. 0.75 × 0.20 = 0.15 | | MC 0.075-0.225. Calibration uses 0 (observed 2007-19 trend predates the solar boom). ⚠ No measured 2019-25 trend found to check the projected faster decline |
| groundwater.drawdown_m | 5.0 | USGS Water-Supply Paper 1608-G, Table 2 (Punjab pump tests): median maximum drawdown 16 ft (4.9 m), IQR 4.0-6.4 m | https://pubs.usgs.gov/wsp/1608g/report.pdf | Large (1-4 cfs) wells |
| water.rain_recharge_fraction | 0.075 | 10-20% in less arid Indus areas, lower below rainfall thresholds (Bonsor et al. 2017, in Lytton et al. 2021, World Bank, *Groundwater in Pakistan's Indus Basin*, ch. 3) | https://documents1.worldbank.org/curated/en/501941611237298661/pdf/Groundwater-in-Pakistan-s-Indus-Basin-Present-and-Future-Prospects.pdf | Arid district → 0.05-0.10 (MC) |
| water.rainfall_mm | 200 | Muzaffargarh canal command mean 192 mm (Basharat 2016, Table 1); CCKP model baseline 258 mm | ICID URL above | |
| water.et_sensitivity_per_degC | 0.035 | Arid Rajasthan: +4 °C raises crop ET 12-13% (kharif) / 17-19% (rabi) (Rao & Poonia 2011, CAZRI): https://krishi.icar.gov.in/jspui/handle/123456789/43182 | | MC 0.02-0.05 |
| water.lateral_inflow_m3 | +0.30 km³ | CALIBRATED (scripts/calibrate_groundwater.py) | | Net inflow (e.g. from Indus/Chenab). Absorbs errors in other recharge terms; say so in the methods note |
| Check: pumping per tubewell | model ~41,000 m³/yr | IWMI WP64 (Qureshi, Shah & Akhtar 2003), Tables 3, 9: Punjab diesel ~60,000, electric ~202,000, overall ~77,000 m³/well/yr: https://cgspace.cgiar.org/server/api/core/bitstreams/b1bd8e5c-c8d9-4b34-876a-9ca58ba320d1/content | | Model at low end; plausible for a canal-rich, waterlogged district |
| Context: waterlogging project | Muzaffargarh Canal lining + drains, 63 km + 110 km, Rs 8.66 bn (2013), "0.3-0.4 M acres" reclaimed; due Dec 2023, incomplete 2024 | WAPDA: https://wapda.gov.pk/remedial-measures-to-control-water-logging-due-to-muzaffargarh-t-p-link-canals-project/ ; Dawn 1838935 (10 Jun 2024) | | Real example of M1 |
| Context: water quality | — | Nickson et al. (2005), *Applied Geochemistry*: all 7 deep wells >50 µg/L arsenic; Sarfraz et al. (2019): 35% of school hand pumps above WHO TDS | https://pure.royalholloway.ac.uk/en/publications/arsenic-and-other-drinking-water-quality-issues-muzaffargarh-dist/ | Not modelled |

## Energy

| Config key | Value used | Source | Notes |
|---|---|---|---|
| energy.electric_tubewell_share | 0.04 | Agricultural Census 2024 Table 8.11: 4,086 grid-electric of 101,331 tubewells (75% solar). Earlier SPDS 2024 Table 1.12 (2022-23): 3,013 electric of 73,523, mostly diesel | By count |
| energy.grid_supply_gwh | 1,200 | Our estimate from MEPCO residential sales (MEPCO petition FY26-30, Table 2.4). Cross-check: 804k households × 1,509 kWh per domestic consumer (MEPCO *Power Market Survey Load Forecast 2021-22*: 10,243.67 GWh / 6,788,616 consumers) = 1,213 GWh: https://mepco.com.pk/wp-content/uploads/2025/02/MEPCO-Report-PMS-LOAD-FOREACAST-2021-22.pdf | |
| energy.grid_growth | 0.04 | IGCEP 2025-35 demand growth 2.6 / 3.5 / 4.4% (low/medium/high; Business Recorder, Apr 2026: https://www.brecorder.com/news/40417840); MEPCO PMS sales CAGR 4.8-5.8% | MC 2.6-5.8% |
| energy.pump_efficiency | 0.35 | Abdullah et al. (2023), *Sustainability* 15(24):16782: 35-55% before audit, Multan region | Pump only |

## Climate

| Config key | Value used | Source | Notes |
|---|---|---|---|
| scenarios.climate.*.warming_per_decade_degC | 0.35 / 0.58 | World Bank CCKP CMIP6 0.25° ensemble files, district box (32 cells, 29.0-30.75 N, 70.75-71.5 E): tas anomaly 2060-79 2.15 [1.56-3.09] (SSP2-4.5), 3.40 [2.75-4.50] (SSP5-8.5). `scripts/fetch_cckp_climate.py` → `data/raw/cckp_cmip6_muzaffargarh.csv` | Per-decade rate is our conversion |
| Hot days (signpost) | Days > 40 °C: baseline 79/yr; +38 / +59 by 2060-79 | Same files (hd40) | Not modelled |
| scenarios.climate.*.canal_change_by_end | −5% / +5% (MC −15% to +20%) | Lutz et al. (2014), *Nature Climate Change* 4:587 (to 2041-50); Lutz et al. (2016), PLOS ONE 11:e0165630, p.22: 2071-2100 total upper Indus supply −15% to +60%; decrease under RCP4.5 (glacier melt declines), increase under RCP8.5: https://www.futurewater.nl/wp-content/uploads/2016/11/journal.pone_.0165630.pdf | 2070 values interpolated by us |
| scenarios.climate.*.rainfall_change_by_end | +5% / +14% | CCKP `pr`, district box, vs 258 mm | Low confidence |

## Costs (config/costs.yaml; `scripts/pathway_costs.py`)

Every measure's cost, derivation and source are in `config/costs.yaml` (billion PKR, 2024). Main sources:
World Bank PIPIP ICR 2022 (Annex 3-4; US$345.1 M for 3.841 M acres of watercourse improvement; US$175.2 M for
90,000 acres of drip/sprinkler): https://documents1.worldbank.org/curated/en/099215007252224093/pdf/BOSIB07ee365a80340bbb201d27a4a4b48b.pdf ;
The News 13 May 2024 (Rs 10 bn for 1,200 watercourses); Punjab Agriculture Dept FAQ (drip Rs 350,000-450,000/acre):
https://agripunjab.punjab.gov.pk/node/9409 ; NITI Aayog Frontier Tech (smart flow meters INR 25,000-75,000):
https://frontiertech.niti.gov.in/story/smart-flowmeter-technology-revolutionizes-groundwater-management-in-india ;
PIB PRID 1597575 (Atal Bhujal Yojana INR 6,000 crore, 80 districts); MDPI *Processes* 7(9):623 (recharge well
Rs 0.738 M, 29.32 m³/h); Brecorder 582558 (wheat programme Rs 16.518 bn); Punjab Seed Corporation (certified seed
Rs 5,500/bag, 2025); GAIN 2025 (hermetic bags US$1.1-2); HIES 2024-25 Table 3.7.C (7.12 kg atta/person/month).
Conversions: PKR/USD FY24-25 279.4 (World Bank Pakistan data sheet); CPI multipliers from World Bank/FRED
FPCPITOTLZGPAK. ⚠ INR/USD 83.7 is an approximate 2024 rate, not sourced here (M3, M5 only).

## Affordability / food access (config/affordability.yaml; `scripts/affordability.py`)

| Value | Source |
|---|---|
| Atta prices, Multan and national (Rs per 20 kg bag) | PBS Sensitive Price Indicator weekly annexes, Appendix A item 1 (2023-2025 via archived PBS PDFs); PBS SPI monthly annex Nov 2026 |
| Poverty line Rs 8,484 per adult equivalent per month (2024-25); Rs 3,757 (2018-19) | MoPDSI *Preliminary Report on Poverty Estimation 2024-25* (via INP-WealthPK, 26 Feb 2026) ⚠ press report; Planning Commission 2018-19 |
| Household size 5.77, rural consumption Rs 67,894 and income Rs 72,157 per month, food share 36% | PBS HIES 2024-25, Tables 3.2.C, 3.5.A, 3.6.A |
| Punjab minimum wage Rs 37,000 (FY24-25), Rs 40,000 (FY25-26); rural unskilled Rs 1,000/day (Multan) | WageIndicator / Punjab notification; PBS rural wage series Nov 2026 |
| Household energy access: 732,759 grid, 16,639 solar, 55,040 neither, of 804,438 households | PBS Census 2023, Table 22 (source of lighting): https://pbs.gov.pk/wp-content/uploads/census_tables/tables/table_22_punjab_districts.pdf |
| Household drinking water: 796,027 improved; tap 365,204; motor pump 416,067; filtration plant 11,622; bottled 315; of 804,438 households | PBS Census 2023, Table 23 (source of drinking water), "MUZAFFARGARH DISTRICT", All localities row; columns 3-11 = improved drinking water, inside, outside, tap water, motor pump, dug well, filtration plant, bottle water, others (checked on the original table): https://pbs.gov.pk/wp-content/uploads/census_tables/tables/table_23_punjab_districts.pdf |
| Arsenic: 13% of 45,920 sources > 10 µg/L, 3% > 50 µg/L (pooled 1999-2021); Punjab 2001 survey 12.2% (field) / 36% (lab) > 10 µg/L | PCRWR (2023), *National Threat of Arsenic in Groundwater* (Rasheed, Altaf & Ashraf), p.10 and Table 3 p.24: https://www.pcrwr.gov.pk/wp-content/uploads/2023/09/National-Threat-of-Arsenic-in-Groundwater-2023.pdf |
| MPI headcount Muzaffargarh 79.4% (2004-05), 64.8% (2014-15), 47.9% (2019-20); Multan 23.6% | *Multidimensional Poverty in Pakistan* (2016) and MPI Report 2019-20 p.78 (Planning Commission / OPHI) |

## Stress tests (config/scenarios.yaml → stress_tests; `scripts/stress_tests.py`)

Drought analogue: Muzaffargarh Canal −15% and rainfall 165 vs 192 mm during 1999-2002 (Basharat 2016, Tables 1, 3).
Flood analogue: 2022-23 crop areas vs 2019-22 mean (MNFSR *Crops Area & Production 2023-24*; PDS 2023).
Census crop areas: Agricultural Census 2024, IAC Punjab Report Table 1.0.
Flood, satellite version: 4.7% of WorldCover cropland changed in 2022 (AlphaEarth 2021-22 similarity < district
5th percentile; 10.9% at the 10th percentile; 2.8% still changed in 2023). By zone: riverine belt (zone 4) 43% of its
cropland changed; most changed hectares are in the large cropland zones 5 and 2. `scripts/alphaearth_flood_exposure.py`
→ `outputs/tables/alphaearth_flood_exposure.csv`; the 4.7% is written into `stress_tests.flood_2022_satellite`.
Heatwave: district wheat yield 2021-22 (March-April 2022 heatwave) 3.04 vs 3.15 t/ha in 2019-21 = −3.5%
(PDS 2023 Tables 1.48, 1.52); Pakistan wheat output −3.9% (26.394 vs 27.464 Mt; Dawn 1685020:
https://www.dawn.com/news/1685020); severe case ~−10% vs target (SUPARCO crop bulletin April 2022:
https://suparco.gov.pk/wp-content/uploads/2022/04/Bulletin-April-2022.pdf). Recurring every 3rd year = stress
assumption (motivated by CCKP days > 40 °C rising from 79 to 117-138 per year by 2060-79).

## Satellite cross-checks (`scripts/satellite_checks.py`)

| Check | Result | Data |
|---|---|---|
| Cropland | WorldCover 2021: 467,600 ha in GAUL polygon (501,000 ha scaled to 8,249 km²). CRS gross 728k ha → intensity 1.45 (plausible); census gross 1,044k ha → 2.08 (implausible) → **supports using CRS areas** | `ESA/WorldCover/v200` |
| GRACE regional (instructor: regional only) | Punjab province-mean storage trend −1.18 cm/yr (2007-19), −0.48 (2002-17), −0.54 (2018-24). District observed trend implies −0.90 cm/yr (consistent). **Model's post-2023 projection implies −5.6 cm/yr: not yet visible regionally (data end Sep 2024)** | `NASA/GRACE/MASS_GRIDS_V04/MASCON_CRI` (JPL RL06.3 mascons; Watkins et al. 2015, doi 10.1002/2014JB011547) |

## Policy alignment (`outputs/tables/policy_alignment.md`)

Measures mapped to NAP 2023, PCCP 2017 (draft copy), Punjab Water Policy 2018, Punjab Water Act 2019, National Water
Policy 2018 and Punjab Agriculture Policy 2018, with quotes and page numbers (URLs in that file).

## Note on energy data
The blurb named the Pakistan Energy Yearbook; the model instead uses MEPCO (Power Market Survey 2021-22, tariff
petition FY26-30) and NEPRA *State of Industry 2025*, which give the distribution-company detail the district needs.

## Objectives (config/objectives.yaml)

| Objective | Value | Basis | Source |
|---|---|---|---|
| gw_depth_max_m | 10 m | Beyond ~10 m centrifugal (suction) pumps fail; farmers deepen bores and switch to submersible pumps (large cost step); suction lift physically < 10.3 m | Punjab field study, minpaku.repo.nii.ac.jp record 7545: https://minpaku.repo.nii.ac.jp/record/7545/files/SES96_03.pdf |
| gw_decline_max_m_per_year | 0.25 m/yr | Mid-range of observed Punjab declines 0.16-0.55 m/yr (IWASRI, cited by World Economic Forum); worst districts 1.52-1.81 ft/yr = 0.46-0.55 m/yr (Punjab Irrigation Dept piezometers) | https://www.weforum.org/stories/all/how-can-pakistan-restore-its-groundwater/ ; https://www.dawn.com/news/1973613 |
| food_sr_min, water_sr_min | 0.8, 0.9 | Normative (no source possible); tested in `scripts/objectives_sensitivity.py` | — |
| energy_sr_min | 1.0 | Full Tier-3 basic need (ESMAP MTF) | see Basic needs |

## Spatial assessment (AlphaEarth; `scripts/alphaearth_zones.py`, run 7 Dec 2026, Earth Engine project mzg-dapp)

| Dataset | Use | Earth Engine ID / citation |
|---|---|---|
| AlphaEarth Foundations Satellite Embedding V1 (annual, 10 m, 64-dim unit vectors), 2021-2023 | k-means zones (k = 5, 2023); 2021 vs 2022 / 2023 cosine similarity | `GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL`; Brown et al. (2025), *AlphaEarth Foundations*, Google DeepMind (arXiv 2507.22291) |
| ESA WorldCover 2021 v200 | Land-cover mix of each zone (independent labels) | `ESA/WorldCover/v200`; Zanaga et al. (2022), doi 10.5281/zenodo.7254221 |
| JRC Global Surface Water v1.4 | Water occurrence per zone | `JRC/GSW1_4/GlobalSurfaceWater`; Pekel et al. (2016), *Nature* 540:418 |
| FAO GAUL 2015 level 2, "Muzaffargarh District" | Pre-2022 district boundary (7,697 km²; PDS gives 8,249 km²) | `FAO/GAUL/2015/level2` (deprecated in EE, kept because it is pre-split) |

Outputs: `outputs/figures/alphaearth_panel.png`, `outputs/tables/alphaearth_zone_stats.csv`.
Limits: k (= 5) is a choice; embeddings are not directly interpretable, so zone names rest on the WorldCover cross-tab;
annual embeddings mix the whole year, so 2021→2022 change includes crop rotation, not only flooding.

## Measures (config/measures.yaml)

| Measure | Value used | Evidence | Lead time |
|---|---|---|---|
| M1 lining | conveyance loss × 0.75 | World Bank PIPIP ICR (2022-07-19), Table 1: measured water-loss reduction 57% on 60 lined watercourses (17,300 improved): https://documents1.worldbank.org/curated/en/099215007252224093/pdf/BOSIB07ee365a80340bbb201d27a4a4b48b.pdf . Improved watercourses cut losses 33-39% (OFWM PC-1 Samundri Table 1: pnd.punjab.gov.pk/system/files/PC-1-WC%20Lining%20FSD%20-%20Final-converted.pdf; PIPIP PC-1 §B-1.2: agripunjab.punjab.gov.pk/system/files/PC-1-PIPIP.pdf); lined canals ~78% seepage cut (Zakir-Hassan et al. 2023, Hydrology Research 54(4), abstract) | 10 yr: WAPDA Muzaffargarh lining 2013 → still incomplete 2024 |
| M2 HEIS | demand × 0.979 | World Bank PIPIP ICR (2022), para 24 / Table 3: no measured field saving; 35% assigned (Renala Khurd wheat tests; other studies 32-55%); cultivated area +22% on adopting farms; 90,000 acres in Punjab (75% of target). PC-1 trial savings 49-57% (pp.27-28). Muzaffargarh: 337 acres drip/sprinkler (Agricultural Census 2024). → 10% adoption × 35% × (net 20.7% after area expansion) = 2.1% | 7 yr |
| M3 solar safeguards | rebound 0.15 → 0.05 | Solarization already happened (75% solar, Agricultural Census 2024), so the rebound is in current policy. Safeguards (metering, grid buy-back, subsidy tied to limits): effect is an ASSUMPTION; context IWMI *Solar Irrigation in Pakistan* (2021): https://solar.iwmi.org/wp-content/uploads/sites/43/2021/09/PAKISTAN-SITUATION-ANALYSIS-REPORT_final-version-3.pdf | 5 yr (ASSUMPTION) |
| M4 crop shift | 15% of rice + cane area to maize | No rice or cane caps in Muzaffargarh; south Punjab paddy area rising (Dawn 1840400, 17 Jun 2024); cotton-zone sugar mill ban only | 10 yr |
| M5 regulation | cap at recharge, 50% compliance | Punjab Water Act 2019; unclear in 2020 how licensing would be set up (Nabeel, Dawn 1568756); a province-wide licensing drive still being called for in April 2025 (Leghari, Daily Times 1286133). *Passages checked 24 Dec 2026: the earlier note "commission not formed by 2020" is not in the Dawn passage and was removed.* Not reviewed: Punjab Irrigation, Drainage and Rivers Act 2023. Compliance analogue: ~30,000 authorised vs ≥30,000 illegal tubewells in Quetta (VOA; Dawn 1133847). Indian Punjab 2009 Act: mixed outcomes | 10 yr; compliance range 0.3-0.6 |
| M6 MAR | +0.03 km³/yr | Sukh-Beas 765 km channel ~22.9 m³/s infiltration → ~0.18 km³/season (Basharat & Basharat 2019, Applied Water Science, doi 10.1007/s13201-019-1041-6); recharge wells ~30 m³/day each (Lahore 2025, Express Tribune). Shallow water table limits storage in Muzaffargarh | 5 yr |
| M7 yield gap | wheat × 1.25, rice × 1.10 | Punjab wheat 2.8 vs potential 6.8 t/ha (Khan et al. 2021 via ZTBL *Crop Yield Gap Analysis* 2020: https://www.ztbl.com.pk/wp-content/uploads/Documents/Publications/Research-Studies/CropYieldGapAnalysis.pdf); cotton-wheat zone 43% below potential (Hussain, Aujla & Badar 2014); progressive farmers 7.5 t/ha (World Bank roadmap, Dawn 31 Mar 2026) | 5 yr (full effect 10-15) |
| M8 heat-tolerant wheat | heat sensitivity × 0.6 | Heat-tolerant variety gains vs losses (Ishtiaq et al. 2022, Plants 11:1180, DSSAT RCP8.5); +7% from 10-day earlier sowing (Climate Research 87:13-37, 2022, abstract); Akbar-2019 / Dilkash-2020 dominant within ~5 yr (USDA GAIN PK2025-0003) | 6 yr |
| M9 post-harvest | loss 0.05 → 0.03 | Metal bins 2.0% vs jute 6.6% storage loss (Baloch, FAO INPhO); hermetic bags no loss (Waheed et al. 2022, Insects 13:955) | 7 yr |

## Remaining ASSUMPTIONS (searched, no open source found)

| Item | Value | Effect on results |
|---|---|---|
| orchards / other crops net irrigation | 900 / 350 mm | Small (absorbed by calibration). Mango ~76 mm per irrigation (Mango Research Institute Multan FAQ), no annual total found |
| Fodder heat sensitivity | 0.04 | None on food (fodder is non-food) |
| Rice Ky | 1.05 | Small (not in FAO-66 Table 1) |
| M3 safeguard effect (rebound → 0.05) and lead time | see measures | Matters for M3 |
| M8 maize factor (0.7) | | Small |

## Verification status (checked against full text, 21 Nov 2026)
Confirmed in full text: adult-equivalent weights (NPI Report p.15); Zhao et al. 2017 values; PIPIP PC-1 (40-70% flood efficiency, 49-57% trial savings); Basharat 2016 Table 3.
Confirmed from abstract only (full text blocked): Jamil et al. 2025; Zakir-Hassan et al. 2023 (~78%, 14 channels/distributaries/minors); H2Open 2023 recharge fractions.
Not verifiable: Raheem et al. 2024 recharge coefficients; Lutz et al. 2016 Tarbela-specific % (only the upper-Indus −15% to +60% range is in the text).

## Still not public online: request these

| Data | Who holds it | Lead |
|---|---|---|
| District depth to water table after 2010, and the 2019-25 trend (to check the projected solar-era decline) | Directorate of Land Reclamation, Punjab Irrigation Dept: "Groundwater Monitoring in Punjab" (triennial) | BGS dataset ends ~2010; CSU ASSIB southern Punjab report has a 2020 map (open in a browser) |
| Canal-wise withdrawals since 1999 (Muzaffargarh, Rangpur; 10-daily) | Punjab Irrigation Dept, Muzaffargarh Canal Circle; IRSA | Siddiqi et al. (2018), *Water Security* 4-5:44-55: https://www.sciencedirect.com/science/article/pii/S2468312418300233 |
| Pakistan adult-equivalence weight (confirm 0.8) | Planning Commission, *National Poverty Report* | pc.gov.pk NPI report, section 5.4 |

## Basic needs

| Key | Value | Source | URL |
|---|---|---|---|
| domestic_water_l_per_person_day | 50 (range 20-100) | WHO, Howard et al. (2020), *Domestic water quantity, service level and health*, 2nd ed., Table S1 | https://www.who.int/publications/i/item/9789240015241 |
| food_kcal_per_adult_equivalent_day | 2,350 | Pakistan Economic Survey 2015-16, Annexure III | https://www.finance.gov.pk/survey/chapters_16/Annexure_III_Poverty.pdf |
| household_electricity_kwh_per_year | 365 (Tier 3); 1,250 (Tier 4) | ESMAP (2015), *Beyond Connections*, Table ES.3 | https://www.worldbank.org/content/dam/Worldbank/Topics/Energy%20and%20Extract/Beyond_Connections_Energy_Access_Redefined_Exec_ESMAP_2015.pdf |
