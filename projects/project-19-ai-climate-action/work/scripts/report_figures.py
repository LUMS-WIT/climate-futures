"""Draw the report's figures from the records (7 December 2026; key figure 13 December, Figure 3 22 December 2026).

  figures/fig_flow.svg             Figure 1: flow of evidence from records to uses.
  figures/fig_maturity_ladder.svg  How many systems clear each bar of maturity, all systems and Pakistani ones.
  figures/fig_evidence_map.svg     The evidence and gap map: 21 tasks x 4 method classes.

Inputs: work/records/system_records.csv, cell_members.csv, candidate_register.csv and use_records.csv
(run build_records.py and fill_use_assessments.py first). Colours: the ordinal blue ramp and the categorical
blue and orange of the dataviz reference palette, checked with its validator (ordinal ramp passes; orange
passes CVD separation against every blue step; orange is below 3:1 on white, so every orange mark carries a
printed value or sits beside a legend).
"""
import csv, math, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
from matplotlib.patches import Circle, Arc
from matplotlib.lines import Line2D

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
REC = os.path.join(ROOT, "work", "records")
OUT = os.path.join(ROOT, "figures")

INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
BLUE, ORANGE = "#257de0", "#f47230"
RAMP = {"Operational, validated": "#0e3d7e", "Validated (independent)": "#1b64be",
        "Validated (developer)": "#338ced", "Other": "#84b9f3"}  # ordinal, dark = most mature
RANK = ["Operational, validated", "Validated (independent)", "Validated (developer)", "Deployed, unvalidated",
        "Research", "Unknown"]
CLASSES = ["Classical ML", "Discriminative DL", "Generative DL", "Foundation model or LLM"]
CLASS_LABEL = ["Classical\nML", "Discriminative\ndeep learning", "Generative\ndeep learning",
               "Foundation models\nor LLMs"]

plt.rcParams.update({"font.family": "Liberation Sans", "font.size": 8, "svg.fonttype": "none",
                     "text.color": INK, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2})


def read(name):
    with open(os.path.join(REC, name), encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def is_pk(s):
    return any(v.strip().lower().startswith(("pakistan", "indus", "regional")) for v in s["pakistan_data"].split("; "))


def ladder(systems):
    stages = [
        ("All systems", lambda s: True),
        ("Any reported evaluation\n(V0, V1 or V2)", lambda s: s["validation_level"] in ("V0", "V1", "V2")),
        ("Validated against independent\nreference data (V1 or V2)", lambda s: s["validation_level"] in ("V1", "V2")),
        ("Compared with an established\nnon-AI method", lambda s: s["performance_code"] != "Unknown"),
        ("Better than that\nnon-AI method", lambda s: s["performance_code"] == "Better"),
        ("Validated by a team that\ndid not build it (V2)", lambda s: s["validation_level"] == "V2"),
        ("Operational and validated", lambda s: s["display_label"] == "Operational, validated"),
    ]
    pk = [s for s in systems if is_pk(s)]
    rows = [(name, sum(map(f, systems)), sum(map(f, pk))) for name, f in stages]

    fig, ax = plt.subplots(figsize=(6.7, 3.9))
    n = len(rows)
    h = 0.32  # bar thickness in row units; two bars and a gap per row
    for i, (name, a, p) in enumerate(rows):
        y = n - 1 - i
        for val, off, col in ((a, h / 2 + 0.02, BLUE), (p, -h / 2 - 0.02, ORANGE)):
            if val > 0:
                ax.barh(y + off, val, height=h, left=0.8, color=col, edgecolor="none")
                ax.text(val * 1.12 + 0.8, y + off, f"{val:,}", va="center", ha="left", fontsize=7.5, color=INK)
            else:
                ax.text(0.95, y + off, "0 (no system)", va="center", ha="left", fontsize=7.5, color=INK,
                        fontweight="bold")
    ax.set_xscale("log")
    ax.set_xlim(0.8, 6000)
    ax.set_ylim(-0.7, n - 0.3)
    ax.set_yticks(range(n))
    ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=7.5, color=INK)
    ax.set_xticks([1, 10, 100, 1000])
    ax.set_xticklabels(["1", "10", "100", "1,000"])
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.tick_params(axis="x", which="both", length=0, labelsize=7.5)
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.set_xlabel("Number of systems (logarithmic scale)", fontsize=7.5)
    # Selective annotation: the one Pakistani deployment.
    ax.text(20, -h / 2 - 0.02, "(MAZU at PMD is deployed, but its accuracy is unpublished)", fontsize=7,
            color=INK2, va="center")
    handles = [Line2D([0], [0], marker="s", linestyle="", markersize=7, color=c) for c in (BLUE, ORANGE)]
    ax.legend(handles, [f"All systems ({rows[0][1]:,})", f"Systems with Pakistani or Indus-basin data ({rows[0][2]:,})"],
              loc="lower center", bbox_to_anchor=(0.42, 1.0), ncol=2, frameon=False, fontsize=7.5,
              handletextpad=0.4, columnspacing=1.6)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "fig_maturity_ladder.svg"))
    plt.close(fig)
    return rows


