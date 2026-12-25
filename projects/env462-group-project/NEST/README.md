# NEST Pakistan: Solar Tubewell Irrigation and Water-Energy Analysis

## ENV 462 Course Project

This folder contains the NEST modelling and analysis contribution to the ENV 462 course project.

The project investigates how off-grid solar-powered tubewell adoption may affect irrigation electricity demand, groundwater extraction, and the relationship between canal and tubewell irrigation in Punjab, Pakistan.

The analysis uses the existing NEST Pakistan model, built on the MESSAGEix modelling framework. It starts from solved baseline model outputs, modifies electricity input coefficients for selected irrigation technologies, re-solves intervention scenarios, and compares the resulting outcomes against the baseline.

This repository contribution includes the supporting input data, scenario outputs, Python scripts, processed results, figures, execution logs, and available model reports.

---

## 1. Research Questions

The NEST analysis addresses the following questions:

1. How does off-grid solar adoption change the modelled electricity requirements of groundwater extraction and water diversion?
2. How do different levels of off-grid solar adoption affect irrigation water sources in Punjab?
3. How do changes in electricity requirements interact with groundwater extraction and irrigation water allocation?
4. How do alternative groundwater intervention assumptions affect the outcomes of solar adoption scenarios?
5. How do selected intervention outcomes compare under the RCP 2.6 and RCP 7.0 model configurations?
6. How do modelled electricity savings compare with savings estimated through a separate pumping-energy accounting calculation?

The analysis examines modelled scenario outcomes. These should not be interpreted as direct predictions of actual future solar adoption or groundwater use.

---

## 2. Modelling Framework

The analysis uses the existing NEST Pakistan model, which is based on MESSAGEix.

MESSAGEix is an energy-system modelling framework used to represent technologies, resources, demands, and system constraints through mathematical optimisation.

The project does not construct a new model from scratch. Instead, it uses the existing solved NEST Pakistan baseline and modifies selected technology input coefficients to represent alternative off-grid solar adoption assumptions.

The main analysis focuses on four Punjab model nodes:

- Node 12
- Node 14
- Node 15
- Node 16

These nodes are used to extract and aggregate the relevant model outputs for the Punjab analysis.

### Baseline

The principal starting point is the solved `LTS_nexus_v2` baseline, corresponding to RCP 2.6.

A copy of the solved baseline was used as the starting point for each intervention scenario. This allowed scenario modifications to be applied relative to a common baseline.

The project also includes selected RCP 7.0 scenario repeats for comparison.

---

## 3. Scenario Design

The scenario analysis examines different assumptions about off-grid solar adoption and groundwater-related interventions.

### 3.1 Off-grid solar adoption

The principal off-grid adoption shares are:

| Scenario | Assumed off-grid share |
|---|---:|
| `OFF_25` | 25% |
| `OFF_50` | 50% |
| `OFF_90` | 90% |
| `OFF_CENSUS` | Census-informed shares |

The census-informed scenario uses estimated tubewell-category shares derived from the agricultural census processing workflow.

### 3.2 Additional interventions

The scenario workflow also includes:

| Scenario | Description |
|---|---|
| `CAP_F0` | Capacity-related intervention |
| `OFF_90_CAP_F0` | 90% off-grid intervention combined with the capacity-related intervention |
| `DEEP_10` | Deep groundwater intervention scenario |
| `DEEP_25` | Alternative deep groundwater intervention scenario |
| `OFF_90_DEEP_25` | 90% off-grid intervention combined with the deep groundwater intervention |
| `OFF_90_FREEZE` | Attempted total-extraction freeze scenario |

The exact parameter settings are defined in the scenario-generation workflow and should be interpreted using the corresponding model configuration.

### 3.3 RCP 7.0 repeats

Selected scenarios were also run under the RCP 7.0 configuration:

- `OFF_90_R70`
- `OFF_90_CAP_F0_R70`

The available archived baseline report for this configuration is `LTS_nexus_v2_rcp70`.

### 3.4 Scenario runs and availability

The wider workflow re-solved 13 scenarios, including selected RCP 7.0 repeats.

The archived reports in this folder represent the available baseline and intervention outputs selected for analysis.

The `OFF_90_FREEZE` scenario did not solve to optimality. It is therefore not treated as a successful scenario result.

---

## 4. Methodology

### 4.1 Electricity coefficient adjustment

For each scenario, the solved baseline was cloned and the electricity input coefficients of the groundwater extraction and diversion technologies were modified directly.

The adjustment was based on the off-grid adoption share and the Punjab area share assigned to each model node.

The adjusted coefficient is:

\[
C_{\text{adjusted}}=C_{\text{original}}\times(1-ws)
\]

where:

