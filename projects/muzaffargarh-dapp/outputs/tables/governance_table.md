# Signposts, triggers and responsibilities — greater Muzaffargarh

Trigger values come from `scripts/make_signposts.py` (current policy, population medium; SSP2-4.5 / SSP5-8.5).
A trigger is what the signpost reads in the year a measure must be **decided** (tipping year − lead time)
for it to be in force before the objective fails. Institutions and gaps: see `data/raw/SOURCES.md`.

| Objective (config/objectives.yaml) | Signpost: what to monitor | Today (2023) | Trigger: decide when signpost reaches | Responding measure (lead time) | Monitors | Decides / implements | Governance gap |
|---|---|---|---|---|---|---|---|
| Water table falls ≤ 0.25 m/yr | Post-monsoon depth to water table, 3-yr trend; number of solar tubewells | ~0.37 m/yr (model, after solar boom) | **Already passed**: should have been decided by 2013-18 | M3 Solar pump safeguards (5 yr); M5 Groundwater regulation (10 yr) | Directorate of Land Reclamation, Punjab Irrigation Dept | Punjab Energy Dept + Agriculture Dept (solar subsidies); Punjab Water Resources Commission/Authority (Punjab Water Act 2019) | Solar went from rare to **75% of tubewells** (Ag. Census 2024) with no water condition on subsidies; solar promoted without safeguards in NWP 2018, PCCP 2017, PAP 2018 and the 2024-25 scheme, while NAP/NWP/PWP/PWA commit to restricting pumping (`policy_alignment.md`); no evidence that Water Act licensing had started by April 2025; DLR network had **1,284 working of 3,319** observation wells in Punjab; **116 working vs 130 dead** in the Thal Doab, which includes Muzaffargarh (ADB TA 49048 vol. 2, Table 7-3; *corrected 23 Dec 2026*: the earlier 185 vs 420 is the DG Khan row) and reports only every 3 years, not online |
| Water table ≤ 10 m deep (beyond this centrifugal pumps fail and farmers must switch to costly submersible pumps) | Same depth series | 3.5 m (est.) | **~5.5-5.8 m**, by 2028 (SSP2-4.5) / 2029 (SSP5-8.5); current policy passes 10 m in ~2038-39 | M5 Regulation (10 yr); M1 Lining (10 yr) | DLR / Irrigation Dept | Irrigation Dept; Water Resources Authority | No district series after ~2010 is public; signpost cannot be tracked today |
| Local food energy ≥ 80% of basic need | Local food-energy production per person (wheat, rice, sugar, maize; kcal/person/day); days > 40 °C | ~2,200 kcal/person/day | **~1,800 kcal/person/day**, by 2029-31 | M7 Close wheat yield gap (5 yr); M8 Heat-tolerant wheat (6 yr); M9 Storage losses (7 yr) | Crop Reporting Service Punjab; PBS (census); PMD (heat) | Agriculture Dept (Extension), Ayub Agricultural Research Institute; Punjab Food Dept, PASSCO | 2022 district split broke crop series (Muzaffargarh / Kot Addu reported separately, census on old boundary); CRS and Agricultural Census 2024 disagree on wheat area (253k vs 443k ha); certified seed covers only ~26-30% |
| Renewable water ≥ 90% of need | Canal deliveries at head and tail (10-daily); irrigation demand | 0.99 | ~0.91, by 2060 | M1 Lining (10 yr); M5 Regulation (10 yr) | Punjab Irrigation Dept (canal circles); IRSA | Irrigation Dept | Canal-wise withdrawals after 1999 not public; Muzaffargarh Canal lining/drainage (WAPDA, 2013→due 2023) still incomplete in 2024 |
| Household energy: every household meets Tier-3 need (district ratio ≥ 1.0 is met, ~4) | Share of households with grid or solar electricity (Census Table 22; MEPCO connections) | 93.2% (91.1% grid + 2.1% solar); **~55,000 households (~343,000 people) with neither** | Not a tipping point: an access gap now | Not in the measure set (rural electrification, solar home systems) | PBS (census); MEPCO | Punjab Energy Dept; MEPCO | District-level energy sufficiency hides household-level exclusion |
| Household drinking water is safe (WHO 50 L/p/d quantity is met; quality is the risk) | Arsenic and TDS in drinking-water sources; households using treated water (Census Table 23) | 99% "improved" source, but 97% untreated tap/pumped groundwater; 1.5% treated; arsenic > WHO in 13% of sources nationally, all sampled deep wells in Muzaffargarh > 50 µg/L; 35% of school hand pumps over TDS limit | Not a tipping point: a quality gap now, likely to grow as pumps go deeper | Not in the measure set (testing, filtration plants, safe-aquifer mapping) | PCRWR; Punjab Public Health Engineering Dept | Punjab PHED; district administrations | No routine published district water-quality monitoring; "improved source" in statistics hides unsafe water |
| (Context) Flood and waterlogging exposure | Riverine-belt land change (AlphaEarth zone 4, ~20% of district); share of wells ≤ 1.5 m | 9-25% of wells waterlogged (2006-09) | Not modelled | Flood-plain zoning, drainage (not in model) | PDMA Punjab; Irrigation Dept | District administrations (Muzaffargarh, Kot Addu) | Two new districts share one aquifer and one canal system but no joint monitoring body |