def evidence_map(systems):
    sysd = {s["system_id"]: s for s in systems}
    members = read("cell_members.csv")
    reg = {(r["task_id"], r["method_class"]): r for r in read("candidate_register.csv")}
    tasks = sorted({t for t, _ in reg})
    task_name = {r["task_id"]: r["task"] for r in reg.values()}
    short = {"T13": "Climate policy text", "T12": "Integrated assessment (IAMs)",
             "T10": "Emissions and methane (MRV)", "T08": "Building and industrial efficiency",
             "T18": "Agriculture", "T17": "Glacial lakes and GLOFs", "T15": "Drought and water resources",
             "T14": "Flood forecasting and mapping", "T20": "Urban risk and exposure mapping",
             "T07": "Grid and demand management", "T09": "Transport and traffic",
             "T02": "Sub-seasonal to seasonal", "T03": "Climate simulation and emulation",
             "T05": "Extremes and attribution", "T01": "Medium-range weather", "T16": "Heat and health warning",
             "T06": "Solar and wind forecasting", "T11": "Forest and land-use monitoring",
             "T19": "Air quality", "T21": "Disaster damage assessment", "T04": "Downscaling and bias correction"}
    top, npk = {}, {}
    for m in members:
        k = (m["task_id"], m["method_class"])
        lab = sysd[m["system_id"]]["display_label"]
        if k not in top or RANK.index(lab) < RANK.index(top[k]):
            top[k] = lab
        npk[k] = npk.get(k, 0) + (m["pakistan"] == "Yes")
    lead = {"T01": "ECMWF AIFS", "T02": "Swiss drought platform", "T10": "SRON methane detection",
            "T14": "Google flood model\n(evaluation contested)", "T03": "ClimaX", "T07": "Foundation-model benchmark",
            "T09": "Foundation-model benchmark"}

    nmax = max(int(r["n_systems"]) for r in reg.values())
    # Layout in inches on one axes with equal aspect, so circles stay round and every gap is set by hand.
    W, H = 6.7, 9.1
    RS, CS = 0.335, 0.78             # row and column spacing
    X0, Y0 = 2.55, H - 0.80          # centre of the first cell
    RMAX = 0.165                     # radius of the largest cell
    rad = lambda n: max(RMAX * math.sqrt(n / nmax), 0.028)
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.set_aspect("equal")
    ax.axis("off")
    yy = {t: Y0 - i * RS for i, t in enumerate(tasks)}
    xx = [X0 + j * CS for j in range(4)]
    for j, c in enumerate(CLASS_LABEL):
        ax.text(xx[j], Y0 + 0.42, c, ha="center", va="center", fontsize=6.9, color=INK, linespacing=1.1)
    ax.text(xx[3] + 0.5, Y0 + 0.42, "Operational or independently\nvalidated system", ha="left", va="center",
            fontsize=6.6, color=INK2, linespacing=1.1)
    ax.plot([0.12, W - 0.05], [Y0 + 0.2, Y0 + 0.2], color=AXIS, lw=0.6)
    domains = [("Climate science", "T01", "T05"), ("Mitigation", "T06", "T13"), ("Adaptation", "T14", "T21")]
    for name, a, b in domains:
        top_y, bot_y = yy[a] + RS / 2, yy[b] - RS / 2
        ax.plot([0.12, W - 0.05], [bot_y, bot_y], color=AXIS if b != "T21" else AXIS, lw=0.6)
        ax.text(0.2, (top_y + bot_y) / 2, name, rotation=90, ha="center", va="center", fontsize=7.4, color=INK2)
    for t in tasks:
        y = yy[t]
        ax.text(X0 - 0.3, y, f"{short.get(t, task_name[t])}", ha="right", va="center", fontsize=7.1, color=INK)
        ax.text(0.42, y, t, ha="left", va="center", fontsize=6.6, color=INK2)
        if t in lead:
            ax.text(xx[3] + 0.5, y, lead[t], ha="left", va="center", fontsize=6.6, color=INK2, linespacing=1.05)
        for j, c in enumerate(CLASSES):
            g = reg[(t, c)]
            n, x = int(g["n_systems"]), xx[j]
            if n == 0:
                ax.text(x, y, "–", ha="center", va="center", fontsize=7, color=AXIS)
                continue
            r = rad(n)
            if g["meets_threshold"] != "Yes":
                ax.add_patch(Circle((x, y), r, facecolor="white", edgecolor="#8a8a8a", lw=0.7))
                continue
            ax.add_patch(Circle((x, y), r, facecolor=RAMP.get(top[(t, c)], RAMP["Other"]), edgecolor="white", lw=0.9))
            share = npk.get((t, c), 0) / n
            ra = r + 0.028  # ring just outside the circle: grey track, orange arc = Pakistani share
            ax.add_patch(Arc((x, y), 2 * ra, 2 * ra, color=GRID, lw=1.3))
            if share:
                ax.add_patch(Arc((x, y), 2 * ra, 2 * ra, theta1=90 - 360 * share, theta2=90, color=ORANGE, lw=1.5))
            ax.text(x + ra + 0.04, y, g["use_id"], ha="left", va="center", fontsize=5.6, color=INK2)

    # Legend below the grid, in three groups, on the same scale as the map.
    ly = yy["T21"] - RS / 2 - 0.3
    ax.text(0.15, ly, "Most mature system in the cell", fontsize=7, color=INK, va="center")
    items = [("Operational, validated", "Operational, validated"), ("Validated by another team", "Validated (independent)"),
             ("Validated by its developers", "Validated (developer)"), ("Research or not known", "Other")]
    for i, (txt, k) in enumerate(items):
        y = ly - 0.24 - i * 0.2
        ax.add_patch(Circle((0.25, y), 0.06, facecolor=RAMP[k], edgecolor="none"))
        ax.text(0.38, y, txt, fontsize=6.8, va="center", color=INK)
    ax.text(2.45, ly, "Number of systems (area)", fontsize=7, color=INK, va="center")
    for i, v in enumerate((5, 25, 100)):
        x = 2.6 + i * 0.55
        ax.add_patch(Circle((x, ly - 0.5), rad(v), facecolor="#cfcfcf", edgecolor="none"))
        ax.text(x, ly - 0.83, str(v), fontsize=6.8, ha="center", va="center", color=INK)
    ax.text(4.25, ly, "Other marks", fontsize=7, color=INK, va="center")
    ax.add_patch(Circle((4.35, ly - 0.30), 0.055, facecolor=RAMP["Validated (developer)"], edgecolor="none"))
    ax.add_patch(Arc((4.35, ly - 0.30), 0.17, 0.17, color=GRID, lw=1.3))
    ax.add_patch(Arc((4.35, ly - 0.30), 0.17, 0.17, theta1=90 - 360 * 0.6, theta2=90, color=ORANGE, lw=1.5))
    marks = [(None, "Orange arc: share of the cell's systems\nthat use Pakistani or Indus-basin data"),
             (Circle((4.35, ly - 0.58), 0.05, facecolor="white", edgecolor="#8a8a8a", lw=0.7), "Below the evidence threshold"),
             (None, "No system found: a gap"), (None, "U01–U40: the use of the cell")]
    for i, (patch, txt) in enumerate(marks):
        y = ly - 0.30 if i == 0 else ly - 0.38 - i * 0.2
        if patch is not None:
            ax.add_patch(patch)
        elif i == 0:
            pass
        elif i == 2:
            ax.text(4.35, y, "–", fontsize=7, ha="center", va="center", color=AXIS)
        else:
            ax.text(4.35, y, "U", fontsize=5.6, ha="center", va="center", color=INK2)
        ax.text(4.48, y, txt, fontsize=6.8, va="center", color=INK, linespacing=1.1)
    fig.savefig(os.path.join(OUT, "fig_evidence_map.svg"))
    plt.close(fig)


