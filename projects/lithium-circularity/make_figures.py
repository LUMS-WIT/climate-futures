"""Make every figure and table used in the term paper.
Run:  python3 make_figures.py      (needs matplotlib; the model itself needs nothing)
Writes PNG figures and CSV tables to outputs/.
"""
import csv
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

import lithium_model as m

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "outputs")
os.makedirs(OUT, exist_ok=True)

# Colours: one accent (blue) for LFP / what the finding is about, orange for NMC,
# greys for references. Pathways = shades of one hue (they are ordered by ambition).
BLUE, BLUE_LIGHT, ORANGE, GREY, GREY_LIGHT, INK = "#1f5fa8", "#8fb3dc", "#d4762a", "#6b6b6b", "#c9c9c9", "#222222"
PATH_SHADES = {"Current Policies": "#9ecae1", "Stated Policies": "#4292c6", "Net Zero 2050": "#08306b"}

plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": GREY, "axes.labelcolor": INK,
    "xtick.color": GREY, "ytick.color": GREY, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "axes.axisbelow": True, "text.parse_math": False, "grid.color": "#e6e6e6", "grid.linewidth": 0.8, "legend.frameon": False,
})
YRS = [y for y in m.YEARS if y >= 2025]


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=220, bbox_inches="tight")
    plt.close(fig)


