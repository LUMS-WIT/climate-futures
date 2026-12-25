# Groundwater, Irrigation, and the Water-Energy Nexus in Pakistan
## ENV 462 Group Project

## 1. Project Overview

This project examines the relationship between groundwater use, agricultural irrigation, energy consumption, and the economic costs of groundwater extraction in Pakistan.

Groundwater plays an important role in sustaining agricultural production, particularly in areas where surface water supplies are insufficient or unreliable. However, groundwater extraction requires energy, and the choice of energy source has implications for agricultural costs, energy demand, and the sustainability of groundwater resources.

The project approaches this issue through three complementary analytical contributions:

1. **NEST:** Scenario modelling of irrigation and water-energy systems, with a focus on Punjab.
2. **Economics:** An assessment of groundwater pumping costs under diesel, grid electricity, and solar energy options.
3. **Superwell:** A secondary analysis of published groundwater depletion and cost scenarios, focusing on Pakistan and the Indus Basin.

Together, these contributions provide different perspectives on the water-energy-agriculture nexus. They use separate models, datasets, and analytical methods and should not be interpreted as one integrated modelling framework.

## 2. Research Focus

The project investigates several interconnected questions:

- How do irrigation technologies and energy-related interventions affect water and energy outcomes in the NEST modelling scenarios?
- How do groundwater pumping costs differ across diesel, grid electricity, and solar energy options?
- What do published groundwater depletion and cost scenarios indicate about the spatial distribution and potential costs of groundwater extraction in the Indus Basin?
- What are the limitations of using modelled scenarios and economic assumptions to inform groundwater policy?

The three analyses address these questions from modelling, economic, and secondary-data perspectives.

## 3. Repository Structure

The project files are organised as follows:

    env462-group-project/
    |
    |-- README.md
    |
    |-- NEST/
    |   |-- README.md
    |   |-- data/
    |   |-- figures/
    |   |-- logs/
    |   |-- reports/
    |   |-- results/
    |   |-- scripts/
    |
    |-- economics/
    |   |-- README.md
    |   |-- ENV_462_Economics_side.xlsx
    |   |-- pumping_costs.py
    |   |-- requirements.txt
    |   |-- CSV outputs
    |   |-- PNG figures
    |
    |-- Superwell/
        |-- README.md
        |-- Superwell_analysis.ipynb
        |-- requirements.txt
        |-- processed/
        |-- global_superwell_outputs/ (external input data, not included)

## 4. NEST: Water-Energy System Modelling

### 4.1 Overview

The NEST contribution uses the existing NEST Pakistan model, built on the MESSAGEix modelling framework.

The analysis starts from available solved baseline model outputs, modifies electricity input coefficients for selected irrigation technologies, re-solves intervention scenarios, and compares the resulting outcomes against baseline results.

The analysis extracts and aggregates relevant model outputs for selected Punjab nodes.

### 4.2 Included Materials

The `NEST/` directory contains:

| Directory | Contents |
|---|---|
| `data/` | Agricultural census data and supporting reference material |
| `figures/` | Visualisations generated for the analysis |
| `logs/` | Execution logs |
| `reports/` | Archived scenario and baseline reports with supporting CSV outputs |
| `results/` | Processed tables and scenario comparisons |
| `scripts/` | Python and shell scripts used in the analysis |

The reports directory contains 13 populated scenario and baseline folders, including available PDF reports, node-level outputs, regional outputs, river-balance checks, and calibration logs where available.

### 4.3 Reproducibility

The scripts are provided to document the analysis and its processing workflow.

They depend on the wider NEST/MESSAGEix workspace, configured model environment, and scenario inputs. They are not designed to run independently from the files in this folder alone.

Refer to `NEST/README.md` for the detailed methodology, scenario descriptions, data documentation, validation checks, scripts, and reproducibility limitations.

## 5. Economics: Groundwater Pumping Costs

### 5.1 Overview

The economics contribution examines the costs associated with groundwater pumping under alternative energy options.

The analysis considers diesel-powered, grid-connected, and solar-powered pumping. It evaluates how pumping costs vary under the assumptions and input parameters documented in the economics component.

### 5.2 Included Materials

The `economics/` directory contains:

| File or directory | Contents |
|---|---|
| `pumping_costs.py` | Main economic analysis script |
| `ENV_462_Economics_side.xlsx` | Supporting calculations and assumptions |
| `requirements.txt` | Python dependencies |
| CSV files | Cost estimates, sensitivity results, and comparisons |
| PNG files | Generated cost visualisations |
| `README.md` | Detailed methodology, assumptions, and source documentation |