def flow_diagram():
    """Figure 1: flow of evidence from records to uses (numbers from the screening and full-text records)."""
    from matplotlib.patches import FancyBboxPatch
    W, H = 6.7, 7.6
    fig = plt.figure(figsize=(W, H))
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")
    FILL, EDGE = "#f3f6fa", AXIS

    def box(x, y, w, h, title, body="", fill=FILL):
        ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0,rounding_size=0.05",
                                    facecolor=fill, edgecolor=EDGE, lw=0.7))
        ax.text(x + 0.1, y - 0.1, title, fontsize=7.6, va="top", ha="left", color=INK, fontweight="bold")
        if body:
            ax.text(x + 0.1, y - 0.3, body, fontsize=6.9, va="top", ha="left", color=INK, linespacing=1.3)

    def arrow(x0, y0, x1, y1):
        ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#8a8a8a", lw=0.8, mutation_scale=7, shrinkA=0, shrinkB=0))

    MX, MW = 0.75, 3.05        # main column
    SX, SW = 4.1, 2.45         # side column
    rows = [  # (top y, height, title, body, side title, side body, side height)
        (7.45, 0.62, "Records identified in OpenAlex (27 Nov 2026)",
         "Strand 1, global: 2,100; strand 2, Pakistan: 1,333", "Sources collected by hand: 115",
         "Developers' papers, critiques and\npolicy documents", 0.62),
        (6.55, 0.42, "Duplicates removed: 281", "", None, None, 0),
        (5.88, 0.42, "Titles and abstracts screened: 3,152", "", "Excluded: 715",
         "Off-task 260; no original results 205;\nduplicate study 111; no AI 87;\nno Pakistan data 27; not English 25", 0.8),
        (4.92, 0.62, "Full texts sought: 2,437",
         "Read in full 822; abstract only 1,024; title only 591", "Excluded: 49",
         "No original results 15; no Pakistan data 14;\noff-task 10; not English 4; duplicate 3; no AI 3", 0.62),
        (4.02, 0.62, "Papers included: 2,388", "21 reviews and 2,367 papers on systems", None, None, 0),
        (3.12, 0.62, "System records: 2,390",
         "39 coded by hand from collected sources + 2,351 from\npapers (papers on the same named system merged)",
         None, None, 0),
        (2.22, 0.42, "Placed in the grid of 21 tasks \u00d7 4 method classes", "", "No method class: 160 placements", "", 0.42),
        (1.55, 0.42, "Cells occupied: 74 of 84 \u2192 kept: 60", "", "Below the evidence threshold: 14", "", 0.42),
        (0.88, 0.62, "Uses: 40 (kept cells merged within tasks)",
         "36 conditional candidates; 4 aligned but data-blocked", None, None, 0),
    ]
    for i, (y, h, ttl, body, st, sb, sh) in enumerate(rows):
        box(MX, y, MW, h, ttl, body, fill="#e8f0fb" if i == len(rows) - 1 else FILL)
        if st:
            box(SX, y if i else y, SW, sh, st, sb or "", fill="#ffffff")
            if i:  # exclusion arrows go right
                arrow(MX + MW, y - 0.21, SX, y - 0.21)
        if i + 1 < len(rows):
            arrow(MX + MW / 2, y - h, MX + MW / 2, rows[i + 1][0])
    # Hand-collected sources join at the system records.
    RX = SX + SW + 0.06  # route outside the side column
    ax.plot([SX + SW, RX, RX, SX - 0.15], [7.45 - 0.31, 7.45 - 0.31, 3.12 - 0.31, 3.12 - 0.31], color="#8a8a8a", lw=0.8)
    arrow(SX - 0.15, 3.12 - 0.31, MX + MW, 3.12 - 0.31)
    for name, y0, y1 in (("Identification", 7.45, 6.13), ("Screening", 5.88, 3.40), ("Synthesis", 3.12, 0.26)):
        ax.plot([0.42, 0.42], [y0, y1], color=AXIS, lw=0.8)
        ax.text(0.28, (y0 + y1) / 2, name, rotation=90, ha="center", va="center", fontsize=7.4, color=INK2)
    fig.savefig(os.path.join(OUT, "fig_flow.svg"))
    plt.close(fig)



