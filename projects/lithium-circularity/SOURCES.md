# Sources for model inputs

All sources accessed 21-24 December 2026. Each value is also documented next to its line in `lithium_model.py`.

| Input | Value used | Source | Status |
|---|---|---|---|
| EV battery deployment 2025 | 1,150 GWh | IEA (2026) Global EV Outlook 2026, https://www.iea.org/reports/global-ev-outlook-2026 | Sourced |
| Deployment 2030 (Current, Stated) | 3,000 GWh | IEA Global EV Outlook 2026 | Sourced |
| Deployment 2035 (Current / Stated / Net Zero) | 4,000 / 4,800 / 9,000 GWh | IEA Global EV Outlook 2026 | Sourced |
| Deployment 2030 and 2050, Net Zero | 5,500 / 11,000 GWh | IEA (2024) Batteries and Secure Energy Transitions, https://www.iea.org/reports/batteries-and-secure-energy-transitions | Sourced |
| Deployment 2050, Current / Stated | 6,000 / 8,000 GWh | Assumption; checked against IEA end-of-life estimates (Lombardo & Dhir 2024) | Assumption |
| Deployment 2020-2024 | 160 / 340 / 540 / 750 / 950 GWh | IEA (2021) Net Zero by 2050, https://www.iea.org/reports/net-zero-by-2050; IEA (2022) Global Supply Chains of EV Batteries, https://www.iea.org/reports/global-supply-chains-of-ev-batteries; IEA GEVO 2024, https://www.iea.org/reports/global-ev-outlook-2024 and 2025, https://www.iea.org/reports/global-ev-outlook-2025 | Sourced |
| Deployment 2014-2019 | straight-line ramp from 0 to the 2020 value | Assumption (affects only retirements around 2026-2032) | Assumption |
| LFP share 2020-2025 | 15 / 25 / 29 / 41 / 50 / 55 % | IEA GCMO 2026, https://www.iea.org/reports/global-critical-minerals-outlook-2026; IEA (2022); IEA GEVO 2023, https://www.iea.org/reports/global-ev-outlook-2023 and 2026; ICCT (Li et al. 2024) | Sourced |
| LFP share 2014-2019 | held at 15% | Assumption | Assumption |
| LFP share, low path | plateau at 50% | Assumption | Assumption |
| LFP share, high path | 70% (2035), 80% (2050) | ICCT (Li et al. 2024) High-LFP scenario; Xu et al. (2020), https://doi.org/10.1038/s43246-020-00095-x | Sourced range |
| Lithium content | 0.08 kg Li/kWh LFP, 0.095 NMC | Li, Bieker & Sen (2024), ICCT, https://theicct.org/publication/ev-battery-materials-demand-supply-dec24 | Sourced |
| Lithium recovery | 90% | EU Reg. 2023/1542 (80% by 2031), https://eur-lex.europa.eu/eli/reg/2023/1542/oj; CRU (2025) | Sourced range |
| Collection rate | 70% | Within Kresse et al. (2025) range (EU 90%, non-EU 50%), https://www.mdpi.com/2313-4321/10/4/122 | Assumption in sourced range |
| Battery life | mean 12 yr, SD 2.5 | Kresse et al. (2025); IEA GEVO 2026 (~15-yr lag); SD assumed | Sourced range / assumption |
| Aug-2024 lithium carbonate price (calibration) | ~$10/kg (SMM index ~74,500 CNY/t) | Shanghai Metals Market, 30 Aug 2024, https://news.metal.com/newscontent/102932169 | Sourced |
| Recycling economics (Li value, other metals, keep share, costs) | see ECON in code | IEA (2024) Recycling of Critical Minerals, Figs. 3.2-3.3, pp. 121-122, https://www.iea.org/reports/recycling-of-critical-minerals | Calibrated |
| Share of recycling at China cost | 50% | Assumption, conservative (China holds ~70% of global recycling capacity, IEA 2024c) | Assumption |
| Plant profit spread sigma | $2/kWh | Assumption; Lander et al. (2021) show wide plant variation, https://doi.org/10.1016/j.isci.2021.102787 | Assumption |
| Lithium price $10.5 and $20/kg | 2025 avg and 2026 forecast | BMI/Fitch via Northern Miner (2026), https://www.northernminer.com/?p=1003894418 | Sourced |
| Lithium price $15/kg | middle case | Top of CRU (2025) incentive range, https://www.crugroup.com/en/communities/thought-leadership/2025/how-can-LFP-recycling-be-profitable/ | Assumption |
| Check: 2050 end-of-life volumes | 5.5 TWh STEPS, >9 TWh NZE | Lombardo & Dhir (2024), IEA, https://www.iea.org/reports/ev-battery-supply-chain-sustainability | Validation |