def write_csv(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- Fig 1 (key figure)
lo = m.run("Stated Policies", "Low LFP", 15.0)
hi = m.run("Stated Policies", "High LFP", 15.0)
tech_hi = [100 * hi[y]["technical_kt"] / hi[y]["demand_kt"] for y in YRS]
rec_hi = [hi[y]["share_pct"] for y in YRS]
rec_lo = [lo[y]["share_pct"] for y in YRS]
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.fill_between(YRS, rec_hi, tech_hi, color=GREY_LIGHT, alpha=0.6, lw=0,
                label="Recoverable but not profitable (high-LFP future)")
ax.plot(YRS, tech_hi, color=GREY, lw=1.5, ls="--", label="Technically recoverable (high-LFP future)")
ax.plot(YRS, rec_lo, color=BLUE_LIGHT, lw=2.2, label="Recycled, low-LFP future (50% LFP)")
ax.plot(YRS, rec_hi, color=BLUE, lw=2.2, label="Recycled, high-LFP future (80% LFP)")
for series, col, dy in ((rec_lo, BLUE_LIGHT, 1.2), (rec_hi, BLUE, -2.6), (tech_hi, GREY, 1.2)):
    ax.annotate(f"{series[-1]:.0f}%", (2050, series[-1]), xytext=(4, dy), textcoords="offset points",
                color=col, fontsize=9, fontweight="bold", va="center")
ax.set_xlim(2025, 2052)
ax.set_ylim(0, 50)
ax.set_ylabel("Share of EV lithium demand (%)")
ax.set_title("A more LFP-heavy fleet leaves more recoverable lithium unrecycled",
             loc="left", fontsize=11, color=INK)
ax.legend(loc="upper left", fontsize=8.5)
ax.text(2025, -7.5, "Stated Policies pathway, lithium carbonate at $15/kg. Source: this study's model.",
        fontsize=7.5, color=GREY)
save(fig, "fig1_key_figure.png")
write_csv("fig1_key_figure.csv", ["year", "recycled_low_lfp_pct", "recycled_high_lfp_pct", "technical_high_lfp_pct"],
          [[y, round(a, 2), round(b, 2), round(c, 2)] for y, a, b, c in zip(YRS, rec_lo, rec_hi, tech_hi)])

# ---------------------------------------------------------------- Fig 2: profit vs price
prices = [p / 2 for p in range(0, 81)]          # 0 to 40 $/kg
fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.axvspan(10.5, 20, color=GREY_LIGHT, alpha=0.35, lw=0)
ax.text(15.25, 9.3, "price range used\n($10.5-20/kg)", ha="center", fontsize=8, color=GREY)
for chem, col in (("NMC", ORANGE), ("LFP", BLUE)):
    for where, ls, lab in (("us", "-", "US costs"), ("china", "--", "China costs")):
        ax.plot(prices, [m.profit(chem, p, where) for p in prices], color=col, ls=ls, lw=2, label=f"{chem}, {lab}")
ax.axhline(0, color=INK, lw=0.9)
be = m.breakeven("LFP", "us")
ax.plot([be], [0], "o", color=BLUE, ms=6)
ax.annotate(f"LFP break-even at US costs: ${be:.1f}/kg", (be, 0), xytext=(be + 0.8, -3.2), fontsize=8.5,
            color=BLUE, arrowprops=dict(arrowstyle="-", color=BLUE, lw=0.8))
ax.set_xlim(0, 40)
ax.set_ylim(-8, 12)
ax.set_xlabel("Lithium carbonate price (USD/kg)")
ax.set_ylabel("Recycling profit (USD per kWh of retired battery)")
ax.set_title("NMC recycling pays almost regardless of price; LFP depends on price and location",
             loc="left", fontsize=11, color=INK)
ax.legend(loc="lower right", fontsize=8.5, ncol=2)
save(fig, "fig2_profit_vs_price.png")
rows = []
for chem in ("NMC", "LFP"):
    rows.append([chem, round(m.breakeven(chem, "us"), 2), round(m.breakeven(chem, "china"), 2),
                 round(m.breakeven(chem), 2)] + [round(m.profit(chem, p), 2) for p in m.PRICES]
                + [round(m.viable_fraction(chem, p), 3) for p in m.PRICES])
write_csv("table1_breakeven_profit.csv",
          ["chemistry", "breakeven_us", "breakeven_china", "breakeven_blend"]
          + [f"profit_blend_{p}" for p in m.PRICES] + [f"viable_fraction_{p}" for p in m.PRICES], rows)

# ---------------------------------------------------------------- Fig 3: LFP effect vs price, by pathway
sweep = [8 + 0.5 * i for i in range(0, 37)]     # 8 to 26 $/kg
rows = []
fig, ax = plt.subplots(figsize=(7.2, 4.0))
for path, col in PATH_SHADES.items():
    eff = []
    for p in sweep:
        e, s_lo = m.outcome_path(path, 2050, p)
        eff.append(e)
        rows.append([path, p, round(s_lo, 2), round(s_lo + e, 2), round(e, 2)])
    ax.plot(sweep, eff, color=col, lw=2.2, label=path)
ax.axhline(0, color=INK, lw=0.9)
ax.axvspan(10.5, 20, color=GREY_LIGHT, alpha=0.35, lw=0)
ax.set_xlim(8, 26)
ax.set_ylim(-7, 0.5)
ax.set_xlabel("Lithium carbonate price (USD/kg)")
ax.set_ylabel("High-LFP minus low-LFP recycled share\nof 2050 lithium demand (percentage points)")
ax.set_title("The LFP penalty is negative on every pathway and shrinks as lithium prices rise",
             loc="left", fontsize=11, color=INK)
ax.legend(loc="lower right", fontsize=8.5)
save(fig, "fig3_lfp_effect_by_pathway.png")
write_csv("fig3_lfp_effect_sweep.csv", ["pathway", "price", "recycled_low_lfp_pct", "recycled_high_lfp_pct",
                                        "effect_pts"], rows)
rows = []
for y in (2040, 2050):
    for path in m.DEPLOY:
        for p in m.PRICES:
            e, s_lo = m.outcome_path(path, y, p)
            rows.append([y, path, p, round(s_lo, 1), round(s_lo + e, 1), round(e, 1)])
write_csv("table2_central_results.csv", ["year", "pathway", "price", "recycled_low_lfp_pct",
                                         "recycled_high_lfp_pct", "effect_pts"], rows)

# ---------------------------------------------------------------- Fig 4: 2050 volumes and gap
labels, recycled, gap, unrec, demand = [], [], [], [], []
rows = []
for path in m.DEPLOY:
    for lf in ("Low LFP", "High LFP"):
        r = m.run(path, lf, 15.0)[2050]
        labels.append(f"{path.replace(' 2050', '').replace(' Policies', '')}\n{lf.replace(' LFP', '')} LFP")
        recycled.append(r["secondary_kt"] / 1000)
        gap.append((r["technical_kt"] - r["secondary_kt"]) / 1000)
        demand.append(r["demand_kt"] / 1000)
        rows.append([path, lf, round(r["demand_kt"]), round(r["technical_kt"]), round(r["secondary_kt"]),
                     round(r["technical_kt"] - r["secondary_kt"]), round(r["demand_kt"] - r["secondary_kt"])])
fig, ax = plt.subplots(figsize=(7.2, 4.2))
x = list(range(len(labels)))
ax.bar(x, recycled, width=0.6, color=[BLUE_LIGHT if "Low" in l else BLUE for l in labels], label="Recycled (profitable)")
ax.bar(x, gap, width=0.6, bottom=recycled, color="white", edgecolor=GREY, hatch="////", lw=0.8,
       label="Recoverable but not profitable")
ax.scatter(x, demand, marker="_", s=500, color=INK, lw=2, label="Total EV lithium demand", zorder=3)
for i in x:
    ax.text(i, recycled[i] + gap[i] + 0.12, f"{gap[i] * 1000:.0f} kt", ha="center", fontsize=8, color=GREY)
ax.set_xticks(x)
ax.set_xticklabels(labels, fontsize=8.5)
ax.set_ylabel("Mt lithium carbonate equivalent, 2050")
ax.set_title("In 2050, 0.2-0.7 Mt of recoverable lithium goes unrecycled, more under high LFP",
             loc="left", fontsize=11, color=INK)
ax.legend(loc="upper left", fontsize=8.5)
ax.set_ylim(0, 6.6)
save(fig, "fig4_2050_volumes_gap.png")
write_csv("table3_2050_volumes_kt.csv", ["pathway", "lfp_future", "demand", "technical", "recycled",
                                         "unprofitable_gap", "primary_required"], rows)

# ---------------------------------------------------------------- Fig 5: sensitivity (tornado)
sens = m.sensitivity()
base, _ = m.outcome_path("Stated Policies", 2050, 15.0)
fig, ax = plt.subplots(figsize=(7.4, 4.8))
for i, (name, a, b, ea, eb, sa, sb) in enumerate(reversed(sens)):
    lo_v, hi_v = sorted((ea, eb))
    col = GREY if name.startswith("Climate") else BLUE
    ax.barh(i, max(hi_v - lo_v, 0.04), left=lo_v, height=0.55, color=col, alpha=0.85)
    if hi_v - lo_v >= 0.6:
        ax.text(ea, i + 0.36, a, ha="center", fontsize=7, color=GREY)
        ax.text(eb, i + 0.36, b, ha="center", fontsize=7, color=GREY)
    else:
        ax.text(max(hi_v, base) + 0.1, i, f"{a}: {ea:.1f} / {b}: {eb:.1f}", va="center", fontsize=7, color=GREY)
ax.axvline(base, color=INK, lw=1)
ax.set_yticks(range(len(sens)))
ax.set_yticklabels([s[0] for s in reversed(sens)], fontsize=8.5)
ax.set_xlim(-8, 0)
ax.set_ylim(-0.6, len(sens) - 0.2)
ax.set_xlabel(f"LFP effect on 2050 recycled share (percentage points); vertical line = reference case ({base:.1f})\n"
              "Stated Policies, $15/kg; one input changed at a time")
ax.set_title("Where recycling happens matters most; the climate pathway barely matters",
             loc="left", fontsize=11, color=INK)
ax.grid(axis="y", visible=False)
save(fig, "fig5_sensitivity.png")
write_csv("table4_sensitivity.csv", ["driver", "low_case", "high_case", "effect_low_case", "effect_high_case",
                                     "share_low_lfp_low_case", "share_low_lfp_high_case"],
          [[r[0], r[1], r[2], round(r[3], 2), round(r[4], 2), round(r[5], 2), round(r[6], 2)] for r in sens])

# ---------------------------------------------------------------- Gap-closing cost (Output 3)
write_csv("table5_gap_closing_subsidy.csv", ["price", "subsidy_usd_per_kwh", "annual_cost_2050_usd_bn"],
          [[p] + [round(v, 2) for v in m.gap_closing_cost(price=p)] for p in m.PRICES])
print("Figures and tables written to", OUT)