def key_figure(systems):
    """Key figure of the term paper: (a) maturity falls to zero for Pakistan; (b) every task fits policy, none has data."""
    from collections import Counter
    pk = [s for s in systems if is_pk(s)]
    stages = [("All AI systems", lambda s: True),
              ("Validated against\nreference data", lambda s: s["validation_level"] in ("V1", "V2")),
              ("Validated by a team\nthat did not build it", lambda s: s["validation_level"] == "V2"),
              ("Operational and\nvalidated", lambda s: s["display_label"] == "Operational, validated")]
    rows = [(n, sum(map(f, systems)), sum(map(f, pk))) for n, f in stages]
    pol = Counter(r["draft_alignment"] for r in read("policy_alignment_by_task.csv"))
    dat = Counter(r["data_readiness"] for r in read("data_readiness_by_task.csv"))

    fig = plt.figure(figsize=(6.7, 3.0))
    ax = fig.add_axes([0.2, 0.2, 0.33, 0.62])
    h, n = 0.34, len(rows)
    for i, (name, a, p) in enumerate(rows):
        y = n - 1 - i
        for val, off, col in ((a, h / 2 + 0.02, BLUE), (p, -h / 2 - 0.02, ORANGE)):
            if val > 0:
                ax.barh(y + off, val, height=h, left=0.8, color=col, edgecolor="none")
            ax.text(max(val, 0.8) * 1.15 + (0.15 if val == 0 else 0.8), y + off,
                    "0 (no system)" if val == 0 else f"{val:,}", va="center",
                    ha="left", fontsize=7.5, color=INK, fontweight="bold" if val == 0 else "normal")
    ax.set_xscale("log"); ax.set_xlim(0.8, 9000); ax.set_ylim(-0.6, n - 0.4)
    ax.set_yticks(range(n)); ax.set_yticklabels([r[0] for r in reversed(rows)], fontsize=7.5, color=INK)
    ax.set_xticks([1, 10, 100, 1000]); ax.set_xticklabels(["1", "10", "100", "1,000"])
    ax.xaxis.set_minor_locator(matplotlib.ticker.NullLocator())
    ax.xaxis.grid(True, color=GRID, linewidth=0.6); ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0, pad=5); ax.tick_params(axis="x", length=0, labelsize=7)
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_color(AXIS)
    ax.set_xlabel("Systems (logarithmic scale)", fontsize=7)
    fig.text(0.015, 0.95, "a  Much AI, little of it proven", fontsize=8.5, fontweight="bold", color=INK)
    handles = [Line2D([0], [0], marker="s", linestyle="", markersize=6, color=c) for c in (BLUE, ORANGE)]
    fig.legend(handles, [f"All systems ({rows[0][1]:,})", f"With Pakistani or Indus data ({rows[0][2]:,})"],
               loc="lower left", bbox_to_anchor=(0.015, 0.0), ncol=2, frameon=False, fontsize=7,
               handletextpad=0.3, columnspacing=1.2)

    bx = fig.add_axes([0.64, 0.2, 0.34, 0.62]); bx.axis("off"); bx.set_xlim(0, 21); bx.set_ylim(-0.6, 1.9)
    fig.text(0.6, 0.95, "b  Policy fits; data do not (21 tasks)", fontsize=8.5, fontweight="bold", color=INK)
    bars = [(1.2, "Fits NDC 3.0 or the NAP", [(pol["Explicit"], "explicit", RAMP["Validated (independent)"], "white"),
                                             (pol["Broad"], "broad", RAMP["Other"], INK)]),
            (0.0, "Has sufficient data in Pakistan", [(dat["Conditional"], "conditional", RAMP["Other"], INK),
                                                     (dat["Unknown"], "@", "#d4d4d4", INK)])]
    for y, title, segs in bars:
        bx.text(0, y + 0.42, title, fontsize=7.5, color=INK, va="bottom")
        x = 0
        for k, lab, col, tc in segs:
            bx.barh(y, k, left=x, height=0.55, color=col, edgecolor="white", linewidth=1)
            if lab == "@":
                bx.text(x + k / 2, y, f"{k}", va="center", ha="center", fontsize=7.5, color=tc)
            elif lab:
                bx.text(x + 0.4, y, f"{k} {lab}", va="center", fontsize=7.5, color=tc)
            x += k
    bx.text(0, -0.55, f"Sufficient: {dat.get('Sufficient', 0)} of 21.  Grey: no data source found ({dat['Unknown']}).",
            fontsize=7, color=INK, fontweight="bold")
    fig.savefig(os.path.join(OUT, "fig_key.svg"))
    plt.close(fig)