### 5.3 Running the Analysis

Open Terminal and navigate to the economics directory:

    cd ~/projects/climate-futures/projects/env462-group-project/economics

Install the dependencies:

    python -m pip install -r requirements.txt

Run the analysis:

    python pumping_costs.py

Consult `economics/README.md` for the detailed input assumptions, source references, and output descriptions.

## 6. Superwell: Groundwater Depletion and Cost Scenarios

### 6.1 Overview

The Superwell contribution analyses published groundwater modelling outputs, with a focus on Pakistan and records associated with the Indus Basin.

The analysis examines six scenario combinations based on two ponded water depths and three groundwater depletion limits:

- Ponded water depths: 0.3 m and 0.6 m.
- Groundwater depletion limits: 5%, 25%, and 40%.

The notebook processes selected model records, compares groundwater costs and volumes, and produces summary tables, cost curves, and threshold analyses.

### 6.2 Included Materials

The `Superwell/` directory contains:

| File or directory | Contents |
|---|---|
| `Superwell_analysis.ipynb` | Main analysis notebook |
| `requirements.txt` | Python dependencies |
| `processed/` | Processed datasets, scenario summaries, and figures |
| `README.md` | Dataset documentation, methodology, assumptions, and instructions |

### 6.3 Data Availability

The original scenario CSV input files are not included in this submission because of their size.

- [MSD-LIVE Superwell dataset](https://data.msdlive.org/records/e3nha-pgm22)

The six required scenario files and their expected location are documented in `Superwell/README.md`.

- [Superwell model repository](https://github.com/JGCRI/superwell)

The processed outputs included in this submission were generated from the published model data used in the analysis. They should not be interpreted as a replacement for the original input files.

### 6.4 Running the Analysis

Navigate to the Superwell directory:

    cd ~/projects/climate-futures/projects/env462-group-project/Superwell

Install the dependencies:

    python -m pip install -r requirements.txt

Download and place the required scenario CSV files in the `global_superwell_outputs/` directory, following `Superwell/README.md`.

Launch Jupyter:

    jupyter notebook

Open `Superwell_analysis.ipynb` and execute the notebook cells in order.

The notebook writes processed outputs to the `processed/` directory.

## 7. Data Sources and Documentation

The project draws on several categories of information:

- Existing NEST Pakistan/MESSAGEix model outputs and scenario reports.
- Agricultural census data and supporting reference material used in the NEST analysis.
- Economic input assumptions, published references, and price information documented in the economics component.
- Published Superwell model outputs obtained through the MSD-LIVE dataset record.

Each component has its own README documenting its sources, inputs, assumptions, and limitations.

Users should consult those component-level documents before interpreting or attempting to reproduce the analyses.

## 8. Methodological Considerations and Limitations

The three contributions use different analytical frameworks. Their results are therefore complementary, rather than directly interchangeable.

Important considerations include:

1. **Modelled scenarios:** NEST and Superwell outputs represent model-based scenarios and should not automatically be treated as observed outcomes or predictions.
2. **Economic assumptions:** Pumping cost estimates depend on the energy prices, equipment costs, pumping parameters, and other assumptions documented in the economics analysis.
3. **External data requirements:** Some original model inputs are not redistributed in this repository and must be obtained separately.
4. **Reproducibility:** The NEST analysis requires a wider configured modelling environment, while the Superwell analysis requires the original published scenario input files.
5. **Geographical scope:** The NEST analysis focuses on selected Punjab nodes, whereas the Superwell contribution examines selected Pakistan and Indus Basin records. These geographical scopes should not be conflated.
6. **Interpretation:** Results should be interpreted within the assumptions, spatial coverage, and limitations of the individual analyses.

Further methodological details and validation information are provided in the individual component READMEs.

## 9. Project Outputs

The repository provides several types of research outputs:

- Scenario modelling reports and supporting CSV files.
- Processed economic cost estimates and sensitivity tables.
- Groundwater depletion and cost summaries.
- Figures and visualisations.
- Analysis scripts and a Jupyter notebook.
- Execution logs and component-level documentation.

These materials are organised within their respective directories to make the contributions and their supporting evidence easier to inspect.

## 10. Acknowledgements and References

The project builds on existing modelling frameworks, published datasets, and supporting research documented in the individual component READMEs.

Key external resources include:

NEST Pakistan: https://github.com/LUMS-WIT/NEST-Pakistan
Superwell model: https://github.com/JGCRI/superwell
MSD-LIVE dataset: https://data.msdlive.org/records/e3nha-pgm22

Additional references and data-source details are provided in the relevant component documentation.
