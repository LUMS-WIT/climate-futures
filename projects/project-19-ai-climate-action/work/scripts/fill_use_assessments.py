"""Fill the RQ2-RQ4 columns of work/records/use_records.csv and write the RQ3 data readiness table.

Run after build_records.py (which rewrites use_records.csv with these columns empty):
    python3 work/scripts/build_records.py && python3 work/scripts/fill_use_assessments.py

RQ3 (plan Section 8): for each task, the data roles it needs are scored on the seven criteria (0 not met, 1 partly,
2 met) for its weakest required role; readiness is Sufficient if all are 2, Insufficient if any is 0, Conditional
otherwise, and Unknown where the access to the key data could not be established.
RQ2 (plan Section 7.3): the combined conclusion follows from policy alignment and data readiness.
RQ4 (plan Section 9): C1-C7 are rated per use; C4 and C2 depend on the method class and on the most mature system.
All values are Claude's drafts from the records and sources named in the notes; they were re-checked in the verification pass of
6 December 2026 (work/records/README.md, Section 8).
"""
import csv, os

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/../.."
USE = f"{ROOT}/work/records/use_records.csv"
DR = f"{ROOT}/work/records/data_readiness_by_task.csv"
CRIT = ["coverage", "record_length", "resolution", "latency", "quality", "version_date", "licence"]

# task: (weakest required role, key datasets, scores for the seven criteria or None if access unknown, condition)
DATA = {
    "T01": ("independent validation", "ERA5 (open) and open AIFS forecasts for inference; PMD stations (paid, no sharing) for validation",
            [1, 2, 2, 2, 1, 1, 1], "Validation needs PMD station data, which are paid and cannot be shared; ERA5 is not independent (Gupta et al. 2025)."),
    "T02": ("independent validation", "ERA5 and open seasonal forecasts; PMD stations; NDMA DEW outlooks",
            [1, 1, 1, 2, 1, 1, 1], "Few seasons and events per station for skill estimates; PMD licence limits sharing."),
    "T03": ("adaptation", "CMIP6 (open, about 100 km) and ERA5",
            [2, 2, 1, 2, 1, 2, 2], "CMIP6 is coarse and many models struggle with Pakistan's extreme monsoon rainfall (Otto et al. 2023)."),
    "T04": ("adaptation", "5 km gridded temperature and precipitation 1981-2016 (access to check); PMD stations; CMIP6",
            [1, 1, 2, 2, 1, 1, 1], "High-resolution training targets end in 2016 and their access is unconfirmed; station data are licensed."),
    "T05": ("independent validation", "PMD historical records (not fully digitised); ERA5 from 1940",
            [1, 1, 1, 2, 1, 1, 1], "Long station records exist on paper only (Copernicus data rescue)."),
    "T06": ("adaptation", "Solar and wind measurements at few stations; plant data held by operators (access unknown)",
            [1, 1, 2, 1, 1, 1, 1], "Long-term, high-quality solar data are scarce in Pakistan (Hadi et al. 2026)."),
    "T07": ("adaptation", "Utility and grid load data (NTDC, distribution companies); used by 43 Pakistani systems in the records",
            [1, 1, 2, 1, 1, 1, 1], "Load data are held by utilities; research access is case by case."),
    "T08": ("adaptation", "Building and industrial energy data; no national source identified", None,
            "No source of building or industrial energy data for Pakistan was identified; only 4 Pakistani systems in the records."),
    "T09": ("inference", "City traffic counts and vehicle data; no open source identified", None,
            "No open traffic data source for Pakistani cities was identified; 6 Pakistani systems in the records."),
    "T10": ("independent validation", "Sentinel-5P and EMIT (open) for inference; national inventory in the Pakistan Climate Transparency Platform (access to check)",
            [2, 1, 1, 2, 1, 1, 1], "Satellite inputs are open, but the national inventory needed for validation is not yet accessible."),
    "T11": ("independent validation", "Landsat and Sentinel (open); forest inventory and field plots",
            [2, 2, 2, 2, 1, 2, 1], "Field reference data are limited; 37 Pakistani classical-ML systems show the inputs are usable."),
    "T12": ("adaptation", "IAM scenario databases (open); Pakistan is usually inside a South Asia region",
            [1, 2, 1, 2, 2, 2, 2], "Few IAMs represent Pakistan as its own region."),
    "T13": ("independent validation", "NDC 3.0, NAP and policy texts (open, in English)",
            [2, 2, 2, 2, 1, 2, 2], "No labelled set of Pakistani policy text exists for validation; expert judgement is the reference."),
    "T14": ("independent validation", "Indus river flows (WAPDA, FFD; access to check); Flood Hub and GloFAS (open); 2022 PDNA",
            [1, 1, 1, 2, 1, 1, 1], "Gauge data access is unconfirmed, and records of past flood events are few (Yirenkyi et al. 2026)."),
    "T15": ("independent validation", "Landsat, Sentinel, GRACE and ERA5 (open); Tarbela inflows 1981-2024; groundwater wells",
            [2, 2, 1, 2, 1, 1, 1], "Gauge and well data are held by agencies; 58 Pakistani classical-ML systems used them in research."),
    "T16": ("independent validation", "PMD stations (paid); health outcome records (no national source identified)",
            [1, 1, 2, 2, 1, 1, 1], "Temperature data can be obtained; health outcome data for validating heat-health warnings are lacking."),
    "T17": ("independent validation", "Landsat and Sentinel (open) for lake mapping; few recorded GLOF events",
            [2, 1, 2, 2, 1, 2, 2], "Lake mapping data are open, but the record of outburst events is short."),
    "T18": ("adaptation", "Sentinel and Landsat (open); district crop statistics; PMD stations",
            [2, 1, 2, 2, 1, 1, 1], "Yield records are short (SciRep 2025 wheat study) and station data are licensed."),
    "T19": ("independent validation", "MODIS and Sentinel-5P (open); ground monitors in Lahore and other cities",
            [1, 1, 2, 2, 1, 1, 2], "Ground monitors are few and concentrated in a few cities."),
    "T20": ("independent validation", "Sentinel, Landsat and DEMs (open); 2022 flood extents and PDNA",
            [2, 1, 2, 2, 1, 2, 2], "Flood and landslide inventories are short; 79 Pakistani classical-ML systems used open inputs."),
    "T21": ("adaptation", "2022 PDNA (district level, open); building-level damage labels for Pakistan not identified",
            [1, 1, 1, 2, 1, 2, 2], "Damage labels exist mostly abroad; Pakistani labels at building level were not found."),
}

