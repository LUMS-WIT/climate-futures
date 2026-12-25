---
title: "Project proposal (Milestone 1): Building renewables faster? Least-cost pathways for Pakistan's power sector under the NDC, 2025–2050"
---

<div class="meta">
**ENGG562/ENV462 Climate Change Governance: Science, Data & Models** · LUMS, Fall 2026 · **Author:** Muhammad Abdullah (Student ID 24280012) · Individual project · **Sector(s):** energy (electricity), with water and land/food links
</div>

| | |
|---|---|
| **Plain-language description** | Pakistan pays for many idle power plants, while households and farms are installing rooftop solar at record speed. The government's expansion plan (IGCEP 2025–35) adds renewables slowly, yet its climate pledge (NDC) promises 60% renewable power by 2030. This project asks which path is actually cheaper, how much each one emits, and what it means for water and farmland in the Indus Basin. |
| **Technical description** | Build an open, MESSAGE-style least-cost capacity-expansion model of Pakistan's national grid (2025–2050, five representative days × 24 hours, with storage) from IGCEP 2025–35 data. Validate it against 2025 generation, compare policy pathways across SSP-based demand futures, quantify uncertainty with Monte Carlo sampling, and add ex-post water and land accounting. |
| **Project nature** | Analytical: applied integrated assessment modelling (optimisation) with governance analysis |

**Research question.** What is the least-cost path for Pakistan's grid electricity to 2050, what does meeting the NDC renewable target cost compared with the IGCEP build pace, and what carbon price would deep decarbonisation require under different SSP demand futures?

**Falsifiable hypothesis.** *H1: meeting the NDC's 60% renewable target costs no more than following the IGCEP 2025–35 pace.* H1 is rejected if the present value of system costs is higher under the NDC in most plausible futures.

**Why it matters for governance.** The NDC is largely conditional on international finance (Government of Pakistan, 2025), and the official plan is produced with proprietary software whose trade-offs cannot be reproduced (ISMO, 2025). Most published Pakistan studies use simulation tools in which the analyst fixes the mix (e.g. Abbasi et al., 2021). An open, validated optimisation model can show whether the target is a cost or a saving, and which constraints (fuel contracts, build pace, rooftop solar) actually bind.

**Method (XLRM framing; Lempert et al., 2003).**

| X: uncertainties | L: levers (policies) | R: relationships | M: metrics |
|---|---|---|---|
| Technology costs, fuel prices, discount rate, demand growth (SSP3/SSP2/SSP5), hydropower availability, cooling demand | Least cost; IGCEP pace; NDC 60% renewables; deep-decarbonisation emission cap | Linear least-cost model following MESSAGEix and its Westeros tutorial (Huppmann et al., 2019) | System cost, CO₂, renewable share, implied carbon price, freshwater use, land for solar |

Scenarios follow the SSP and shared-policy-assumption framework (Riahi et al., 2017; Kriegler et al., 2014). Optimisation is preferred to simulation (LEAP) because the question asks what is cheapest under constraints; representative days avoid the bias of coarse time slices against variable renewables (Poncelet et al., 2016).

**Data (all public, no large downloads).** IGCEP 2025–35 (plant-level capacity, heat rates, costs, fuel prices, demand cases); NREL cost-decline projections (NREL, 2024; Cole et al., 2025); WAPDA and World Bank annual energy of committed dams; NEPRA generation data (validation); NDC 3.0 (targets); IPCC (2006) emission factors; NREL water and land factors (Macknick et al., 2012; Ong et al., 2013).

**Planned outputs.** (1) Base-year validation against 2025 data; (2) NDC versus IGCEP comparison across demand futures; (3) post-2035 deep-decarbonisation carbon price; (4) robustness to uncertainty, rooftop solar and climate stress, plus a water–land nexus check. Deliverables: term paper, recorded presentation, and code as a Pull Request.

**AI use.** AI tools (Claude) will be used for coding support and editing; all outputs will be manually verified against sources and by re-running the model, and disclosed in the final submission.

<div class="refs">

**References**

Abbasi, S. A., et al. (2021). Long-term optimal power generation pathways for Pakistan. *Energy Science & Engineering, 9*(12), 2252–2267. https://doi.org/10.1002/ese3.981

Cole, W., Ramasamy, V., & Turan, M. (2025). *Cost projections for utility-scale battery storage: 2025 update* (NREL/TP-6A40-93281). NREL.

Government of Pakistan. (2025). *Nationally Determined Contribution 3.0*. Ministry of Climate Change and Environmental Coordination.

Huppmann, D., et al. (2019). The MESSAGEix integrated assessment model and the ix modeling platform (ixmp). *Environmental Modelling & Software, 112*, 143–156. https://doi.org/10.1016/j.envsoft.2018.11.012

ISMO. (2025). *Indicative Generation Capacity Expansion Plan 2025–35 (Revision 2)*. NEPRA. https://nepra.org.pk/Admission%20Notices/2025/08%20Aug/IGCEP_2025-35_R2.pdf

Kriegler, E., et al. (2014). A new scenario framework for climate change research: The concept of shared climate policy assumptions. *Climatic Change, 122*, 401–414. https://doi.org/10.1007/s10584-013-0971-5

Lempert, R. J., Popper, S. W., & Bankes, S. C. (2003). *Shaping the next one hundred years* (MR-1626). RAND Corporation.

Macknick, J., Newmark, R., Heath, G., & Hallett, K. C. (2012). Operational water consumption and withdrawal factors for electricity generating technologies. *Environmental Research Letters, 7*, 045802. https://doi.org/10.1088/1748-9326/7/4/045802

NREL. (2024). *2024 Annual Technology Baseline*. https://atb.nrel.gov/electricity/2024

Ong, S., et al. (2013). *Land-use requirements for solar power plants in the United States* (NREL/TP-6A20-56290). NREL.

Poncelet, K., Delarue, E., Six, D., Duerinck, J., & D'haeseleer, W. (2016). Impact of the level of temporal and operational detail in energy-system planning models. *Applied Energy, 162*, 631–643.

Riahi, K., et al. (2017). The Shared Socioeconomic Pathways and their energy, land use, and greenhouse gas emissions implications: An overview. *Global Environmental Change, 42*, 153–168. https://doi.org/10.1016/j.gloenvcha.2016.05.009

</div>
