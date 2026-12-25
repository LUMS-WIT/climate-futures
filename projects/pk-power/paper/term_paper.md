---
title: "Building renewables faster is cheaper: least-cost pathways for Pakistan's power sector under the NDC, 2025–2050"
---

<div class="meta">
**ENGG562/ENV462 Climate Change Governance: Science, Data & Models — Term paper** · LUMS, Fall 2026<br>
**Author:** Muhammad Abdullah (Student ID 24280012) — individual project · **Code and data:** Pull Request to `LUMS-WIT/climate-futures`, folder `projects/pk-power` ([insert PR link])
</div>

<div class="keyfig">
![](figs/fig0_key.png)

**Key figure. Meeting Pakistan's 60% renewable electricity target is cheaper than following the government's current build plan, but emissions rise again after 2035 unless policy goes further.** (a) The cheapest way to meet the target under middle-of-the-road (SSP2) demand adds mostly solar and wind to hydropower, reaching 79% renewable electricity by 2050. (b) Compared with the official plan's slower pace, the target saves USD 0.7 bn and cuts power-sector emissions by 46% in 2035, and it is cheaper in 98% of 300 tested futures; keeping emissions down after 2035 needs a carbon price rising to about USD 100–170 per tonne by 2050.
</div>

# Introduction (716 words)

Pakistan's electricity system is in a paradox. Installed capacity reached 45,888 MW by June 2024, yet average utilisation was only 33.88%, and payments for idle plants now drive tariffs and circular debt (NEPRA, 2024, as reported by Business Recorder, 2024). Meanwhile demand is moving off the grid: distributed solar generation tripled from 15 to 51 TWh between FY2023 and FY2025, covering all demand growth, while grid generation fell by 3% (Ember, 2026). The government must now decide what the grid should build next. Its official plan, the Indicative Generation Capacity Expansion Plan (IGCEP) 2025–35, adds capacity slowly and keeps a large thermal fleet (ISMO, 2025). Its climate pledge, the Nationally Determined Contribution (NDC), commits to 60% renewable energy in the power mix by 2030 and about 62% of planned capacity by 2035, but makes much of this conditional on international finance (Government of Pakistan, 2025).

The two documents are rarely compared on the same footing. The IGCEP is produced with proprietary PLEXOS software whose model files are not public. Academic studies mostly use simulation tools such as LEAP, in which the analyst prescribes the capacity mix rather than letting a model choose it at least cost (e.g. Abbasi et al., 2021), and an optimisation study by the Danish Energy Agency (2023) predates the solar boom and the current IGCEP. These studies seldom represent hourly variability and storage, LNG take-or-pay contracts, or uncertainty in costs and demand, which reviews identify as central challenges for policy-relevant energy models (Pfenninger et al., 2014). Policymakers therefore cannot tell whether the NDC target is costly or cheap, which constraints bind, or how robust any answer is.

This project fills that gap with an open model built with the course's modelling tools. In the standard taxonomy of integrated assessment models (Weyant, 2017), PK-POWER is a process-based, cost-effectiveness model of one sector. Like MESSAGE, it finds the cheapest way to meet given demand under given constraints (Huppmann et al., 2019), and its equations follow the MESSAGEix Westeros tutorial, with dual values acting as prices. The study is organised with the XLRM framework of Robust Decision Making (Lempert et al., 2003; Table 1). Shared Socioeconomic Pathways set demand (Riahi et al., 2017), policy cases act as *shared climate policy assumptions* (Kriegler et al., 2014), and a climate-stress case draws on the AR6 WGI Atlas (Gutiérrez et al., 2021). Together these form a small version of the scenario matrix of the parallel process (Moss et al., 2010; van Vuuren et al., 2011). Because the course centres on the Indus Basin's water–energy–food nexus, each pathway's water and land use is also tracked through ex-post accounting. Figure 1 summarises the model and the workflow.

![](figs/fig_structure.png)

*Figure 1. (a) Reference energy system of PK-POWER, drawn in the style of MESSAGEix reference energy system diagrams: resources feed 17 generation technologies and batteries, which must meet grid demand hour by hour under policy constraints. (b) The seven-step research workflow.*

<div class="keep">

*Table 1. XLRM framing of the study (Lempert et al., 2003).*

| X: uncertainties (14) | L: policy levers (4) | R: relationships | M: metrics |
|---|---|---|---|
| Solar, wind, battery and imported-coal capital costs and the rates at which they fall; LNG, imported-coal and Thar coal prices; discount rate; demand growth (SSP3–SSP5); hydropower availability; cooling demand | **LC:** least cost, existing contracts. **CP:** IGCEP 2025–35 renewable build pace. **NDC:** 60% renewables from 2030 (62% from 2035). **DEEP:** NDC plus a CO₂ cap falling from 15 Mt (2035) to 3 Mt (2050) | PK-POWER least-cost linear programme (Methods note; Appendix E) | Present value of system cost; annual and cumulative CO₂; renewable share; implied carbon and renewable-target prices; freshwater consumption; land for solar |


</div>

The research question is: **What is the least-cost path for Pakistan's grid electricity to 2050, what does meeting the NDC renewable target cost compared with the IGCEP build pace, and what carbon price would deep decarbonisation require under different SSP demand futures?** The central, falsifiable hypothesis is **H1: meeting the NDC target costs no more than following the IGCEP pace.** Three sub-questions follow: can the model reproduce how the grid ran in 2025; what are the water and land consequences of each pathway; and how robust are the answers to uncertain costs, demand, rooftop solar and climate impacts?