# Risk profile per task: C1 follows data readiness; C2, C3, C5, C6, C7 per task; C4 per method class.
# Values: L, M, H, U (Unknown), NA. Keys may be overridden per method class with "task|class".
RISK = {
    "T01": dict(C2="L", C3="H", C5="M", C6="H", C7="NA", conf="High",
                why="AIFS validated independently for the monsoon (Gupta et al. 2025); AI worse than NWP for record-breaking extremes (Zhang et al. 2025); NWP skill lower in low-income countries (Linsenmeier and Shrader 2026); MAZU adopted by PMD without published skill."),
    "T01|Classical ML": dict(C2="M", C3="U", conf="Medium", why="Station-level classical models validated by developers only."),
    "T02": dict(C2="M", C3="U", C5="M", C6="H", C7="NA", conf="Medium", why="Developer validation; NDMA issues outlooks; forecast skill lower in low-income countries."),
    "T03|Classical ML": dict(C3="U", why="Classical surrogates have not been tested on new forcing conditions; the failed test (Lütjens et al. 2025) is of ClimaX, in U06 (corrected 22 Dec 2026 to the C3 rule)."),
    "T03": dict(C2="M", C3="H", C5="M", C6="M", C7="NA", conf="Medium",
                why="ClimaX worse than linear pattern scaling on 3 of 4 variables; emulators need out-of-distribution tests (Beucler et al. 2026)."),
    "T04": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="CorrDiff shown only over Taiwan; Pakistani downscaling validated by developers."),
    "T05": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Low", why="Mostly developer studies; extremes are the target but records are short; no test against a non-AI baseline on extremes was found, so C3 is Unknown (corrected 22 Dec 2026 from M to the C3 rule)."),
    "T06": dict(C2="M", C3="U", C5="M", C6="M", C7="L", conf="Medium", why="Pakistani wind and solar studies validated by developers; no rebound mechanism from forecasting."),
    "T07": dict(C2="M", C3="U", C5="M", C6="M", C7="M", conf="Medium", why="Efficiency gains may be offset by rebound (Kaack et al. 2022)."),
    "T08": dict(C2="M", C3="U", C5="M", C6="M", C7="M", conf="Low", why="Not assessed in full: data-blocked."),
    "T09": dict(C2="M", C3="U", C5="M", C6="M", C7="M", conf="Low", why="Not assessed in full: data-blocked."),
    "T10": dict(C2="M", C3="U", C5="M", C6="M", C7="L", conf="Medium", why="Methane detection validated on simulated plumes and by developers; SRON runs weekly detections."),
    "T11": dict(C2="M", C3="U", C5="M", C6="M", C7="L", conf="Medium", why="Many Pakistani land-cover studies, all developer-validated."),
    "T12": dict(C2="M", C3="U", C5="H", C6="M", C7="L", conf="Low",
                why="ML-IAM (Shin et al. 2026, GMD) is validated by its developers on held-out scenarios; no test outside the training scenarios against a non-AI baseline was found, so C3 is Unknown (corrected 22 Dec 2026 from H to the C3 rule); no Pakistani agency runs IAMs."),
    "T13": dict(C2="M", C3="NA", C5="M", C6="M", C7="NA", conf="Low", why="LLM tools judged by experts or compared with GPT-4 only."),
    "T14": dict(C2="M", C3="H", C5="M", C6="M", C7="NA", conf="Medium",
                why="Upper Indus: conceptual model best for flood events (Ougahi and Rowan 2026); Kabul LSTM accuracy declines after day 4; Google model contested (Li et al. 2026)."),
    "T15": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="Tarbela inflow models validated by developers (R2 0.87-0.88)."),
    "T16": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Low", why="Heat prediction from PMD data with a short record; no health validation."),
    "T17": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="HKH lake mapping is regional evidence; GLOF prediction itself is little tested."),
    "T18": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="Wheat yield R2 0.4-0.88 with a short record."),
    "T19": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="Lahore PM2.5 ensemble validated by developers."),
    "T20": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Medium", why="National flood susceptibility maps validated against inventories by developers."),
    "T21": dict(C2="M", C3="U", C5="M", C6="M", C7="NA", conf="Low", why="Damage models trained mostly on foreign disasters."),
}
C4 = {"Classical ML": "L", "Discriminative DL": "M", "Generative DL": "M", "Foundation model or LLM": "M"}
C4_OVERRIDE = {"T14|Discriminative DL": "H"}  # the leading system is Google's Flood Hub, with no agreement with a Pakistani agency
WORD = {"L": "Low", "M": "Medium", "H": "High", "U": "Unknown", "NA": "Not applicable"}


