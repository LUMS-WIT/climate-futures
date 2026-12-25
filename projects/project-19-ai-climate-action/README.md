# How Is AI Being Used for Climate Action? A rapid scoping review with an assessment for Pakistan

Project 19, ENGG562/ENV462, Fall 2026. Mohammad Ibrahim (27100085), Talha Hassan Ul Haq (27100306), Syed Ibrahim Bin Hassan (27100201) and Karar Haider (27100468).

This folder holds the code and data behind our term paper. The review coded 2,390 AI systems from 2,388 papers on three dimensions of maturity (deployment, validation and performance against a non-AI method), grouped them into 40 uses across 21 climate tasks, and assessed each use for Pakistan's policy fit (NDC 3.0 and the National Adaptation Plan), data readiness and risks.

## Contents

| Path | What it is |
| --- | --- |
| `work/scripts/` | `build_records.py` builds the system records, grid cells and uses; `fill_use_assessments.py` adds the policy, data and risk codes; `report_figures.py` draws the figures and prints the maturity counts; `quality_flags.py` produced the quality flags of Table 2 |
| `work/fulltext/fulltext_list.csv` | Inputs: full-text decisions and extraction fields for the 2,437 papers included at screening |
| `archive/records_before_fulltext/system_records.csv` | Inputs: the 39 systems coded by hand before screening |
| `work/records/` | Inputs: policy alignment, task corrections, quality flags, verification-pass corrections and the data inventory. Results: `system_records.csv`, `cell_members.csv`, `candidate_register.csv`, `use_records.csv` and `data_readiness_by_task.csv` |
| `work/member_checks/` | The members' checks of 7 December 2026 (397 items), read by `build_records.py` |
| `work/feedback/` | Post-presentation checks: open station counts for Pakistan, India and Germany (`station_counts.py` and its output) and the update check of new AI weather models |
| `figures/` | The five figures of the report |

## Reproducing the results

Run from this folder with Python 3 and matplotlib (`pip install -r requirements.txt`):

```sh
python3 work/scripts/build_records.py
python3 work/scripts/fill_use_assessments.py
python3 work/scripts/report_figures.py
python3 work/feedback/station_counts.py   # downloads NOAA GHCN-Daily, ISD and World Bank data
```

The first three commands rebuild the result files in `work/records/` exactly and redraw the figures. `quality_flags.py` needs the downloaded full texts, which are not included because of their licences, so its output `work/records/quality_flags.csv` is provided as an input.

## AI use

Claude (Anthropic) was used as a supporting tool during the research and writing process. The authors remained responsible for the research decisions, analysis, interpretation, and final report. Any output generated with Claude's assistance was reviewed by the authors against the relevant sources before being retained.