The question matters for three reasons. AR6 WGIII warns that new fossil infrastructure risks locking in emissions and stranding assets (Clarke et al., 2022), and Pakistan already pays for stranded capacity. Because the NDC is largely conditional on finance, knowing which measures pay for themselves helps prioritise scarce domestic money. And the analysis surfaces institutional levers that cost models usually hide, such as fuel contracts and how targets are counted.

The paper presents four key outputs, one per section. (1) The model reproduces the 2025 grid only once LNG take-or-pay contracts are included, and those contracts cost the power system about USD 1 bn a year. (2) Meeting the NDC target is cheaper than the IGCEP pace in almost every future tested, and it saves water while using little farmland. (3) After 2035, emissions rebound unless policy goes further; deep decarbonisation needs a carbon price of about USD 100–170 per tonne by 2050. (4) These results are robust to uncertainty, but rooftop solar changes what the grid must build and how targets should be counted.

# 1. The model reproduces Pakistan's 2025 grid only once LNG take-or-pay contracts are added, and those contracts cost about USD 0.9–1.0 bn a year (273 words)

**Evidence.** Figure 2 compares PK-POWER's 2025 dispatch with NEPRA's reported generation shares for FY2024–25 (127,159 GWh; Express Tribune, 2025). Pure merit-order dispatch gets the picture wrong. It runs cheap coal hard (30.9% of generation against 19.4% in reality) and almost no regasified LNG (RLNG; 0.7% against 17.5%). The mean absolute error is 5.7 percentage points.

One institutional fact cuts the error to 1.5 points: the minimum RLNG offtake imposed by take-or-pay contracts. Pakistan buys about 108 Qatari cargoes a year on these terms, and its four government RLNG plants were designed as must-run units (Profit, 2025; Geo News, 2025). Two observed supply limits bring the error to 1.1 points. Thar coal runs at 58% availability, and local gas is capped at its 8.8% share because supply, not price, limits it. The calibrated grid emission factor (0.285 kg CO₂/kWh) is within 3% of the official value (ISMO, 2025).

![](figs/fig1_validation.png)

*Figure 2. Validation of 2025 generation shares: NEPRA actuals versus PK-POWER under merit-order dispatch, with LNG take-or-pay, and with Thar and gas supply limits. Mean absolute error: 5.7, 1.5 and 1.1 percentage points.*

**Analysis.** Running the least-cost case with and without the RLNG minimum isolates the cost of the contracts. They add USD 0.91 bn to system costs in 2025 and USD 0.98 bn in 2030, or USD 7.3 bn in present value. The main contracts expire in 2031–32 (S&P Global, 2025). They also crowd out renewables: in 2030 the renewable share falls from 65% to 58%, and emissions rise from 24.7 to 30.2 Mt CO₂.

**Implication for governance.** Pakistan's largest near-term cost driver is a contract, not a technology. This supports the current push to defer cargoes and renegotiate Qatari prices (IEEFA, 2026). Each year of flexibility gained before 2031 is worth up to about USD 1 bn, and it makes room for the renewables the NDC requires.

# 2. Meeting the NDC's 60% renewable target is cheaper than following the IGCEP's slower build pace in almost all futures tested, and it uses less water (377 words)

**Evidence.** Figure 3 compares two cases under SSP2 demand. In the current-plans case (CP), utility solar and wind follow the IGCEP pace (11.5 GW of solar and 5.1 GW of wind by 2035). In the NDC case, 60% renewables is required and the model chooses what to build. The NDC case builds 11 GW of utility solar by 2030 instead of 6 GW, and burns less coal and gas. It cuts emissions by 22% in 2030 and 46% in 2035, and by 107 Mt in total to 2050. It also costs USD 0.74 bn less in present value (−1.5%). Even without a target, the least-cost path reaches 58% renewables by 2030, so meeting 60% costs only about USD 5 per tonne of CO₂ avoided.

![](figs/fig2_ndc_vs_cp.png)

*Figure 3. (a) Generation mix under the IGCEP pace (CP) and the NDC target, SSP2 demand. (b) Difference in the present value of 2025–50 system costs (NDC minus CP) and in cumulative CO₂ under different demand futures and stresses.*

**Analysis.** The NDC is cheaper in all three demand futures. The saving is largest under fast growth (SSP5, USD 2.01 bn) and climate stress (USD 1.45 bn), and smallest under slow growth (SSP3, USD 0.19 bn). What holds the IGCEP path back is its build pace, not cost: at USD 489/kW, utility solar is the cheapest new source, as AR6 also finds (Clarke et al., 2022). Figure 4 shows the trade-off. In 2035 the NDC path invests about USD 0.4 bn a year more but saves USD 0.7 bn a year in fuel. By 2050 both fleets converge at about 133 GW.

![](figs/fig_buildout.png)

*Figure 4. (a) Installed capacity by technology under CP, NDC and DEEP (SSP2 demand), with batteries shown separately. (b) Annual avoidable system cost, split into fuel and variable operation and into investment annuities plus fixed operation for new plants, CP versus NDC.*

**Water and food.** With published water factors (Macknick et al., 2012), the NDC path uses 22% less freshwater for generation in 2030 and 27% less in 2035 (Figure 5a). The saving holds for every cooling technology. Solar farms need little land: under 0.7% of Pakistan's cultivated area by 2050, even if all were on farmland (Figure 5b; Ong et al., 2013; Pakistan Bureau of Statistics, 2024). Reservoir evaporation is far larger, but the same in every scenario.