def readiness(scores):
    if scores is None:
        return "Unknown"
    if min(scores) == 0:
        return "Insufficient"
    return "Sufficient" if min(scores) == 2 else "Conditional"


def conclusion(align, ready):
    if align not in ("Explicit", "Broad"):
        return "Not aligned"
    return {"Sufficient": "Feasible candidate", "Conditional": "Conditional candidate"}.get(ready, "Aligned but data-blocked")


def main():
    with open(DR, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["task_id", "weakest_required_role", "key_datasets"] + CRIT + ["data_readiness", "condition", "coder", "checker"])
        for t, (role, ds, sc, cond) in DATA.items():
            w.writerow([t, role, ds] + (sc if sc else ["U"] * 7) + [readiness(sc), cond,
                       "Claude (draft, 6 Dec 2026)",
                       "Claude (verification pass, 6 Dec 2026): scores re-read against the anchors; rule of plan 8.2 applied; "
                       "Mohammad Ibrahim (member check, 7 Dec 2026): agreed"])
    rows = list(csv.DictReader(open(USE, encoding="utf-8")))
    cols = list(rows[0].keys())
    for r in rows:
        t = r["task_id"]
        ready = readiness(DATA[t][2])
        r["data_readiness"] = ready
        r["combined_conclusion"] = conclusion(r["policy_alignment"], ready)
        classes = r["method_class"].split(" + ")
        prof = dict(RISK[t])
        for c in classes:
            prof.update(RISK.get(f"{t}|{c}", {}))
        if r["combined_conclusion"] in ("Feasible candidate", "Conditional candidate"):
            prof["C1"] = "L" if ready == "Sufficient" else "M"
            prof["C4"] = C4_OVERRIDE.get(f"{t}|{classes[0]}") or max((C4[c] for c in classes), key="LMH".index)
            for k in ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]:
                r[k] = WORD[prof[k]]
            r["evidence_confidence"] = prof["conf"]
        else:
            for k in ["C1", "C2", "C3", "C4", "C5", "C6", "C7"]:
                r[k] = "Not assessed"
            r["evidence_confidence"] = prof["conf"]
        base = r["notes"].split(" Data condition: ")[0]  # keep reruns from appending the same text again
        r["notes"] = f"{base} Data condition: {DATA[t][3]} Risk basis: {prof['why']}"
    with open(USE, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    from collections import Counter
    print(Counter(r["combined_conclusion"] for r in rows))


if __name__ == "__main__":
    main()
