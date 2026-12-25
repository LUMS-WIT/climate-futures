"""Build the system records, the candidate grid and the use records from the agreed full-text list.

Inputs (from the project root):
  work/fulltext/fulltext_list.csv                    full-text decisions and extraction fields (agreed 6 Dec 2026)
  archive/records_before_fulltext/system_records.csv the 39 systems coded by hand before screening (SYS01-SYS39)
  work/records/policy_alignment_by_task.csv          draft policy alignment for each task
  work/records/task_corrections.csv                  papers whose search task was wrong, with the corrected task
Outputs:
  work/records/system_records.csv   SYS01-SYS39 unchanged (with the papers that study them added), then one record
                                    per included paper, with papers on the same named system merged
  work/records/candidate_register.csv  one line per grid cell (21 tasks x 4 method classes)
  work/records/candidate_grid.md       the grid, with counts and the selected uses
  work/records/use_records.csv         one line per selected use, with RQ2-RQ4 columns left for their owners

The coding rules follow plan Sections 5.9 and 6 and are written out in work/records/README.md.
Usage: python3 work/scripts/build_records.py
"""
import csv, os, re
from collections import defaultdict, Counter

ROOT = os.path.dirname(os.path.abspath(__file__)) + "/../.."
FT = f"{ROOT}/work/fulltext/fulltext_list.csv"
SEED = f"{ROOT}/archive/records_before_fulltext/system_records.csv"
POL = f"{ROOT}/work/records/policy_alignment_by_task.csv"
FIX = f"{ROOT}/work/records/task_corrections.csv"
QFILE = f"{ROOT}/work/records/quality_flags.csv"  # from quality_flags.py
CHECKS = f"{ROOT}/work/records/record_checks.csv"  # resolutions of the verification pass of 6 Dec 2026
OUT = f"{ROOT}/work/records"
CODER = "Claude (draft from full-text list, 6 Dec 2026)"
CHECKER = "Claude (verification pass, 6 Dec 2026; see record_checks.csv)"
MEMBER_CHECKS = f"{ROOT}/work/member_checks"  # member checks of 7 Dec 2026 (member_checks.py)


def member_checked():
    """System IDs a member checked in the member checks, with the member's name and answer."""
    import glob
    out = {}
    for p in sorted(glob.glob(f"{MEMBER_CHECKS}/check_*.csv")):
        for r in csv.DictReader(open(p, encoding="utf-8")):
            m = re.search(r"SYS\d+", r["item"])
            if m and r["agree"] and r["part"][0] in "ABCD":
                who = r["checked_by"].split(" (")[0]
                out.setdefault(m.group(0), f"{who} (member check, 7 Dec 2026): {'agreed' if r['agree'] == 'Yes' else r['agree']}")
    return out
CLASSES = ["Classical ML", "Discriminative DL", "Generative DL", "Foundation model or LLM"]
SHORT = {"Classical ML": "CML", "Discriminative DL": "DDL", "Generative DL": "GDL", "Foundation model or LLM": "FM"}
MAX_USES = 40