![](figs/fig5_nexus.png)

*Figure 5. Ex-post nexus accounting for SSP2. (a) Operational freshwater consumption of electricity generation (bars: tower-cooling medians; whiskers: range across cooling technologies; hydropower excluded). (b) Land for utility solar as a share of cultivated area (bar: total site area; line: direct area).*

**Implication for governance.** The NDC target is a least-regret measure, not a cost that needs foreign finance. The real constraint is delivery: about 2.2 GW of utility solar a year, against roughly 1.1 GW built to date (Renewables First, 2025). That pace is plausible in a market that imported about 17 GW of panels in 2024 (Ember, as reported by Arab News, 2025). It needs competitive auctions, grid connections and a faster IGCEP pace.

# 3. After 2035, emissions rebound unless policy goes further; deep decarbonisation needs a carbon price rising to about USD 100–170 per tonne by 2050 (306 words)

**Evidence.** The NDC target alone stops working after 2035 (Figure 7a). Under SSP2, emissions fall to 16.4 Mt in 2035 and then climb back to about 27–28 Mt by 2050. Three forces drive this. Demand roughly doubles, to about 300 TWh. Hydropower additions end. And new imported coal, at USD 744/kW, becomes the cheapest option for night-time load: 3.9 GW is built by 2050. Renewables already exceed the 62% floor (79% by 2050), so the target no longer binds. This is the lock-in risk that AR6 warns about (Clarke et al., 2022).

Figure 6 shows why. In 2050, midday solar reaches 40 GW and charges 11 GW of batteries. Nights, however, still rely on hydropower, gas turbines, wind and coal, including the new coal units. The evening and night-time cooling peak decides whether coal returns.

![](figs/fig_dispatch.png)

*Figure 6. Hourly dispatch on the summer-peak representative day in the NDC case, SSP2 demand: (a) 2035, (b) 2050. Generation above the demand line charges the batteries.*

![](figs/fig3_deep.png)

*Figure 7. (a) Power-sector CO₂ under the four policy cases (SSP2); whiskers show the Monte Carlo 5–95% range. (b) Shadow carbon price of the deep-decarbonisation cap for SSP3 and SSP2 demand, with Monte Carlo spread.*

**Analysis.** The DEEP case caps emissions at 15 Mt in 2035, falling to 3 Mt in 2050. The cap's shadow price is the carbon price that would achieve the same result, as in the Westeros exercise. Under SSP2 it rises from near zero in 2035 to USD 40/t in 2040 and USD 104/t in 2050. The model responds with more solar (60 GW), more batteries (18.5 GW) and 3.1 GW of nuclear, and builds no new coal. The extra cost is USD 1.2 bn (+2.4%), about USD 4 per tonne avoided. Across the Monte Carlo draws the 2050 price has a median of USD 167/t. It exceeds USD 500/t in 29% of draws, all with fast demand growth.

**Implication for governance.** Pakistan's next NDC should add a post-2035 emissions benchmark for power and a clear signal against new imported coal. A carbon price or standard of about USD 25–40/t in 2040, rising to USD 100–170/t by 2050, is the order of magnitude needed. Article 6 carbon-market revenues could help finance it.

# 4. The conclusions are robust to cost and demand uncertainty, but rooftop solar changes what the grid must build and how targets should be counted (292 words)

**Evidence.** Figure 8 summarises 300 Monte Carlo draws over 14 uncertain inputs, including costs, fuel prices, the discount rate, demand growth and hydropower. The NDC is cheaper than CP in 98% of draws, with a median saving of USD 1.23 bn. It gains most when demand grows fast (Spearman ρ = −0.63). It gains least when solar is expensive (ρ = +0.37), capital is costly (ρ = +0.32) or hydropower is plentiful (ρ = +0.31). A slower solar build still leaves it USD 0.88 bn cheaper. Without a target, the least-cost path reaches 60% renewables in only 18% of draws, so the target matters. New imported coal above 1 GW appears by 2050 in 71% of NDC draws, confirming the lock-in risk.

![](figs/fig4_montecarlo.png)

*Figure 8. (a) Distribution of the NDC–CP cost difference across Monte Carlo draws. (b) Spearman rank correlations between uncertain inputs and that difference.*

**Analysis.** Rooftop solar is a structural change, not just an uncertain input. In the ROOF test, behind-the-meter solar grows by a further 20 GW by 2030 and 50 GW by 2050. Midday grid demand collapses, and almost no utility solar is built before 2035. Grid costs fall by USD 9.6 bn, but thermal plants run less: their capacity factor drops from 29% to 21% in 2030, deepening the idle-capacity problem. Accounting also matters. In 2030 the grid-only renewable share is 51%, but it is 60% once rooftop output is counted. A target on grid output alone then costs USD 0.3 bn more, because wind must be built to meet a target that rooftops already meet.

**Implication for governance.** The NDC should count distributed solar in its renewable target; the NDC itself recognises its role (Government of Pakistan, 2025). Planning should shift from adding energy to adding flexibility: batteries, demand response and evening capacity. Tariffs should share the fixed costs of idle plants fairly, so that households without rooftop panels do not carry them alone.

# Methods note (554 words)