def modelling_chain():
    """Figure 3 of the term paper: where AI enters the climate modelling chain (RQ5), from Section 5."""
    from matplotlib.patches import FancyBboxPatch
    OPER, RES, NONE = RAMP["Operational, validated"], RAMP["Validated (developer)"], "#9a9a9a"
    fig = plt.figure(figsize=(6.7, 3.35))
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 6.7); ax.set_ylim(0, 3.35); ax.axis("off")
    stages = [("Scenarios", "SSP \u00d7 RCP"), ("Integrated\nassessment models", "emissions pathways"),
              ("Climate models", "FaIR, MAGICC,\nEarth system models"),
              ("Regional climate\ninformation", "downscaling,\nemulation"),
              ("Impacts and\nadaptation", "floods, crops,\nheat, water")]
    ai = [("Weather branch", "AI forecasts such as\nAIFS run daily, but\noutside this chain", OPER, False),
          ("Interface 3", "ML-IAM emulates IAMs;\nno foundation model\nis an IAM input", RES, False),
          ("Interface 1", "ACE2, NeuralGCM;\nClimaX lost to linear\npattern scaling", RES, False),
          ("Interface 2", "GCMagicc, diffusion\nemulators; never\ntested on the Indus", RES, True),
          ("Impact models", "Pakistani ML models,\nvalidated by their\ndevelopers only", RES, False)]
    bw, gap, x0, y0, bh = 1.18, 0.135, 0.08, 1.72, 0.78
    for i, (name, sub) in enumerate(stages):
        x = x0 + i * (bw + gap)
        ax.add_patch(FancyBboxPatch((x, y0), bw, bh, boxstyle="round,pad=0,rounding_size=0.04",
                                    facecolor="#f4f4f4", edgecolor=AXIS, lw=0.8))
        ax.text(x + bw / 2, y0 + bh - 0.22, name, ha="center", va="center", fontsize=7.2, fontweight="bold",
                linespacing=1.0)
        ax.text(x + bw / 2, y0 + 0.19, sub, ha="center", va="center", fontsize=6.3, color=INK2, linespacing=1.0)
        if i < len(stages) - 1:
            ax.annotate("", xy=(x + bw + gap - 0.01, y0 + bh / 2), xytext=(x + bw + 0.01, y0 + bh / 2),
                        arrowprops=dict(arrowstyle="-|>", color="#8a8a8a", lw=0.9, mutation_scale=7))
        title, text, col, best = ai[i]
        if i > 0:
            ax.annotate("", xy=(x + bw / 2, y0 - 0.01), xytext=(x + bw / 2, 1.38),
                        arrowprops=dict(arrowstyle="-|>", color=col, lw=1.0, mutation_scale=7))
        ax.add_patch(FancyBboxPatch((x + 0.03, 0.52), bw - 0.06, 0.86, boxstyle="round,pad=0,rounding_size=0.04",
                                    facecolor="white", edgecolor=col, lw=2.0 if best else 1.0))
        ax.text(x + bw / 2, 1.22, title, ha="center", va="center", fontsize=6.9, fontweight="bold", color=col)
        ax.text(x + bw / 2, 0.86, text, ha="center", va="center", fontsize=6.2, color=INK, linespacing=1.05)
        if best:
            ax.text(x + bw / 2, 0.42, "closest route for Pakistan", ha="center", va="center", fontsize=6.3,
                    color=col, fontweight="bold")
    # Feedback loop from impacts to IAMs: called for, not closed by any foundation model.
    xs = x0 + 4 * (bw + gap) + bw / 2; xi = x0 + 1 * (bw + gap) + bw / 2; yt = 2.88
    ax.plot([xs, xs, xi], [y0 + bh + 0.02, yt, yt], color=NONE, lw=1.0, ls=(0, (3, 2)))
    ax.annotate("", xy=(xi, y0 + bh + 0.02), xytext=(xi, yt),
                arrowprops=dict(arrowstyle="-|>", color=NONE, lw=1.0, ls=(0, (3, 2)), mutation_scale=7))
    ax.text((xs + xi) / 2, yt + 0.13, "Impacts and adaptation should return to the IAMs: no foundation model does this",
            ha="center", va="center", fontsize=6.6, color=INK)
    handles = [Line2D([0], [0], color=c, lw=l, ls=ls) for c, l, ls in
               ((OPER, 1.5, "-"), (RES, 1.5, "-"), (NONE, 1.2, (0, (3, 2))))]
    ax.legend(handles, ["AI operational", "AI in research only", "No AI link yet"], loc="lower center",
              bbox_to_anchor=(0.5, -0.01), ncol=3, frameon=False, fontsize=6.6, handlelength=2.2,
              columnspacing=1.8)
    fig.savefig(os.path.join(OUT, "fig_chain.svg"))
    plt.close(fig)


def main():
    os.makedirs(OUT, exist_ok=True)
    systems = read("system_records.csv")
    key_figure(systems)
    for name, a, p in ladder(systems):
        print(f"{name.replace(chr(10), ' '):60s} {a:5d} {p:4d}")
    evidence_map(systems)
    flow_diagram()
    modelling_chain()
    print("wrote figures/fig_flow.svg, fig_maturity_ladder.svg and fig_evidence_map.svg")


if __name__ == "__main__":
    main()