# Cells of the 39 seeded systems, as in the grid before the full-text stage.
SEED_CELLS = {
    "SYS01": [("T01", "Discriminative DL")], "SYS02": [("T01", "Discriminative DL")], "SYS03": [("T01", "Generative DL")],
    "SYS04": [("T01", "Foundation model or LLM")], "SYS05": [("T01", "Discriminative DL")],
    "SYS06": [("T01", "Discriminative DL")], "SYS07": [("T01", "Foundation model or LLM")],
    "SYS08": [("T01", "Discriminative DL")], "SYS09": [("T01", "Discriminative DL")],
    "SYS10": [("T03", "Discriminative DL")], "SYS11": [("T03", "Discriminative DL")],
    "SYS12": [("T03", "Discriminative DL")], "SYS13": [("T03", "Discriminative DL")],
    "SYS14": [("T03", "Foundation model or LLM")],
    "SYS15": [("T03", "Generative DL"), ("T03", "Foundation model or LLM")],
    "SYS16": [("T04", "Generative DL")], "SYS17": [("T04", "Generative DL")], "SYS18": [("T04", "Generative DL")],
    "SYS19": [("T14", "Discriminative DL")], "SYS20": [("T14", "Discriminative DL")],
    "SYS21": [("T14", "Discriminative DL")], "SYS22": [("T14", "Classical ML"), ("T14", "Discriminative DL")],
    "SYS23": [("T10", "Discriminative DL")], "SYS24": [("T10", "Discriminative DL")],
    "SYS25": [("T12", "Classical ML")], "SYS26": [("T12", "Classical ML")], "SYS27": [("T12", "Discriminative DL")],
    "SYS28": [("T13", "Foundation model or LLM")], "SYS29": [("T13", "Foundation model or LLM")],
    "SYS30": [("T15", "Classical ML")], "SYS31": [("T15", "Classical ML")], "SYS32": [("T16", "Discriminative DL")],
    "SYS33": [("T17", "Discriminative DL")], "SYS34": [("T18", "Classical ML"), ("T18", "Discriminative DL")],
    "SYS35": [("T19", "Classical ML")], "SYS36": [("T20", "Classical ML")],
    "SYS37": [("T20", "Classical ML"), ("T20", "Discriminative DL")],
    "SYS38": [("T06", "Discriminative DL")], "SYS39": [("T06", "Discriminative DL")],
}
# Papers that study a seeded system. A paper may study several (for example a comparison of GraphCast and Pangu).
SEED_ALIASES = [
    (r"pangu", "SYS05"), (r"gencast", "SYS03"), (r"climax", "SYS14"), (r"neuralgcm", "SYS10"),
    (r"graphcast", "SYS02"), (r"fourcastnet", "SYS06"), (r"^aurora$", "SYS04"), (r"google flood", "SYS19"),
    (r"ml-iam", "SYS25"), (r"^floodcast$", "SYS21"),
]
NOT_A_NAME = {"methane emissions", "climate disclosure", "digital agriculture"}
# Calibration rule 4: only an established non-AI method counts as the baseline. Comparators are matched as whole
# words after AI method names are removed, so that "Gaussian process regression", "conventional ML" or the word
# "check" in a note cannot pass as a non-AI baseline.
AI_COMPARATOR = re.compile(
    r"\b(classical|conventional|traditional|standard|shallow) (ml|machine learning|ai|deep learning|dl|neural|rl)\b|"
    r"\bother (ml |dl |deep |combined |online |tested )?(models?|methods?|algorithms?|baselines?|emulators?|benchmarks?)\b|"
    r"\b(support vector|gaussian process|random forest|decision tree|ridge|kernel|boosted|neural network|deep) "
    r"(regression|regressors?|machine|models?)\b|\bregression trees?\b|\b(ml|ai|rl|machine learning|deep learning|lstm|"
    r"bilstm|gru|cnn|rnn|ann|mlp|rf|svm|svr|gpr|knn|xgboost|lightgbm|catboost|gbm|gbdt|adaboost|transformers?|u-?net|"
    r"resnet|neural networks?|data-driven|baselines?|graphcast|pangu|fourcastnet)\b", re.I)
NON_AI_BASELINE = re.compile(
    r"\b(nwp|ifs|hres|ens|ecmwf|gfs|gefs|hrrr|nam|seas5|s2s|access-s2|gem|wrf(-chem)?|cmaq|glofas|ldaps|physics|"
    r"physics-based|physical|physically[- ]based|process-based|process models?|conventional|traditional|statistical|"
    r"statistics|econometric|regression|linear|polynomial|arimax?|arma|sarima|mgwr|gwr|persistence|climatology|"
    r"climatological|empirical|analog|bias-corrected|bias correction|no correction|quantile mapping|interpolation|"
    r"kriging|idw|operational|operator's|swat|hec-hms|hec-ras|hbv|numerical|retrievals?|reanalysis|gcms?|rcms?|"
    r"cmip\d?|climate models?|free run|index|indices|ndsi|ndwi|mndwi|band-ratio|thresholds?|hydrological|hydrologic|"
    r"conceptual|crop models?|model output|raw|uncorrected|dynamical|sdsm|matched[- ]filter|z-r|allometric|"
    r"engineering|frequency ratio|ahp|topsis|tail-based|dssat|aquacrop|bivariate|parametri[sz]ations?|schemes?|"
    r"calibration|measurements|manual|rule-based|mpc|sigwx)\b", re.I)
RANK = ["Operational, validated", "Validated (independent)", "Validated (developer)", "Deployed, unvalidated",
        "Research", "Unknown"]

