"""Detect the quality flags of Houssein et al. (2026), named in plan Section 5.8, in the full texts that were read.

For each included paper with a downloaded PDF (references/fulltext/, local only), the text before the reference list
is searched for:
  validation_split   a held-out test set, cross-validation or an independent validation period
  uncertainty        uncertainty quantified in results (intervals, CRPS, ensemble spread, spread across runs),
                     not merely mentioned
  code_open          code in a public repository (GitHub, GitLab, Zenodo, Figshare, Code Ocean) or stated as public
  data_open          data stated as publicly or openly available (not "on request")
  compute_reported   hardware, training time, compute or energy reported
The flag "baseline comparison" comes from the full-text list: Yes if a non-AI baseline was compared, by the same rule
as the performance code in build_records.py (calibration rule 4).
Each flag is Yes or No; rows without a full text are left empty. These are automatic flags and can miss wording, so
a No means "not found in the text", not "absent".

Usage (from the project root): python3 work/scripts/quality_flags.py
Output: work/records/quality_flags.csv
"""
import csv, glob, os, re, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_records import performance  # the same non-AI baseline rule as the system records

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/../.."
FT = f"{ROOT}/work/fulltext/fulltext_list.csv"
PDF = f"{ROOT}/references/fulltext"
OUT = f"{ROOT}/work/records/quality_flags.csv"
FLAGS = {
    "validation_split": r"test(ing)? (set|data|period|sample)|held[- ]out|hold[- ]out|validation (set|period|data)|"
                        r"cross[- ]validation|k-fold|\d+-fold|out-of-sample|independent (test|validation)|"
                        r"train(ing)?[,/ ]+(validation[,/ ]+)?test|leave-one-",
    "uncertainty": r"(prediction|credible) intervals?|confidence (intervals?|bands?) (of|for|around|on) (the )?"
                   r"(predict|forecast|estimat|project|model|output)|\bcrps\b|ensemble spread|monte carlo dropout|"
                   r"conformal|quantile (regression|loss)|uncertainty (bounds?|bands?|intervals?|estimates) (of|for) (the )?"
                   r"(predict|forecast|estimat|project|model)",
    "code_open": r"github\.com|gitlab\.com|zenodo\.org|figshare\.com|codeocean|code (is|are) (publicly |openly |freely )?"
                 r"available (at|from|on|in)|code availability[^.]{0,120}(github|zenodo|https?://)",
    "data_open": r"(data|dataset)s? (is|are|were) (publicly|openly|freely) available|publicly available (data|dataset)|"
                 r"open[- ]access (data|dataset)|data availability[^.]{0,160}(publicly|openly|freely|https?://|doi\.org)",
    "compute_reported": r"(geforce|tesla|quadro|\brtx ?\d|\bgtx ?\d|\ba100\b|\bv100\b|\bh100\b|\bp100\b|\bt4 gpu|"
                        r"\btpu ?v\d|\bgpus?\b[^.]{0,40}(memory|\d+ ?gb)|gpu[- ]hours|cpu[- ]hours|node[- ]hours|"
                        r"(trained|training|run|ran) (on|using) [^.]{0,40}\bgpus?\b|training took|"
                        r"wall[- ]clock time)",
}
RX = {k: re.compile(v, re.I) for k, v in FLAGS.items()}
# Every uncertainty match was read on 6 December 2026; in these papers the words only recommend uncertainty
# estimates, describe other studies, or mean something else (a forecast interval in time, a map projection).
NOT_UNCERTAINTY = {"FT0008", "FT0033", "FT0116", "FT0172", "FT0175", "FT0283", "FT0356", "FT0377", "FT0468", "FT0510",
                   "FT0545", "FT0665", "FT0711", "FT0950", "FT0974", "FT1146", "FT1164", "FT1300", "FT1573", "FT1826"}


def body(text):
    # Drop the reference list: cut at the last heading "References" or "Bibliography" in the second half.
    m = list(re.finditer(r"\n\s*(references|bibliography|literature cited)\s*\n", text, re.I))
    if m and m[-1].start() > len(text) * 0.4:
        text = text[:m[-1].start()]
    return re.sub(r"-\n(\w)", r"\1", text).replace("\n", " ")


def main():
    rows = [r for r in csv.DictReader(open(FT, encoding="utf-8")) if r["ft_decision"] == "Include"]
    out = []
    for r in rows:
        rec = {"ft_id": r["ft_id"]}
        b = r["baseline_comparison"].lower()
        rec["baseline_non_ai"] = ""
        files = glob.glob(f"{PDF}/{r['ft_id']}_*.pdf") if r["ft_available"] == "full text" else []
        if files:
            try:
                t = subprocess.run(["pdftotext", "-q", files[0], "-"], capture_output=True, text=True, timeout=90).stdout
            except subprocess.TimeoutExpired:
                t = ""
            if len(t) > 2000:
                t = body(t)
                for k, rx in RX.items():
                    rec[k] = "Yes" if rx.search(t) else "No"
                if r["ft_id"] in NOT_UNCERTAINTY:
                    rec["uncertainty"] = "No"
                rec["baseline_non_ai"] = "No" if performance(b) == "Unknown" else "Yes"
        out.append(rec)
    cols = ["ft_id", "baseline_non_ai"] + list(FLAGS)
    with open(OUT, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(out)
    done = [o for o in out if "validation_split" in o]
    print("papers with text", len(done))
    for k in ["baseline_non_ai"] + list(FLAGS):
        print(k, sum(o.get(k) == "Yes" for o in done))


if __name__ == "__main__":
    main()