**Workflow, model and tools.** The work followed seven steps (Figure 1b): data compilation, model building, 2025 validation, scenario runs, Monte Carlo analysis, nexus accounting and interpretation. PK-POWER is a linear programme written in Python and solved with HiGHS (Huangfu & Hall, 2018) through SciPy (Virtanen et al., 2020); figures use Matplotlib. Its structure mirrors MESSAGEix and its Westeros tutorial (Huppmann et al., 2019), and Appendix E gives the formulation. It chooses new capacity of seven candidate technologies in each five-year period from 2030 to 2050, together with hourly dispatch and storage operation, to minimise the discounted (10% real) cost of investment, operation and fuel. Constraints enforce an hourly energy balance, capacity factors, daily hydropower budgets, storage dynamics, build limits, a 10% reserve margin and, by scenario, a renewable share, an emission cap or a minimum RLNG offtake. Five representative days of 24 hours capture seasonality, storage and the night-time cooling peak, since coarse time slices bias models against variable renewables (Poncelet et al., 2016; Nahmmacher et al., 2016).

**Data** (all accessed 25 December 2026; Appendix A lists every value). Capacity, retirements, plant heat rates and fuel prices (48 plants, Table B-2), candidate costs and demand come from [IGCEP 2025–35](https://nepra.org.pk/Admission%20Notices/2025/08%20Aug/IGCEP_2025-35_R2.pdf) (ISMO, 2025). Cost declines come from the [NREL Annual Technology Baseline](https://atb.nrel.gov/electricity/2024/utility-scale_pv) (NREL, 2024) and [NREL battery projections](https://docs.nrel.gov/docs/fy25osti/93281.pdf) (Cole et al., 2025). Hydropower energy is FY2025 output plus each committed dam's published energy ([WAPDA](https://wapda.gov.pk), 2026; [Dawn](https://www.dawn.com/news/1839313), 2024). Validation uses NEPRA's FY2024–25 generation shares ([Express Tribune](https://tribune.com.pk/story/2557157/power-generation-stabilises-after-falling-for-two-years), 2025). Water and land factors come from Macknick et al. (2012) and Ong et al. (2013), and emission factors from IPCC (2006).

**Scenarios and uncertainty.** IGCEP's Low, Medium and High demand cases stand in for SSP3, SSP2 and SSP5, because their GDP assumptions rank the same way. Stress tests add 20–50 GW of rooftop solar, or hotter summers with less hydropower (Appendix B). For uncertainty, 300 Latin-hypercube draws (McKay et al., 1979) over 14 inputs (Appendix D) are each solved for four policies (1,200 runs). Water and land use are computed after the optimisation, with ranges rather than single values.

**Why optimisation.** A simulation tool such as LEAP would require me to choose the capacity mix myself, and a cost–benefit IAM lacks technology detail. Optimisation answers "what is cheapest under these constraints?" directly, and its dual values give carbon and renewable-target prices.

**Assumptions and checks.** Key assumptions are a single national node, representative days, perfect foresight, synthetic hourly profiles, stated build limits and post-2035 lifetimes, and existing-plant capacity payments treated as sunk. One IGCEP heat rate (Uch, 3.72 GJ/MWh, implying 97% efficiency) was excluded as a printing error. Results were checked in four ways: a back-test against 2025 generation (Section 1; Trutnevyte, 2016); the plausibility of dual values; the Monte Carlo analysis; and a script that regenerates every reported number. Results indicate direction and magnitude, not plant-level plans.

**Code.** All code, data and outputs are in the Pull Request ([insert PR link]), organised following DeCarolis et al. (2017); `src/report_numbers.py` regenerates every number in this paper.

**AI use.** Claude (Anthropic) was used to debug the model code and structure the sentences. Every input was checked against its source table, the model was validated against NEPRA data, all scripts were re-run from scratch, and the author reviewed every interpretation against the results.

# Author contributions

Individual project. I, Muhammad Abdullah, defined the research question, compiled and checked the input data against the source documents, ran the model, interpreted the results and wrote the paper.

# Presentation feedback

The presentation is being delivered as a recorded video after this submission. The paper anticipates likely questions by including a base-year validation (Section 1) and a full uncertainty analysis (Section 4).

# References

<div class="refs">

Abbasi, S. A., Harijan, K., Khan, M. W. A., Mengal, A., Shaikh, F., Memon, Z. A., Mirjat, N. H., & Kumar, L. (2021). Long-term optimal power generation pathways for Pakistan. *Energy Science & Engineering, 9*(12), 2252–2267. https://doi.org/10.1002/ese3.981

Arab News. (2025). Saudi Arabia, Pakistan rank as top solar markets in 2024: Report. https://www.arabnews.pk/node/2597108 (accessed 25 December 2026)

Business Recorder. (2024). Surge in capacity drives up electricity production cost, NEPRA report reveals. https://www.brecorder.com/news/40340428 (accessed 25 December 2026)

Clarke, L., Wei, Y.-M., de la Vega Navarro, A., Garg, A., Hahmann, A. N., Khennas, S., Azevedo, I. M. L., Löschel, A., Singh, A. K., Steg, L., Strbac, G., & Wada, K. (2022). Energy systems. In *Climate Change 2022: Mitigation of Climate Change. Contribution of Working Group III to the Sixth Assessment Report of the IPCC* Cambridge University Press. https://doi.org/10.1017/9781009157926.008

Cole, W., Ramasamy, V., & Turan, M. (2025). *Cost projections for utility-scale battery storage: 2025 update* (NREL/TP-6A40-93281). National Renewable Energy Laboratory. https://docs.nrel.gov/docs/fy25osti/93281.pdf

Danish Energy Agency. (2023). *Pakistan's power sector towards 2045: Scenarios supporting Pakistan's long-term energy planning for a greener future*. https://ens.dk/media/5661/download (accessed 25 December 2026)

Dawn. (2024, June 12). World Bank okays $1bn for Dasu dam project. https://www.dawn.com/news/1839313 (accessed 25 December 2026)

DeCarolis, J., Daly, H., Dodds, P., Keppo, I., Li, F., McDowall, W., Pye, S., Strachan, N., Trutnevyte, E., Usher, W., Winning, M., Yeh, S., & Zeyringer, M. (2017). Formalizing best practice for energy system optimization modelling. *Applied Energy, 194*, 184–198. https://doi.org/10.1016/j.apenergy.2017.03.001

Ember. (2026, June 25). The solarisation of Pakistan's energy economy. https://ember-energy.org/latest-insights/the-solarisation-of-pakistans-energy-economy/ (accessed 25 December 2026)

Energy-Storage.news. (2025, December). Battery storage system prices continue to fall sharply, BNEF and Ember reports find. https://www.energy-storage.news/battery-storage-system-prices-continue-to-fall-sharply-bnef-and-ember-reports-find/ (accessed 25 December 2026)

Express Tribune. (2025). Power generation stabilises after falling for two years. https://tribune.com.pk/story/2557157/power-generation-stabilises-after-falling-for-two-years (accessed 25 December 2026)

Geo News. (2025). Govt to respond to Qatar on LNG cargo deferment beyond 2030. https://www.geo.tv/latest/623779-govt-to-respond-to-qatar-on-lng-cargo-deferment-beyond-2030 (accessed 25 December 2026)

Government of Pakistan. (2025). *Nationally Determined Contribution 3.0*. Ministry of Climate Change and Environmental Coordination.

Gutiérrez, J. M., Jones, R. G., Narisma, G. T., et al. (2021). Atlas. In *Climate Change 2021: The Physical Science Basis. Contribution of Working Group I to the Sixth Assessment Report of the IPCC* Cambridge University Press. https://doi.org/10.1017/9781009157896.021

Huangfu, Q., & Hall, J. A. J. (2018). Parallelizing the dual revised simplex method. *Mathematical Programming Computation, 10*(1), 119–142. https://doi.org/10.1007/s12532-017-0130-5

Huppmann, D., Gidden, M., Fricko, O., Kolp, P., Orthofer, C., Pimmer, M., Kushin, N., Vinca, A., Mastrucci, A., Riahi, K., & Krey, V. (2019). The MESSAGEix integrated assessment model and the ix modeling platform (ixmp). *Environmental Modelling & Software, 112*, 143–156. https://doi.org/10.1016/j.envsoft.2018.11.012

IEEFA. (2026, March). *Pakistan's LNG surplus crisis: Assessing evolving energy dynamics and the need for flexibility* (Briefing note). Institute for Energy Economics and Financial Analysis. https://ieefa.org (accessed 25 December 2026)

IPCC. (2006). *2006 IPCC Guidelines for National Greenhouse Gas Inventories, Volume 2: Energy*. IGES.

ISMO (Independent System and Market Operator). (2025). *Indicative Generation Capacity Expansion Plan 2025–35 (Revision 2)*. Submitted to NEPRA. https://nepra.org.pk/Admission%20Notices/2025/08%20Aug/IGCEP_2025-35_R2.pdf (accessed 25 December 2026)

Kriegler, E., Edmonds, J., Hallegatte, S., Ebi, K. L., Kram, T., Riahi, K., Winkler, H., & van Vuuren, D. P. (2014). A new scenario framework for climate change research: The concept of shared climate policy assumptions. *Climatic Change, 122*, 401–414. https://doi.org/10.1007/s10584-013-0971-5

Lempert, R. J., Popper, S. W., & Bankes, S. C. (2003). *Shaping the next one hundred years: New methods for quantitative, long-term policy analysis* (MR-1626). RAND Corporation. https://www.rand.org/pubs/monograph_reports/MR1626.html

Macknick, J., Newmark, R., Heath, G., & Hallett, K. C. (2012). Operational water consumption and withdrawal factors for electricity generating technologies: A review of existing literature. *Environmental Research Letters, 7*(4), 045802. https://doi.org/10.1088/1748-9326/7/4/045802

McKay, M. D., Beckman, R. J., & Conover, W. J. (1979). A comparison of three methods for selecting values of input variables in the analysis of output from a computer code. *Technometrics, 21*(2), 239–245.

Moss, R. H., Edmonds, J. A., Hibbard, K. A., Manning, M. R., Rose, S. K., van Vuuren, D. P., et al. (2010). The next generation of scenarios for climate change research and assessment. *Nature, 463*, 747–756. https://doi.org/10.1038/nature08823

Nahmmacher, P., Schmid, E., Hirth, L., & Knopf, B. (2016). Carpe diem: A novel approach to select representative days for long-term power system modeling. *Energy, 112*, 430–442.

NREL (National Renewable Energy Laboratory). (2024). *2024 Annual Technology Baseline: Utility-scale PV; Land-based wind*. https://atb.nrel.gov/electricity/2024/utility-scale_pv (accessed 25 December 2026)

Ong, S., Campbell, C., Denholm, P., Margolis, R., & Heath, G. (2013). *Land-use requirements for solar power plants in the United States* (NREL/TP-6A20-56290). National Renewable Energy Laboratory. https://www.osti.gov/biblio/1086349

Pakistan Bureau of Statistics. (2024). *7th Agricultural Census 2024: Key findings*. https://www.pbs.gov.pk/sites/default/files/agriculture/agri_census_2024/material/pakistan.pdf (accessed 25 December 2026)

Pfenninger, S., Hawkes, A., & Keirstead, J. (2014). Energy systems modeling for twenty-first century energy challenges. *Renewable and Sustainable Energy Reviews, 33*, 74–86. https://doi.org/10.1016/j.rser.2014.02.003

Poncelet, K., Delarue, E., Six, D., Duerinck, J., & D'haeseleer, W. (2016). Impact of the level of temporal and operational detail in energy-system planning models. *Applied Energy, 162*, 631–643.

Profit (Pakistan Today). (2025, August 22). ECC authorises Petroleum Division to renegotiate Qatar LNG deals. https://profit.pakistantoday.com.pk/2025/08/22/ecc-authorises-petroleum-division-to-renegotiate-qatar-lng-deals/ (accessed 25 December 2026)

Renewables First. (2025). *Pakistan Electricity Review 2025*. https://uploads.renewablesfirst.org/Pakistan_Electricity_Review_2025_80753f62aa.pdf (accessed 25 December 2026)

Riahi, K., van Vuuren, D. P., Kriegler, E., Edmonds, J., O'Neill, B. C., Fujimori, S., et al. (2017). The Shared Socioeconomic Pathways and their energy, land use, and greenhouse gas emissions implications: An overview. *Global Environmental Change, 42*, 153–168. https://doi.org/10.1016/j.gloenvcha.2016.05.009

S&P Global Commodity Insights. (2025, February 18). Pakistan plans to renegotiate LNG prices under 15-year contract with QatarEnergy. https://www.spglobal.com/energy/en/news-research/latest-news/lng/021825-pakistan-plans-to-renegotiate-lng-prices-under-15-year-contract-with-qatarenergy (accessed 25 December 2026)

Trutnevyte, E. (2016). Does cost optimization approximate the real-world energy transition? *Energy, 106*, 182–193.

van Vuuren, D. P., Edmonds, J., Kainuma, M., Riahi, K., Thomson, A., Hibbard, K., et al. (2011). The representative concentration pathways: An overview. *Climatic Change, 109*, 5–31. https://doi.org/10.1007/s10584-011-0148-z

Virtanen, P., Gommers, R., Oliphant, T. E., et al. (2020). SciPy 1.0: Fundamental algorithms for scientific computing in Python. *Nature Methods, 17*, 261–272. https://doi.org/10.1038/s41592-019-0686-2

Weyant, J. (2017). Some contributions of integrated assessment models of global climate change. *Review of Environmental Economics and Policy, 11*(1), 115–137. https://doi.org/10.1093/reep/rew018

WAPDA (Water and Power Development Authority). (2026). Project pages: Tarbela 5th Extension; Mohmand Dam Hydropower Project; Diamer Basha Dam Project. https://wapda.gov.pk (accessed 25 December 2026)

</div>

# Appendix A. Input data and sources

*Table 2. Every model input, the value used and its source. Values marked "stated assumption" are the only inputs not taken directly from a published source; each is varied in the Monte Carlo analysis or a stress test.*

| Input | Value used | Source |
|---|---|---|
| Existing fleet, 2025 | 39.1 GW: hydro 11.6, RLNG 9.3, imported coal 4.7, nuclear 3.5, Thar coal 3.3, local gas 2.5, wind 1.8, RFO 1.2, solar 0.75, bagasse 0.36 | IGCEP Tables B-1 and C-6; Charts 2-2 and 2-4 |
| Fleet to 2035 | Year-wise retirements; 2035 matches the reference case (21.4 GW hydro, 8.2 GW RLNG, 4.7 GW nuclear) | IGCEP Tables 5-2, C-6, 6-5 and 6-8 |
| Fleet after 2035 | Gas and coal retire at 30 years, Chashma-1 at 40 years | Stated assumption |
| Heat rates, existing plants | RLNG 7.41, local gas 7.69, RFO 8.36, imported coal 9.19, Thar coal 9.43, nuclear 10.34 GJ/MWh (capacity-weighted, 48 plants) | IGCEP Table B-2 |
| Fuel prices | RLNG 12.27, local gas 4.94, imported coal 5.66, Thar coal 2.32, RFO 13.99, nuclear 0.63 USD/GJ | IGCEP Table B-2 |
| Candidate capital costs, 2025 | Solar 489, wind 996, CCGT 721, OCGT 567, imported coal 744, Thar coal 1,656, nuclear 3,466 USD/kW | IGCEP Tables 5-3 and 5-4 |
| Cost declines | Solar −54% by 2050; wind −11% by 2030, then flat; batteries 325 → 178 USD/kWh | NREL (2024); Cole et al. (2025) |
| Hydropower energy | 40.0 TWh (FY2025) → 59.3 TWh (2030) → 77.4 TWh (2035 onwards). Tarbela-5 adds 1,347 GWh, Dasu-I 12,225, Mohmand 2,862 and Diamer-Bhasha 18,097 GWh a year | NEPRA (via Express Tribune, 2025); WAPDA (2026); Dawn (2024) |
| Demand | 136.8 TWh in 2025; growth of 2.6%, 3.5% or 4.4% a year to 2035 (SSP3/SSP2/SSP5) | IGCEP Table E1 |
| Load shape | Load factor 0.58, matching IGCEP's 2024 energy and peak | IGCEP |
| Hourly solar and wind profiles | Solar geometry at 30°N; Gharo–Jhimpir monsoon wind pattern, both scaled to IGCEP capacity factors | Stated assumption |
| Build limits | Solar 15, wind 5, batteries 10, Thar and imported coal 2, nuclear 1.2 GW per five years | Stated assumption |
| Discount rate | 10% real | IGCEP Table 5-1 |
| Emission factors | Natural gas 56.1, bituminous coal 94.6, lignite 101, residual fuel oil 77.4 kg CO₂/GJ | IPCC (2006) |
| Validation data | FY2024–25 generation shares (127,159 GWh) | NEPRA via Express Tribune (2025) |
| Water factors | Consumption by technology and cooling type (low, central, high) | Macknick et al. (2012) |
| Land for solar | 2.9–3.4 acres per GWh a year | Ong et al. (2013) |
| Cultivated land | 52.79 million acres | Pakistan Bureau of Statistics (2024) |

# Appendix B. Scenario definitions

*Table 3. Policy cases, demand futures and stress tests (20 optimisation runs, plus three validation runs).*

| Run | Definition |
|---|---|
| LC | Least cost. RLNG must supply at least 17.5% of generation in 2025 and 10% in 2030 (take-or-pay). 2025 calibration: Thar coal availability 58%; local gas capped at its observed 8.8% share |
| CP | LC plus the IGCEP pace: new utility solar at most 6.0 GW by 2030 and 10.8 GW by 2035; new wind at most 1.5 and 3.3 GW |
| NDC | LC plus renewables (including hydropower) at least 60% of generation from 2030 and 62% from 2035 |
| DEEP | NDC plus a CO₂ cap of 15, 10, 6 and 3 Mt in 2035, 2040, 2045 and 2050 |
| SSP3 / SSP2 / SSP5 | Demand growth of 2.6% / 3.5% / 4.4% a year to 2035, then 2.2% / 3.0% / 3.8% |
| ROOF | Extra behind-the-meter solar of 20, 30, 40, 45 and 50 GW in 2030–2050 |
| HEAT | Summer demand up to 6% higher and hydropower up to 10% lower by 2050 |
| Slower solar build | Utility-solar build limit cut from 15 to 10 GW per five years |
| No LNG contracts | LC without the RLNG minimum |
| Validation (3 runs) | 2025 dispatch of the existing fleet: merit order; plus contracts; plus calibration |

# Appendix C. Full scenario results

*Table 4. Results of all 20 scenario runs. NPV is the present value of avoidable system costs, 2025–2050, at 10%.*

| Run | NPV 2025–50 (bn USD) | Cumulative CO₂ (Mt) | RE share 2030 | CO₂ 2030 (Mt) | CO₂ 2035 (Mt) | CO₂ 2050 (Mt) | RE share 2050 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Least cost (LC), SSP3 | 41.19 | 749 | 56% | 29.9 | 15.1 | 21.7 | 77% |
| IGCEP pace (CP), SSP3 | 41.52 | 787 | 54% | 31.3 | 22.4 | 21.7 | 77% |
| NDC 60% RE, SSP3 | 41.33 | 722 | 60% | 24.4 | 15.1 | 21.7 | 77% |
| Deep decarbonisation, SSP3 | 42.12 | 487 | 60% | 24.4 | 15.0 | 3.0 | 84% |
| Least cost (LC), SSP2 | 48.55 | 810 | 58% | 30.2 | 16.4 | 27.2 | 79% |
| IGCEP pace (CP), SSP2 | 49.38 | 900 | 52% | 34.3 | 30.5 | 27.8 | 79% |
| NDC 60% RE, SSP2 | 48.64 | 793 | 60% | 26.7 | 16.4 | 27.2 | 79% |
| Deep decarbonisation, SSP2 | 49.82 | 498 | 60% | 26.7 | 15.0 | 3.0 | 82% |
| Least cost (LC), SSP5 | 57.60 | 949 | 59% | 30.5 | 15.9 | 42.5 | 76% |
| IGCEP pace (CP), SSP5 | 59.64 | 1,226 | 50% | 37.4 | 36.2 | 51.4 | 70% |
| NDC 60% RE, SSP5 | 57.63 | 952 | 60% | 29.0 | 16.1 | 43.2 | 75% |
| Deep decarbonisation, SSP5 | 61.54 | 382 | 66% | 20.1 | 4.8 | 3.0 | 81% |
| CP, SSP2 + rooftop surge | 39.79 | 828 | 51% | 28.8 | 17.9 | 27.8 | 72% |
| NDC, SSP2 + rooftop surge | 40.06 | 728 | 60% | 16.9 | 13.4 | 26.4 | 73% |
| DEEP, SSP2 + rooftop surge | 41.22 | 441 | 60% | 16.9 | 13.4 | 3.0 | 77% |
| CP, SSP2 + heat stress | 54.03 | 1,013 | 48% | 37.2 | 37.0 | 29.0 | 79% |
| NDC, SSP2 + heat stress | 52.58 | 783 | 60% | 26.9 | 14.2 | 26.6 | 80% |
| CP, SSP2 + slower solar build | 49.56 | 975 | 52% | 34.3 | 30.4 | 32.3 | 76% |
| NDC, SSP2 + slower solar build | 48.68 | 804 | 60% | 26.7 | 17.6 | 30.3 | 78% |
| LC, SSP2, no LNG contracts | 41.25 | 834 | 65% | 24.7 | 16.3 | 27.2 | 79% |

# Appendix D. Monte Carlo inputs

*Table 5. The 14 uncertain inputs, sampled uniformly by Latin hypercube (300 draws, seed 562).*

| Input | Range | Basis |
|---|---|---|
| Solar capital cost, 2025 | 380–600 USD/kW | Around IGCEP's 489 |
| Solar cost in 2050 relative to 2025 | 0.38–0.58 | NREL ATB Advanced to Conservative |
| Wind capital cost, 2025 | 850–1,300 USD/kW | Around IGCEP's 996 |
| Wind cost in 2050 relative to 2025 | 0.86–0.96 | NREL ATB Advanced to Conservative |
| Battery cost, 2025 | 150–600 USD/kWh | BloombergNEF global average (Energy-Storage.news, 2025) to IGCEP's estimate |
| Battery cost in 2050 relative to 2025 | 0.34–1.00 | NREL low to high case (Cole et al., 2025) |
| Imported-coal capital cost | 744–1,600 USD/kW | IGCEP brownfield cost to the range of coal options in IGCEP Table 5-3 |
| RLNG price | ×0.70–1.40 | Stated range around IGCEP |
| Imported-coal price | ×0.70–1.40 | Stated range around IGCEP |
| Thar coal price | ×0.80–1.50 | Stated range around IGCEP |
| Discount rate | 7–13% | Around IGCEP's 10% |
| Demand growth to 2035 | 2.6–4.4% a year | IGCEP Low to High demand cases |
| Hydropower availability | ×0.85–1.10 | Stated wet-to-dry year range |
| Summer cooling-demand uplift | 0–8% | Stated range informed by the AR6 WGI Atlas |

# Appendix E. Model formulation

For periods $p$, representative days $d$ (weight $w_d$ days) and hours $h$, the model chooses new capacity $x_{t,v}$ of each candidate technology $t$ built in period $v$, generation $g_{t,p,d,h}$, battery charging $c_{p,d,h}$, discharging $q_{p,d,h}$ and state of charge $s_{p,d,h}$, and unserved energy $u_{p,d,h}$. With existing capacity $K^{ex}_{t,p}$, total capacity is $K_{t,p} = K^{ex}_{t,p} + \sum_{v \le p < v+L_t} x_{t,v}$.

**Objective** (present value of avoidable system cost, discount factor $\delta_p$, five years per period):

$$\min \sum_p 5\,\delta_p \Big[ \sum_{t,v} x_{t,v}\big(I_{t,v}\,\mathrm{CRF}_t + F_t\big) + \sum_{t,d,h} w_d\, g_{t,p,d,h}\,(\eta_t\,\pi_{f(t)} + V_t) + \sum_{d,h} w_d\, \mathrm{VoLL}\; u_{p,d,h} \Big]$$

**Hourly energy balance**: $\sum_t g_{t,p,d,h} + q_{p,d,h} - c_{p,d,h} + u_{p,d,h} = D_{p,d,h}$

**Capacity and availability**: $g_{t,p,d,h} \le \phi_{t,d,h}\,K_{t,p}$, with a nuclear minimum $g \ge 0.6\,K$

**Hydropower energy**: $\sum_h g_{\mathrm{hyd},p,d,h} \le 24\,\phi^{\mathrm{hyd}}_d\,E_p \big/ \big(24 \sum_{d'} w_{d'}\phi^{\mathrm{hyd}}_{d'}\big)$, where $E_p$ is annual hydropower energy (Appendix A)

**Storage**: $s_{p,d,h} = s_{p,d,h-1} + \sqrt{0.85}\,c_{p,d,h} - q_{p,d,h}/\sqrt{0.85}$, with $s \le 4\,K_{\mathrm{bess},p}$ and $c, q \le K_{\mathrm{bess},p}$

**Reserve margin**: $\sum_t \kappa_t\, K_{t,p} \ge 1.1\,\max_{d,h} D_{p,d,h}$

**Renewable share** (NDC, DEEP): $\sum_{t \in RE} \sum_{d,h} w_d\, g_{t,p,d,h} \ge \theta_p \sum_t \sum_{d,h} w_d\, g_{t,p,d,h}$; its dual is the renewable-target price

**Emission cap** (DEEP): $\sum_{t,d,h} w_d\, g_{t,p,d,h}\,\eta_t\, e_{f(t)} \le \bar{C}_p$; its dual $\lambda_p$, divided by $5\,\delta_p$, is the carbon price in USD per tonne

**Take-or-pay**: $\sum_{d,h} w_d\, g_{\mathrm{rlng},p,d,h} \ge m_p \sum_t \sum_{d,h} w_d\, g_{t,p,d,h}$

**Build limits**: $x_{t,v} \le \bar{X}_t$ and, in CP, $\sum_{v \le p} x_{t,v} \le \bar{X}^{\mathrm{cum}}_{t,p}$

Here $I$ is capital cost, $\mathrm{CRF}$ the capital recovery factor, $F$ and $V$ fixed and variable operation costs, $\eta$ heat rate, $\pi$ fuel price, $e$ the fuel emission factor, $\phi$ hourly capacity factors and $\kappa$ firm-capacity credits.
