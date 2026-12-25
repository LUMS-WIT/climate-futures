# Lithium circularity under the NMC to LFP battery transition

Code and outputs for the ENGG562/ENV462 term paper *The economics of lithium circularity under the NMC to LFP transition*.

**Research question.** How does the shift from NMC to LFP battery chemistries influence the economic viability of lithium recycling and the availability of secondary lithium under different climate pathways?

## How to reproduce

```
python3 lithium_model.py     # prints every number in the paper (no packages needed)
python3 make_figures.py      # regenerates figures and tables in outputs/ (needs matplotlib)
```

`lithium_model.py` uses only the Python standard library, so it also runs in online compilers such as Programiz. Results are deterministic, with no random numbers.

## Files

| File | What it is |
|---|---|
| `lithium_model.py` | The model: inputs with sources, functions, checks, results 1-6, sensitivity |
| `make_figures.py` | Builds Figures 1-5 and Tables 1-5 from the model |
| `outputs/fig1_key_figure.png` | Key figure: recycled share 2025-2050, low vs high LFP (Stated Policies, $15/kg) |
| `outputs/fig2_profit_vs_price.png` | Output 1: recycling profit vs lithium price, NMC/LFP, US/China costs |
| `outputs/fig3_lfp_effect_by_pathway.png` | Output 2: LFP effect vs price for three pathways |
| `outputs/fig4_2050_volumes_gap.png` | Output 3: 2050 demand, recycled lithium and unprofitable gap |
| `outputs/fig5_sensitivity.png` | Output 4: one-at-a-time sensitivity |
| `outputs/table*.csv`, `outputs/fig*.csv` | The numbers behind every table and figure |

## Model in brief

1. New EV battery deployment (GWh/yr) per climate pathway, interpolated linearly between anchor years (IEA).
2. Split into LFP and NMC (low-LFP path: plateau at 50%; high-LFP path: 70% by 2035, 80% by 2050).
3. Retirements via a normal lifetime distribution (mean 12 yr, SD 2.5, ages 4-26).
4. Recycling profit per kWh = keep share x (lithium value + other metal value) - processing cost, calibrated to IEA (2024) *Recycling of Critical Minerals*, Figs. 3.2-3.3.
5. Share of plants profitable = normal CDF(profit / sigma), with sigma = $2/kWh.
6. Recycled lithium = retirements x Li content x collection (70%) x recovery (90%) x viable share. Headline metric: recycled lithium as a share of EV lithium demand; "LFP effect" = high-LFP minus low-LFP share (percentage points).

## Checks built into the output

- Check 1: the profit function vs the six IEA US data points and the two China points.
- Check 2: modelled 2050 retirements vs IEA end-of-life feedstock estimates (5.5 TWh STEPS, >9 TWh NZE).

## Inputs and their status

Every input is documented in section 1 of `lithium_model.py` with its source, or labelled `ASSUMPTION`. These are assumptions:
- 2050 deployment for Current Policies (6,000 GWh) and Stated Policies (8,000 GWh)
- the low-LFP path
- collection rate (70%)
- share of recycling at China-level cost (50%)
- sigma
- lifetime spread
- the 2014-2019 history (deployment ramp and LFP share)

Their influence is tested in Result 5 (sensitivity).

## Main sources

Every input with its value, source link and status is in `SOURCES.md`. Key sources:

- IEA (2026) Global EV Outlook 2026: https://www.iea.org/reports/global-ev-outlook-2026
- IEA (2024) Recycling of Critical Minerals: https://www.iea.org/reports/recycling-of-critical-minerals
- IEA (2024) Batteries and Secure Energy Transitions: https://www.iea.org/reports/batteries-and-secure-energy-transitions
- Lombardo & Dhir (2024) EV Battery Supply Chain Sustainability, IEA: https://www.iea.org/reports/ev-battery-supply-chain-sustainability
- Li, Bieker & Sen (2024) Electrifying road transport with less mining, ICCT: https://theicct.org/publication/ev-battery-materials-demand-supply-dec24
- Kresse et al. (2025) Global supply of secondary lithium from lithium-ion battery recycling, *Recycling* 10(4) 122: https://www.mdpi.com/2313-4321/10/4/122
- Lander et al. (2021) Financial viability of EV lithium-ion battery recycling, *iScience* 24 102787: https://doi.org/10.1016/j.isci.2021.102787
- Xu et al. (2020) Future material demand for automotive lithium-based batteries, *Communications Materials* 1 99: https://doi.org/10.1038/s43246-020-00095-x
- CRU (2025) How can LFP recycling be profitable?: https://www.crugroup.com/en/communities/thought-leadership/2025/how-can-LFP-recycling-be-profitable/
- BMI/Fitch lithium price forecast, via Northern Miner (2026): https://www.northernminer.com/?p=1003894418
- Shanghai Metals Market, lithium carbonate prices, Aug 2024: https://news.metal.com/newscontent/102932169
- EU Regulation 2023/1542 on batteries: https://eur-lex.europa.eu/eli/reg/2023/1542/oj

All sources accessed 21-24 December 2026.
