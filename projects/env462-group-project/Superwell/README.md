# Superwell groundwater analysis

## Contents
- `Superwell_analysis.ipynb`: cleaned, ordered secondary analysis of published model outputs.
- `requirements.txt`: Python packages.
- `processed/`: created on execution; contains the derived CSVs and figure used by this notebook.

## Data source and setup

The original Superwell global scenario CSVs are external inputs and are **not included in this package**.

Dataset download: https://data.msdlive.org/records/e3nha-pgm22

The notebook expects these exact filenames:

- `superwell_py_deep_all_0.3PD_0.05DL.csv`
- `superwell_py_deep_all_0.3PD_0.25DL.csv`
- `superwell_py_deep_all_0.3PD_0.4DL.csv`
- `superwell_py_deep_all_0.6PD_0.05DL.csv`
- `superwell_py_deep_all_0.6PD_0.25DL.csv`
- `superwell_py_deep_all_0.6PD_0.4DL.csv`

Check that the downloaded files match these names. If the dataset version uses different filenames or headers, the notebook's input mapping may need to be updated. The original CSVs are required to reproduce the analysis.

Model source code: https://github.com/JGCRI/superwell

## Run
1. Install Python 3.12 and Jupyter Notebook (e.g. through Anaconda).
2. Open Terminal and change into this `Superwell` folder (`cd` into the folder containing this README). Install dependencies with `python -m pip install -r requirements.txt`.
3. Launch Jupyter with `jupyter notebook`, open `Superwell_analysis.ipynb` and select the Python 3 kernel.
4. Run all cells from top to bottom. The notebook reads CSVs in chunks and may take several minutes. It writes outputs to `processed/` relative to the notebook.
5. Check the output tables and figure, then save the executed notebook and include the generated `processed/` files in the PR.

## Method
The notebook selects Pakistan records, counts distinct model grid cells by basin and focuses on the Pakistan portion of the Indus Basin. It compares six combinations of ponded depth (0.3 or 0.6 m) and depletion limit (5%, 25% or 40%). Selected simulation years are 1, 5, 10, 15 and 19. Costs are weighted by modelled volume; mean depletion is an unweighted mean across records. Cost curves sort cells by unit cost and accumulate their modelled volumes. Threshold tables sum volume in cells with cost at or below the threshold.

These are published model outputs, not observations or a simulation of solar adoption. Simulation years are not calendar years; the model's volume time convention has not been independently verified. Indus Basin is not Punjab province. Changes in which cells have records can affect comparisons. Missing scenario-years are not zero groundwater. Cost components are reported separately as provided; do not add installation and annual capital costs without checking model accounting.