- \(C_{\text{original}}\) is the original electricity input coefficient.
- \(C_{\text{adjusted}}\) is the modified electricity input coefficient.
- \(w\) is the node's Punjab area share.
- \(s\) is the assumed off-grid adoption share.

The node's Punjab area share was estimated by overlaying district boundaries with model nodes.

The principal off-grid shares used were 0.25, 0.50, and 0.90.

This adjustment represents the assumed reduction in grid electricity input associated with off-grid solar adoption.

The model's irrigation electricity-fraction file was not read by the model build process. Therefore, the electricity input coefficients were edited directly rather than relying on that file.

### 4.2 Groundwater pumping energy and depth scenarios

The depth scenarios additionally account for the energy required to lift groundwater.

The additional pumping-energy requirement is calculated using:

\[
0.0091\ \text{kWh per m}^3\text{ per metre of lift}
\]

This value is based on an assumed pumping efficiency of 30%.

The additional energy requirement is used to represent the effect of groundwater pumping depth in the relevant scenarios.

### 4.3 Scenario re-solving and comparison

After the coefficient modifications, the model was re-solved for the selected scenarios.

The resulting scenario outputs were compared with the corresponding baseline outputs.

The analysis examines differences in relevant model variables, including irrigation water sources, groundwater use, and electricity-related outcomes.

### 4.4 Rebound ratio

The rebound ratio compares the electricity saving produced by the model with the saving expected from the separate accounting calculation.

It is calculated as:

\[
R=1-\frac{\text{Modelled saving}}{\text{Accounting saving}}
\]

where:

- Modelled saving is the electricity saving observed in the NEST scenario relative to its baseline.
- Accounting saving is the expected saving calculated from the assumed off-grid share and pumping-energy accounting.

A rebound ratio of zero indicates that the modelled saving equals the accounting saving.

A positive rebound ratio indicates that the modelled saving is smaller than the accounting estimate.

A negative rebound ratio indicates that the modelled saving exceeds the accounting estimate.

The ratio should be interpreted in the context of the scenario and the electricity-saving definition used in the calculations.

### 4.5 Interaction test

The interaction test examines whether the effect of solar adoption changes when solar is combined with another intervention, B.

It is calculated as:

\[
I=(X_{\text{solar}+B}-X_B)-(X_{\text{solar}}-X_{\text{baseline}})
\]

where:

- \(X_{\text{solar}+B}\) is the outcome under the combined solar and B scenario.
- \(X_B\) is the outcome under intervention B alone.
- \(X_{\text{solar}}\) is the outcome under the solar-only scenario.
- \(X_{\text{baseline}}\) is the baseline outcome.

The first difference measures the effect of adding solar when intervention B is already present.

The second difference measures the effect of adding solar relative to the baseline.

The interaction therefore measures how the effect of solar changes when intervention B is present. It is not simply a comparison of two individual scenario runs.

A value of zero indicates that the effect of solar is unchanged by B. Positive or negative values indicate the direction of the change, interpreted in relation to the outcome variable.

Further scenario definitions and interaction calculations are documented in the supplementary materials, S1-S3.

### 4.6 Census-informed node shares

The census-processing workflow uses Punjab agricultural census information to estimate tubewell-category shares for the model nodes.

The `node_census_shares.py` script processes district-level information and maps it to model nodes using a district-to-node crosswalk and polygon area weighting.

The resulting estimates are used to support the census-informed scenario analysis.

These node-level shares are spatially allocated estimates rather than direct measurements of tubewell adoption in individual model nodes.

### 4.7 Post-processing and visualisation

The Python analysis scripts process model outputs, extract the selected Punjab nodes, prepare scenario comparisons, and generate summary tables and figures.

The analysis includes:

- Punjab-level summaries and time series.
- Comparisons of irrigation water sources across scenarios.
- Electricity supply and irrigation-related electricity outcomes.
- Groundwater pumping-energy accounting checks.
- Census-informed node shares and validation tables.

---

## 5. Data Sources and Inputs

### 5.1 Agricultural census data

`data/ag_census_2024_table_8_11_punjab.csv`

This file contains the Punjab agricultural census table used to examine tubewell categories and their energy sources.

The processing workflow considers categories including electric, solar, diesel, petrol, and other tubewells.

The census information is used to estimate node-level shares for the census-informed scenario analysis.

**Data limitation:** The census column order was not independently verified against the printed table header. This should be considered when interpreting the census-derived shares. Further details are documented in Supplement S4.

### 5.2 Supporting report

`data/IAC-Punjab-Report-25-05-2026-1-1-pages.pdf`

This report is included as supporting project material.

Its original issuing organisation, publication details, and relevant page references should be used when preparing the final academic bibliography.

### 5.3 Model data and outputs

The NEST model inputs, baseline configuration, and underlying MESSAGEix workspace are part of the wider project environment.