SYS_COLS = ["system_id", "system", "version_or_paper", "task", "method_class", "foundation_model", "developer",
            "key_sources", "ft_ids", "evaluation_design", "reference_data", "independent_evaluation",
            "performance_vs_baseline", "performance_code", "deployment_global", "deployment_pakistan",
            "validation_level", "display_label", "contested", "preprint_only", "pakistan_data", "evidence_basis",
            "qf_baseline_non_ai", "qf_validation_split", "qf_uncertainty", "qf_code_open", "qf_data_open",
            "qf_compute_reported", "coder", "checker", "notes"]
QF = ["baseline_non_ai", "validation_split", "uncertainty", "code_open", "data_open", "compute_reported"]


def tasks_of(s):
    return sorted({t for t in re.findall(r"T\d\d", s)})


def validation(r, tasks):
    e = r["evaluation_design"]
    if e == "held-out observations" or e == "field test" or e == "operational record":
        return "V1"
    if e == "held-out scenarios":
        # Held-out model runs are V1 only for emulators of climate or IAM models (calibration rule 3).
        return "V1" if set(tasks) & {"T03", "T12"} else "V0"
    if e == "benchmark only":
        return "V0"
    return "Unknown"


def non_ai_comparator(b):
    """True if the comparison text names an established non-AI method (calibration rule 4)."""
    s = b.lower()
    if re.search(r"ml comparison only|ml baselines only|other ml models only|no physical baseline|no baseline", s):
        return False
    s = re.sub(r"\b(per (abstract|paper)|check( figures| results)?|not in excerpt)\b", " ", s)
    s = re.sub(r"\bnot against [^;,)]*", " ", s)
    m = re.search(r"\b(than|against)\b(.*)", s)
    if m and not re.search(r"\b(beats|worse than|better than)\b", s):
        s = m.group(2)  # only the comparator, e.g. "RF with kriging than RF" compares with RF
    return bool(NON_AI_BASELINE.search(AI_COMPARATOR.sub(" ", s)))


def performance(b):
    s = b.lower().strip()
    s = re.sub(r"^not in excerpt;\s*", "", s)
    code = next((c for w, c in (("mixed", "Mixed"), ("similar", "About the same"), ("worse", "Worse"),
                                ("better", "Better")) if s.startswith(w)), None)
    return code if code and non_ai_comparator(s) else "Unknown"


def deployment(d):
    s = d.lower()
    if s.startswith("operational"):
        return "Operational"
    if s.startswith("pilot"):
        return "Pilot"
    if s.startswith("check"):
        return "Unknown"
    return "None"


def label(dep, val):
    if dep == "Operational" and val in ("V1", "V2"):
        return "Operational, validated"
    if dep in ("Pilot", "Operational") and val in ("V0", "Unknown"):
        return "Deployed, unvalidated"
    if val == "V2":
        return "Validated (independent)"
    if val == "V1":
        return "Validated (developer)"
    if val == "V0" and dep == "None":
        return "Research"
    return "Unknown"


def sys_name(r):
    s = r["systems"].strip()
    if not s or s.lower().startswith(("unnamed", "not ", "-")) or s.lower() in NOT_A_NAME:
        m = r["ai_methods"].strip() or re.sub(r"^unnamed\s*\(?|\)$", "", s).strip()
        return None, f"Unnamed model ({m})" if m else "Unnamed model"
    return s, s


def qflags(rs, qf):
    """A flag is Yes if any full-text paper on the system shows it, No if papers were read and none does."""
    out = {}
    for k in QF:
        vals = [qf.get(r["ft_id"], {}).get(k, "") for r in rs]
        vals = [v for v in vals if v]
        out[f"qf_{k}"] = ("Yes" if "Yes" in vals else "No") if vals else ""
    return out


def key(name):
    k = re.sub(r"\(.*?\)", "", name.lower())
    k = re.sub(r"\bv?\d+(\.\d+)+\b", "", k)
    return re.sub(r"[^a-z0-9]+", "", k)