## Triggers for each pathway

From `scripts/make_signposts.py` → `outputs/tables/pathway_triggers.csv`: for every switch in a pathway, the objective the
current combination fails, when, and what the signpost reads in the year the next measure must be decided.

| Pathway (SSP5-8.5) | Step | Next measure | Because this fails | In | Decide by | Signpost reading then |
|---|---|---|---|---|---|---|
| M5 → M7 | 1 | M7 yield gap | food ratio < 0.8 | 2034 | **2029** | ~1,880 kcal/person/day |
| M5 → M7 | 2 | (new measure needed) | food ratio | 2043 | — | — |
| M3 → M7 | 1 | M7 yield gap | food ratio | 2036 | **2031** | ~1,790 kcal/person/day |
| M3 → M7 | 2 | (new measure needed) | water table decline > 0.25 m/yr | 2042 | — | — |
| M1 → M3 → M7 | 1 | M3 solar safeguards | water table decline | 2033 | **2028** | ~0.39 m/yr |
| M1 → M3 → M7 | 2 | M7 yield gap | food ratio | 2034 | **2029** | ~1,880 kcal/person/day |
| M8 → M5 → M7 | 1 | M5 regulation | water table decline | 2029 | **now (2023)** | 0.37 m/yr |
| M8 → M5 → M7 | 2 | M7 yield gap | food ratio | 2035 | **2030** | ~1,850 kcal/person/day |

Under SSP2-4.5, M3 → M7 stalls: M3 fails on groundwater decline in 2035 and the next measure (M7) does not address
groundwater, so the pathway ends — the sequence matters, not just the set of measures.

**Reading the table for the presentation**
1. The groundwater signpost has already passed its trigger: the decision window closed before solar spread, so the district is in an *adaptation gap* until ~2028 at the earliest.
2. The food trigger (~1,800 kcal/person/day, around 2030) is still ahead: there is time to decide, if the signpost is monitored.
3. Every trigger depends on data that is either not public (water table, canal flows) or broken by the district split (crops): **monitoring is the first governance gap to close.**
4. Scenario discovery (`scripts/scenario_discovery.py`) shows each failure has a different driver, owned at a
   different level: food → population growth (provincial population/welfare policy); water table → solar pumping
   rebound (provincial energy and agriculture subsidies); how long the best pathway lasts → upstream Indus canal
   supply (IRSA / inter-provincial allocation). **The district cannot secure its own pathway alone: multilevel governance.**