The scenario reports and CSV outputs included in this folder are derived from the available NEST model runs.

The original model workspace is not duplicated in full here.

---

## 6. Validation and Consistency Checks

The following checks were performed during the modelling and analysis workflow:

1. **Coefficient inspection:** Electricity input coefficients were printed and inspected before and after each scenario modification.

2. **Solver optimality:** Solver results were checked to confirm whether scenarios solved to optimality.

3. **Baseline consistency:** Punjab and Pakistan baseline totals were compared against the corresponding repository baseline outputs.

4. **Irrigation water consistency:** Total irrigation water was checked across scenarios and remained close to 95 km³ per year.

5. **Economic accounting:** The separate pumping-energy and economic break-even calculations were recomputed analytically where applicable to the project analysis.

6. **Output reconstruction:** Processed scenario and comparison percentages were checked against the underlying output tables.

These checks support the consistency of the analysis but do not eliminate the limitations of the underlying model, input data, or assumptions.

Execution logs are included in the `logs/` directory for inspection.

---

## 7. Code and Analysis Scripts

The `scripts/` directory contains the Python and shell scripts used in the project.

| Script | Purpose |
|---|---|
| `node_census_shares.py` | Processes agricultural census information and estimates tubewell-category shares for Punjab model nodes. |
| `run_scenarios.py` | Runs the selected scenario workflow in the wider NEST/MESSAGEix environment. |
| `analysis.py` | Processes model outputs for the selected Punjab nodes and generates summary tables and figures. |
| `compare.py` | Compares selected scenario outputs and generates comparison tables and figures. |
| `run_all.sh` | Shell script used to coordinate the project workflow. |

### Execution environment

The scripts rely on the wider NEST/MESSAGEix workspace, including model files, scenario configurations, and other project directories.

They are not designed to run independently from this folder without the wider workspace and its configured environment.

The workflow assumes that the project is located within the wider `nest-clones` workspace and that the required Python environment and model dependencies are available.

In particular, the scripts refer to paths outside this folder for scenario inputs, model outputs, and intermediate files. Users should inspect the paths in each script before attempting to reproduce the workflow in a different directory structure.

---

## 8. Results and Project Outputs

### 8.1 Processed results

The `results/` directory contains the processed tables used in the analysis.

| File | Contents |
|---|---|
| `comparison_all.csv` | Consolidated scenario comparison results. |
| `gw_pumping_energy_check.csv` | Groundwater pumping and energy-accounting checks. |
| `historical_canal_vs_tubewell.csv` | Historical comparison of canal and tubewell irrigation information. |
| `node_census_shares.csv` | Estimated tubewell-category shares for the Punjab model nodes. |
| `punjab_summary.csv` | Summary results for the selected Punjab analysis. |
| `punjab_timeseries.csv` | Time-series results for the selected Punjab analysis. |
| `solar_accounting_scenarios.csv` | Scenario-level solar accounting results. |
| `validation_fraction_vs_census.csv` | Comparison of model-related fractions with census-informed shares. |

### 8.2 Figures

The `figures/` directory contains project visualisations, including:

- `Electricity_for_Irrigation_supply.png`
- `Groundwater_share_of_irrigation_.png`
- `Withdrawal_Fossil_groundwater.png`
- `baseline_sources.png`
- `fig_electricity.png`
- `fig_sources_2070.png`

These figures examine electricity supply for irrigation, groundwater shares, fossil groundwater withdrawals, baseline irrigation sources, and scenario comparisons.

### 8.3 Scenario reports

The `reports/` directory contains archived outputs for all 13 populated scenario and baseline folders included in this submission.

The archived folders are:

- `LTS_nexus_v2` (RCP 2.6 baseline)
- `LTS_nexus_v2_rcp70` (RCP 7.0 scenario run)
- `CAP_F0`
- `DEEP_10`
- `DEEP_25`
- `OFF_25`
- `OFF_50`
- `OFF_90`
- `OFF_90_CAP_F0`
- `OFF_90_CAP_F0_R70`
- `OFF_90_DEEP_25`
- `OFF_90_R70`
- `OFF_CENSUS`

The archived folders contain their available PDF reports and node-level, regional, and river-balance CSV outputs. The RCP 2.6 baseline includes a calibration log. The RCP 7.0 scenario run also includes a calibration log and two PDF reports.

The original workspace also contains empty `OFF_90_FREEZE` and `energy_relaxed` directories. These have no archived report files and are therefore not included in this submission.

The `OFF_90_FREEZE` scenario was attempted but did not solve to optimality, so it is not treated as a successful model result.

### 8.4 Execution logs

The `logs/` directory contains execution logs from the scenario and analysis workflows.

These logs provide a record of the runs and can be used to inspect warnings, errors, and incomplete outputs.