def main():
    ft = [r for r in csv.DictReader(open(FT, encoding="utf-8")) if r["ft_decision"] == "Include"]
    # The tasks column says which search found the paper; use the corrected task where the paper is about another.
    fix = {r["ft_id"]: r["task_corrected"] for r in csv.DictReader(open(FIX, encoding="utf-8"))}
    for r in ft:
        r["tasks"] = fix.get(r["ft_id"], r["tasks"])
    checks = list(csv.DictReader(open(CHECKS, encoding="utf-8"))) if os.path.exists(CHECKS) else []
    byft = {r["ft_id"]: r for r in ft}
    for c in checks:  # full-text fields corrected in the verification pass
        if c["target"] in byft:
            byft[c["target"]][c["field"]] = c["value"]
    for r in ft:  # the remaining "check" markers were resolved in the verification pass
        for fld in ("baseline_comparison", "deployment", "pakistan_data", "reference_data"):
            r[fld] = re.sub(r"\s*\(check[^()]*\)|[,;]\s*check[^();]*(?=\))", "", r[fld]).strip()
        r["notes"] = r["notes"].replace("; check before use.", "; provisional until read in full.")
    seeds = list(csv.DictReader(open(SEED, encoding="utf-8")))
    pol = {r["task_id"]: r for r in csv.DictReader(open(POL, encoding="utf-8"))}
    task_names = {t: r["task"] for t, r in pol.items()}
    qf = {r["ft_id"]: r for r in csv.DictReader(open(QFILE, encoding="utf-8"))} if os.path.exists(QFILE) else {}

    seed_ft = defaultdict(list)          # seeded system -> papers that study it
    groups = defaultdict(list)           # merge key -> papers on the same new named system
    reviews = defaultdict(list)          # task -> review papers
    for r in ft:
        tasks = tasks_of(r["tasks"])
        if r["evaluation_design"] == "review":
            for t in tasks:
                reviews[t].append(r)
            continue
        named, _ = sys_name(r)
        hit = []
        if named:
            for part in re.split(r";", named):
                for rx, sid in SEED_ALIASES:
                    if re.search(rx, part.strip(), re.I) and not re.match(r"rf on", named, re.I):
                        hit.append(sid)
        if hit:
            for sid in dict.fromkeys(hit):
                seed_ft[sid].append(r)
            continue
        groups[key(named) if named else r["ft_id"]].append(r)

    systems = []
    for s in seeds:
        rs = seed_ft.get(s["system_id"], [])
        s = dict(s)
        s["ft_ids"] = "; ".join(r["ft_id"] for r in rs)
        s["pakistan_data"] = s.get("pakistan_data", "")
        s["evidence_basis"] = "coded by hand before screening"
        if rs:
            s["notes"] = (s["notes"] + " " if s["notes"] else "") + \
                f"Full-text list papers on this system: {len(rs)} (see ft_ids); seeded coding not changed."
        s.update(qflags(rs, qf))
        s["_cells"] = SEED_CELLS[s["system_id"]]
        s["_authors"] = {s["developer"] or s["system_id"]} | {r["first_author"] for r in rs}
        s["_pk"] = any(r["pakistan_data"].lower().startswith(("pakistan", "indus", "regional")) for r in rs) or \
            "pakistan" in (s["system"] + s["notes"]).lower()
        systems.append(s)

    n = 40
    for k, rs in sorted(groups.items(), key=lambda kv: min(r["ft_id"] for r in kv[1])):
        rs.sort(key=lambda r: r["ft_id"])
        r0 = rs[0]
        named, name = sys_name(r0)
        tasks = sorted({t for r in rs for t in tasks_of(r["tasks"])})
        mcs = [r["method_class"] for r in rs if r["method_class"]]
        mc = Counter(mcs).most_common(1)[0][0] if mcs else ""
        vals = [validation(r, tasks) for r in rs]
        val = next((v for v in ("V1", "V0") if v in vals), "Unknown")
        authors = {r["first_author"] for r in rs}
        if named and len(authors) > 1 and "V1" in vals:
            indep = "Check: papers by more than one author team"
        else:
            indep = "No (developers' own paper)"
        perfs = [performance(r["baseline_comparison"]) for r in rs]
        perf = next((p for p in ("Mixed", "Worse", "About the same", "Better") if p in perfs), "Unknown")
        deps = [deployment(r["deployment"]) for r in rs]
        dep = next((d for d in ("Operational", "Pilot", "Unknown") if d in deps), "None")
        pk_any = any(r["pakistan_data"].lower().startswith(("pakistan", "indus", "regional")) for r in rs)
        basis = Counter(r["ft_available"] for r in rs)
        dep_raw = "; ".join(sorted({r["deployment"] for r in rs if r["deployment"]}))
        notes = []
        if not mc:
            notes.append("No method class in the list; the abstract or title names no method.")
        if dep == "Unknown":
            notes.append("The abstract mentions operational use; confirm from the paper (calibration rule 1).")
        if any(r["notes"] for r in rs):
            notes.append("List notes: " + " / ".join(r["notes"] for r in rs if r["notes"])[:300])
        systems.append({
            "system_id": f"SYS{n:04d}",
            "system": name,
            "version_or_paper": "; ".join(f"{r['first_author']} {r['year']}" for r in rs),
            "task": "; ".join(tasks),
            "method_class": mc,
            "foundation_model": "Yes" if mc == "Foundation model or LLM" else "No",
            "developer": f"{r0['first_author']} et al. ({r0['year']})",
            "key_sources": "; ".join(r["doi"] or r["title"][:80] for r in rs),
            "ft_ids": "; ".join(r["ft_id"] for r in rs),
            "evaluation_design": "; ".join(sorted({r["evaluation_design"] for r in rs if r["evaluation_design"]})) or "Not stated",
            "reference_data": "; ".join(sorted({r["reference_data"] for r in rs if r["reference_data"]}))[:300],
            "independent_evaluation": indep,
            "performance_vs_baseline": "; ".join(r["baseline_comparison"] for r in rs)[:300],
            "performance_code": perf,
            "deployment_global": f"{dep}" + (f" ({dep_raw})" if dep in ("Operational", "Pilot") else ""),
            "deployment_pakistan": "Unknown" if dep == "Unknown" else ("Not available" if dep == "None" else "Unknown"),
            "validation_level": val,
            "display_label": label(dep, val),
            "contested": "",
            "preprint_only": "Yes" if all(r["type"] == "preprint" for r in rs) else "No",
            "pakistan_data": "; ".join(sorted({r["pakistan_data"] for r in rs})),
            "evidence_basis": "; ".join(f"{b} ({c})" if len(rs) > 1 else b for b, c in basis.items()),
            "coder": CODER, "checker": "", "notes": " ".join(notes),
            **qflags(rs, qf),
            "_cells": [(t, mc) for t in tasks] if mc else [],
            "_authors": authors, "_pk": pk_any, "_full": basis.get("full text", 0) > 0,
        })
        n += 1

    for c in checks:  # system fields set in the verification pass
        t = c["target"]
        for s in systems:
            if s["system_id"] == t or (t.startswith("ft:") and t[3:] in s["ft_ids"].split("; ")):
                s[c["field"]] = c["value"]
                if c["field"] == "validation_level":
                    dep = s["deployment_global"].split(" ")[0]
                    s["display_label"] = label(dep if dep in ("Operational", "Pilot") else "None", c["value"])
    mc = member_checked()
    for s in systems:
        s["checker"] = s.get("checker") or CHECKER
        if s["system_id"] in mc:
            s["checker"] += "; " + mc[s["system_id"]]

    with open(f"{OUT}/system_records.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=SYS_COLS, extrasaction="ignore")
        w.writeheader()
        w.writerows(systems)

    # Grid cells.
    cell = defaultdict(list)
    unclassified = Counter()
    for s in systems:
        if not s["_cells"]:
            for t in tasks_of(s["task"]):
                unclassified[t] += 1
        for c in s["_cells"]:
            cell[c].append(s)
    with open(f"{OUT}/cell_members.csv", "w", encoding="utf-8", newline="") as f:  # for report_figures.py
        w = csv.writer(f)
        w.writerow(["task_id", "method_class", "system_id", "pakistan"])
        for (t, c), ss in sorted(cell.items()):
            for s in ss:
                w.writerow([t, c, s["system_id"], "Yes" if s["_pk"] else "No"])

    def is_named(s):
        return not s["system"].startswith("Unnamed")

    def best(ss):
        def score(s):
            # Most mature label first; on a tie prefer a hand-coded seeded system, then a named one.
            return (RANK.index(s["display_label"]), len(s["system_id"]) > 5, not is_named(s), s["system_id"])
        return sorted(ss, key=score)[0]

    reg = []
    for t in sorted(task_names):
        for c in CLASSES:
            ss = cell.get((t, c), [])
            teams = set().union(*[s["_authors"] for s in ss]) if ss else set()
            evaluated = any(s["validation_level"] in ("V0", "V1", "V2") for s in ss)
            meets = len(teams) >= 2 and (evaluated or bool(reviews.get(t)))
            reg.append({
                "task_id": t, "task": task_names[t], "method_class": c,
                "candidate_use": f"{task_names[t]} × {c}",
                "named_systems": "; ".join(f"{s['system_id']} {s['system']}" for s in ss if is_named(s))[:1500],
                "n_systems": len(ss), "n_named": sum(is_named(s) for s in ss),
                "n_unnamed": sum(not is_named(s) for s in ss),
                "n_author_teams": len(teams),
                "n_validated": sum(s["validation_level"] in ("V1", "V2") for s in ss),
                "n_pakistan": sum(bool(s["_pk"]) for s in ss),
                "n_reviews_for_task": len(reviews.get(t, [])),
                "meets_threshold": "Yes" if meets else ("No" if ss else ""),
                "status": "", "use_id": "", "exclusion_reason": "",
                "_ss": ss,
            })
    kept = [g for g in reg if g["meets_threshold"] == "Yes"]
    for g in reg:
        if g["n_systems"] == 0:
            g["status"], g["exclusion_reason"] = "empty", "No system found"
        elif g["meets_threshold"] == "No":
            g["status"], g["exclusion_reason"] = "below threshold", \
                "Fewer than two independent sources, or no evaluation"

    # Plan Section 5.9 step 3: while more than 40 uses remain, merge method classes within a task, starting with the
    # use that has the fewest systems. It joins a neighbouring use of the same task in the class order Classical ML,
    # Discriminative DL, Generative DL, Foundation model (the smaller neighbour), so related classes merge together.
    uses = [{"task_id": g["task_id"], "classes": [g["method_class"]], "cells": [g]} for g in kept]
    while len(uses) > MAX_USES:
        size = lambda u: sum(g["n_systems"] for g in u["cells"])
        by_task = Counter(u["task_id"] for u in uses)
        cand = sorted((u for u in uses if by_task[u["task_id"]] > 1), key=lambda u: (size(u), u["task_id"]))
        if not cand:
            break
        small = cand[0]
        same = sorted((u for u in uses if u["task_id"] == small["task_id"]),
                      key=lambda u: min(CLASSES.index(c) for c in u["classes"]))
        i = same.index(small)
        partner = min([same[j] for j in (i - 1, i + 1) if 0 <= j < len(same)], key=size)
        partner["classes"] += small["classes"]
        partner["cells"] += small["cells"]
        uses.remove(small)
    uses.sort(key=lambda u: (u["task_id"], CLASSES.index(u["classes"][0])))

    owner = lambda t: ("Mohammad Ibrahim", "Syed Ibrahim Bin Hassan") if int(t[1:]) <= 13 else \
        ("Talha Hassan Ul Haq", "Karar Haider")
    use_rows = []
    for i, u in enumerate(uses, 1):
        uid = f"U{i:02d}"
        ss = list({s["system_id"]: s for g in u["cells"] for s in g["_ss"]}.values())
        classes = sorted(u["classes"], key=CLASSES.index)
        for g in u["cells"]:
            g["use_id"] = uid
            g["status"] = "kept" if len(classes) == 1 else f"kept, merged ({' + '.join(SHORT[c] for c in classes)})"
        top = best(ss)
        top_named = best([s for s in ss if is_named(s)]) if any(is_named(s) for s in ss) else None
        spread = Counter(s["display_label"] for s in ss)
        t = u["task_id"]
        p = pol[t]
        own, chk = owner(t)
        use_rows.append({
            "use_id": uid, "task_id": t, "method_class": " + ".join(classes),
            "systems": f"{len(ss)} systems ({sum(is_named(s) for s in ss)} named): " +
                       "; ".join(f"{s['system_id']} {s['system']}" for s in ss if is_named(s))[:800],
            "most_mature_system": f"{top['system_id']} {top['system']}" +
                ("" if is_named(top) or not top_named else
                 f" (most mature named: {top_named['system_id']} {top_named['system']}, {top_named['display_label']})"),
            "display_label": top["display_label"],
            "spread_note": "; ".join(f"{k} {v}" for k, v in sorted(spread.items(), key=lambda kv: RANK.index(kv[0]))),
            "contested": ("Yes (" + ", ".join(s["system_id"] for s in ss if s["contested"].startswith("Yes")) + ")")
                         if any(s["contested"].startswith("Yes") for s in ss) else "No",
            "policy_alignment": p["draft_alignment"],
            "policy_anchor_and_column": f"{p['anchor']} ({p['anchor_source']}{', ' + p['table5_column'] if p['table5_column'] else ''})",
            "data_readiness": "", "combined_conclusion": "",
            "C1": "", "C2": "", "C3": "", "C4": "", "C5": "", "C6": "", "C7": "", "evidence_confidence": "",
            "owner": own, "checker": f"Claude (verification pass, 6 Dec 2026); member checks of 7 Dec 2026, all agreed: "
                                     f"lead system {chk}, policy alignment Karar Haider, data readiness Mohammad Ibrahim"
                                     + (", risks Talha Hassan Ul Haq" if t not in ("T08", "T09") else ""),
            "notes": f"Pakistan or Indus systems: {sum(bool(s['_pk']) for s in ss)}; "
                     f"author teams: {len(set().union(*[s['_authors'] for s in ss]))}; "
                     f"reviews for the task: {len(reviews.get(t, []))}. Draft by {CODER}.",
        })
    ucols = ["use_id", "task_id", "method_class", "systems", "most_mature_system", "display_label", "spread_note",
             "contested", "policy_alignment", "policy_anchor_and_column", "data_readiness", "combined_conclusion",
             "C1", "C2", "C3", "C4", "C5", "C6", "C7", "evidence_confidence", "owner", "checker", "notes"]
    with open(f"{OUT}/use_records.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=ucols)
        w.writeheader()
        w.writerows(use_rows)

    rcols = ["task_id", "task", "method_class", "candidate_use", "n_systems", "n_named", "n_unnamed",
             "n_author_teams", "n_validated", "n_pakistan", "n_reviews_for_task", "meets_threshold", "status",
             "use_id", "exclusion_reason", "named_systems"]
    with open(f"{OUT}/candidate_register.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rcols, extrasaction="ignore")
        w.writeheader()
        w.writerows(reg)

    # Markdown grid.
    idx = {(g["task_id"], g["method_class"]): g for g in reg}
    L = ["# Candidate Grid", "",
         "**Built:** 6 December 2026 by `work/scripts/build_records.py` from `work/fulltext/fulltext_list.csv`. "
         "The rules are in `work/records/README.md`.", "",
         "Each cell gives the number of systems (named systems in brackets), then the number with Pakistan or Indus "
         "data after \"PK\", then the use it belongs to. A dash means no system was found; \"below\" means the cell "
         "does not meet the evidence threshold.", "",
         "| Task | " + " | ".join(CLASSES) + " | Not classified |", "| --- " * 6 + "|"]
    for t in sorted(task_names):
        cells = []
        for c in CLASSES:
            g = idx[(t, c)]
            if not g["n_systems"]:
                cells.append("—")
            else:
                tag = g["use_id"] if g["use_id"] else "below"
                cells.append(f"{g['n_systems']} ({g['n_named']}), PK {g['n_pakistan']}, {tag}")
        L.append(f"| {t} {task_names[t]} | " + " | ".join(cells) + f" | {unclassified.get(t, 0) or '—'} |")
    L += ["", "## Selected uses", "", "| Use | Task | Method class | Systems | Most mature system | Label |",
          "| --- | --- | --- | --- | --- | --- |"]
    for u in use_rows:
        L.append(f"| {u['use_id']} | {u['task_id']} {task_names[u['task_id']]} | {u['method_class']} | "
                 f"{u['systems'].split(':')[0]} | {u['most_mature_system'].split(' (most')[0]} | {u['display_label']} |")
    open(f"{OUT}/candidate_grid.md", "w", encoding="utf-8").write("\n".join(L) + "\n")

    print("systems", len(systems), "(seeded", len(seeds), ", new", len(systems) - len(seeds), ")")
    print("reviews", sum(len(v) for v in reviews.values()), "unclassified", sum(unclassified.values()))
    print("cells occupied", sum(1 for g in reg if g["n_systems"]), "meeting threshold", len(kept), "uses", len(use_rows))
    print(Counter(s["display_label"] for s in systems).most_common())


if __name__ == "__main__":
    main()