A completed execution log should not, by itself, be treated as proof that every report-generation or post-processing step succeeded. The corresponding report files and CSV outputs should also be checked.

---

## 9. Repository Structure

```text
course_project_nest/
│
├── README.md
│
├── data/
│   ├── IAC-Punjab-Report-25-05-2026-1-1-pages.pdf
│   └── ag_census_2024_table_8_11_punjab.csv
│
├── scripts/
│   ├── analysis.py
│   ├── compare.py
│   ├── node_census_shares.py
│   ├── run_all.sh
│   └── run_scenarios.py
│
├── results/
│   ├── comparison_all.csv
│   ├── gw_pumping_energy_check.csv
│   ├── historical_canal_vs_tubewell.csv
│   ├── node_census_shares.csv
│   ├── punjab_summary.csv
│   ├── punjab_timeseries.csv
│   ├── solar_accounting_scenarios.csv
│   └── validation_fraction_vs_census.csv
│
├── figures/
│   ├── Electricity_for_Irrigation_supply.png
│   ├── Groundwater_share_of_irrigation_.png
│   ├── Withdrawal_Fossil_groundwater.png
│   ├── baseline_sources.png
│   ├── fig_electricity.png
│   └── fig_sources_2070.png
│
├── logs/
│   ├── run_all_log.txt
│   └── run_log.txt
│
└── reports/
    ├── CAP_F0/
    ├── DEEP_10/
    ├── DEEP_25/
    ├── LTS_nexus_v2_rcp70/
    ├── OFF_25/
    ├── OFF_50/
    ├── OFF_90/
    ├── OFF_90_CAP_F0/
    ├── OFF_90_CAP_F0_R70/
    ├── OFF_90_DEEP_25/
    ├── OFF_90_R70/
    └── OFF_CENSUS/
```

---

## 10. Assumptions and Limitations

### 10.1 Solar electricity treatment

Solar electricity is treated as free, with zero marginal operating cost in the NEST scenario analysis.

Consequently, the modelled effects should be interpreted as upper-bound estimates of the potential impacts of off-grid solar adoption, rather than complete estimates of real-world costs and benefits.

### 10.2 Direct coefficient modification

The model's irrigation electricity-fraction file is not read by the model build process.

Therefore, the electricity input coefficients of the groundwater extraction and diversion technologies were edited directly for the scenario runs.

### 10.3 Fossil-groundwater cap

The fossil-groundwater cap constrained a technology that the model did not use in the relevant runs.

As a result, the capped scenarios produced the same outcomes as their corresponding uncapped scenarios.

These runs are not interpreted as evidence of an effective groundwater governance intervention.

### 10.4 Total-extraction freeze

The attempted total-extraction freeze scenario was infeasible and did not solve to optimality. It is not treated as a successful scenario result.

### 10.5 Canal and tubewell cost indifference

The model is nearly cost-indifferent between canal water and tubewell water.

Consequently, relatively small changes in model assumptions can produce tipping-point-like shifts between water sources.

The resulting magnitudes should be interpreted cautiously and are best understood as upper-bound model responses under the specified assumptions.

### 10.6 Census data interpretation

The census-derived node shares depend on the spatial allocation procedure and the interpretation of the original census table.

The census column order was not independently verified against the printed header. This introduces a data interpretation limitation. Further details are documented in Supplement S4.

### 10.7 Model scope

The results depend on the structure, assumptions, constraints, and data of the existing NEST Pakistan/MESSAGEix model.

The analysis is scenario-based. It does not establish that the modelled outcomes will occur in practice.

---

## 11. Supplementary Documentation

Additional methodological details and supporting calculations are documented in the supplementary materials accompanying the wider study:

- **Supplements S1-S3:** Scenario definitions, interaction tests, and supporting modelling calculations.
- **Supplement S4:** Additional details concerning the census data and its interpretation.

These supplementary materials should be consulted alongside this README when reviewing the full methodology.

---

## 12. References and Source Documentation

The project uses the existing NEST Pakistan/MESSAGEix modelling framework and the agricultural census and supporting report files included in `data/`.

The final academic report should provide complete references for:

- The original NEST Pakistan model and its documentation.
- The MESSAGEix modelling framework.
- The Punjab agricultural census table.
- The supporting report included in `data/`.
- Any additional datasets, model configurations, or publications used in the analysis.

Bibliographic details should be verified against the original publications and source documents before submission. File names alone are not sufficient bibliographic references.

---

## 13. Contribution Scope

This folder documents the NEST/MESSAGEix modelling and analysis contribution to the ENV 462 course project.

It contains the supporting input data, scenario outputs, processing scripts, processed results, figures, execution logs, and available model reports associated with this contribution.

The documentation focuses on the NEST water-energy scenario analysis and its implications for irrigation electricity demand and groundwater use in Punjab.
