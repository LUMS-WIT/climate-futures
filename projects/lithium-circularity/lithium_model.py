"""
Lithium circularity under the NMC -> LFP battery chemistry shift
Simple model, standard library only (runs on any online Python compiler).

Question: how does a higher LFP share change the economic viability of lithium
recycling and the share of EV lithium demand that can be met by recycled lithium?

Chain:  new battery GWh  ->  LFP / NMC split  ->  batteries retire after ~12 yr
        ->  recycling profit per kWh  ->  share of plants that profit
        ->  recycled (secondary) lithium  vs  lithium demand

Every input has its source next to it. "ASSUMPTION" = no published value used.
"""
import math

# =====================================================================
# 1. INPUTS
# =====================================================================

# --- 1a. EV battery deployment, GWh per year (linear between years) ---
# 2014-2019: ASSUMPTION, straight-line ramp from zero (2014) to the IEA 2020 value.
#   (Affects only retirements around 2026-2032.)
# 2020: IEA (2021) Net Zero by 2050 roadmap, 0.16 TWh
# 2021: IEA (2022) Global Supply Chains of EV Batteries, ~340 GWh
# 2022: IEA GEVO 2024: 2023 = 750 GWh, +40% on 2022 -> ~540 GWh
# 2023: IEA GEVO 2024, >750 GWh;  2024: IEA GEVO 2025, >950 GWh
# 2025: IEA GEVO 2026, 1.2 TWh
# 2030, 2035: IEA GEVO 2026: ~3 TWh (CPS, STEPS) in 2030; ~4 / ~5 / ~9 TWh in 2035
# 2030 Net Zero: IEA (2024) Batteries and Secure Energy Transitions, ~5,500 GWh
# 2050 Net Zero: IEA (2024) Batteries and Secure Energy Transitions, ~11,000 GWh
# 2050 Current / Stated: ASSUMPTION (IEA publishes none). Check: the retirements
#   they produce in 2050 match IEA (2024) EV Battery Supply Chain Sustainability
#   end-of-life feedstock (5.5 TWh STEPS, >9 TWh NZE) - see section 5.
DEPLOY = {
    "Current Policies": {2014: 0, 2020: 160, 2021: 340, 2022: 540,
                         2023: 750, 2024: 950, 2025: 1150, 2030: 3000, 2035: 4000, 2050: 6000},
    "Stated Policies":  {2014: 0, 2020: 160, 2021: 340, 2022: 540,
                         2023: 750, 2024: 950, 2025: 1150, 2030: 3000, 2035: 4800, 2050: 8000},
    "Net Zero 2050":    {2014: 0, 2020: 160, 2021: 340, 2022: 540,
                         2023: 750, 2024: 950, 2025: 1150, 2030: 5500, 2035: 9000, 2050: 11000},
}

# --- 1b. LFP share of new EV batteries ---
# 2020: IEA GCMO 2026, 15%;  2021: IEA (2022) Global Supply Chains, 25%
# 2022: IEA GEVO 2023, "just under 30%";  2023: ICCT (Li et al. 2024), 41%
# 2024: IEA GEVO 2026, "nearly 50%";  2025: IEA GEVO 2026, "over 55%"
# 2015-2019: ASSUMPTION, held at the 2020 level.
# Future, LOW path: ASSUMPTION - LFP plateaus at 50% (NMC keeps premium and
#   Western markets; cf. ICCT baseline 2030: 25% LFP in NMC-leaning, 70% in
#   LFP-leaning markets).
# Future, HIGH path: ICCT High-LFP scenario (85% / 45% regional, constant after
#   2030) and Xu et al. (2020) LFP scenario (60% to 2050) -> 70% in 2035, 80% in 2050.
LFP_SHARE = {
    "Low LFP":  {2014: 0.15, 2020: 0.15, 2021: 0.25, 2022: 0.29, 2023: 0.41,
                 2024: 0.50, 2025: 0.55, 2035: 0.50, 2050: 0.50},
    "High LFP": {2014: 0.15, 2020: 0.15, 2021: 0.25, 2022: 0.29, 2023: 0.41,
                 2024: 0.50, 2025: 0.55, 2035: 0.70, 2050: 0.80},
}

# --- 1c. Lithium content (for tonnes of lithium) ---
# ICCT (Li, Bieker & Sen, 2024): 0.08 kg Li/kWh LFP, 0.09-0.10 kg Li/kWh NMC.
# 1 kg Li = 5.32 kg lithium carbonate equivalent (LCE).
LCE_PER_KWH = {"NMC": 0.095 * 5.32, "LFP": 0.08 * 5.32}   # 0.505 and 0.426 kg LCE/kWh

# --- 1d. Recycling system ---
RECOVERY = 0.90    # Li recovered by hydrometallurgy. EU Reg. 2023/1542 target 80% by 2031;
                   # CRU (2025) says new plants should exceed 94%.
COLLECTION = 0.70  # ASSUMPTION within Kresse et al. (2025): EU 90%, non-EU worst case 50%.
LIFE_MEAN = 12.0   # years. Kresse et al. (2025) ~10-11 yr today, rising;
                   # IEA GEVO 2026: ~15-yr lag from sales to end-of-life volumes.
LIFE_SD = 2.5      # ASSUMPTION (spread of retirement ages).

# --- 1e. Recycling economics, calibrated to IEA (2024) Recycling of Critical
#         Minerals, Fig. 3.2 and 3.3, pp. 121-122 (US, hydrometallurgy) ---
# Values read off the charts (about +/-0.5 USD/kWh):
#   Recovered lithium value at Aug-2024 prices: NMC811 ~6.5, LFP ~5.3 USD/kWh
#   Other metals (Ni, Co, Cu, Al) at Aug-2024:  NMC811 ~16.5, LFP ~5.7 USD/kWh
#   Gross profit, Aug 2024 / 2022-23 avg / 2015-24 avg:
#       NMC811: +2 / +15 / +5.4      LFP: -2.7 / +3.3 / -1
#   Recycling cost US vs China: NMC811 ~21 vs ~16.5, LFP ~13.5 vs ~8.5
# Model: profit = KEEP x (lithium value + other metal value) - FIXED_COST
#   KEEP = share of metal value the recycler keeps after buying the black mass.
#   (1 - KEEP) = the share paid for the black mass (feedstock), implied by the IEA data.
P_AUG2024 = 10.0  # USD/kg lithium carbonate, Aug 2024: SMM battery-grade index ~74,500 CNY/t
                  # (~$10/kg), https://news.metal.com/newscontent/102932169
ECON = {
    #        Li value per USD/kg   other metals  keep share  fixed cost US  fixed cost China
    "NMC": {"li_k": 6.5 / P_AUG2024, "other": 16.5, "keep": 0.406, "cost_us": 7.34, "cost_cn": 2.84},
    "LFP": {"li_k": 5.3 / P_AUG2024, "other": 5.7,  "keep": 0.308, "cost_us": 6.08, "cost_cn": 1.08},
}
# keep and cost_us are solved from the Aug-2024 and 2022-23 IEA points;
# the 2015-24 point is used as a check. cost_cn = cost_us minus the US-China
# cost gap in Fig. 3.2 (4.5 NMC, 5.0 LFP).
CHINA_SHARE = 0.5  # ASSUMPTION: share of recycling done at China-type cost.
                   # Conservative: China holds ~70% of global recycling capacity (IEA 2024c).
SIGMA = 2.0        # USD/kWh spread of profit across plants. ASSUMPTION
                   # (Lander et al. 2021 find -21 to +22 USD/kWh across plants).

# --- 1f. Lithium price cases, USD/kg lithium carbonate ---
# 10.5: 2025 average, BMI/Fitch via Northern Miner (28 Aug 2026)
# 20.0: BMI/Fitch 2026 forecast ($20,100/t), via Northern Miner
# 15.0: ASSUMPTION, middle; top of CRU (2025) recycler incentive range $11-15/kg
PRICES = [10.5, 15.0, 20.0]

# =====================================================================
# 2. MODEL FUNCTIONS
# =====================================================================
YEARS = list(range(2014, 2051))


def interp(table, year):
    """Linear interpolation between the anchor years of a {year: value} table."""
    ys = sorted(table)
    if year <= ys[0]:
        return table[ys[0]]
    if year >= ys[-1]:
        return table[ys[-1]]
    for a, b in zip(ys, ys[1:]):
        if a <= year <= b:
            return table[a] + (year - a) / (b - a) * (table[b] - table[a])


def normal_cdf(x):
    return 0.5 * (1 + math.erf(x / math.sqrt(2)))


def lifetime_weights():
    """Share of batteries retiring at each age (normal distribution, ages 4-26)."""
    raw = {age: math.exp(-0.5 * ((age - LIFE_MEAN) / LIFE_SD) ** 2) for age in range(4, 27)}
    total = sum(raw.values())
    return {age: w / total for age, w in raw.items()}


def profit(chem, price, where="blend"):
    """Recycling profit, USD per kWh of retired battery."""
    e = ECON[chem]
    cost = {"us": e["cost_us"], "china": e["cost_cn"],
            "blend": CHINA_SHARE * e["cost_cn"] + (1 - CHINA_SHARE) * e["cost_us"]}[where]
    return e["keep"] * (e["li_k"] * price + e["other"]) - cost


def breakeven(chem, where="blend"):
    """Lithium price (USD/kg) at which profit = 0."""
    e = ECON[chem]
    cost = {"us": e["cost_us"], "china": e["cost_cn"],
            "blend": CHINA_SHARE * e["cost_cn"] + (1 - CHINA_SHARE) * e["cost_us"]}[where]
    p = (cost / e["keep"] - e["other"]) / e["li_k"]
    return max(p, 0.0)


def viable_fraction(chem, price):
    """Share of recycling plants that make a profit (plant costs vary, SD = SIGMA)."""
    return normal_cdf(profit(chem, price) / SIGMA)


def run(pathway, lfp_path, price):
    """Returns {year: results} for one scenario."""
    w = lifetime_weights()
    new = {y: interp(DEPLOY[pathway], y) for y in YEARS}
    share = {y: interp(LFP_SHARE[lfp_path], y) for y in YEARS}
    evf = {c: viable_fraction(c, price) for c in ("NMC", "LFP")}
    out = {}
    for y in YEARS:
        eol = {"NMC": 0.0, "LFP": 0.0}                  # GWh retiring this year
        for age, wt in w.items():
            if y - age in new:
                eol["LFP"] += wt * new[y - age] * share[y - age]
                eol["NMC"] += wt * new[y - age] * (1 - share[y - age])
        demand = new[y] * (share[y] * LCE_PER_KWH["LFP"] + (1 - share[y]) * LCE_PER_KWH["NMC"])
        technical = sum(eol[c] * LCE_PER_KWH[c] * RECOVERY * COLLECTION for c in eol)
        secondary = sum(eol[c] * LCE_PER_KWH[c] * RECOVERY * COLLECTION * evf[c] for c in eol)
        out[y] = {"eol_gwh": eol["NMC"] + eol["LFP"],
                  "lfp_share_eol": eol["LFP"] / max(eol["NMC"] + eol["LFP"], 1e-9),
                  "demand_kt": demand,            # GWh x kg/kWh = kt LCE
                  "technical_kt": technical,      # if every plant recycled
                  "secondary_kt": secondary,      # only profitable plants
                  "share_pct": 100 * secondary / demand if demand > 0 else 0.0}
    return out


# =====================================================================
# 6. SENSITIVITY: change one input at a time (Stated Policies, $15, 2050)
# =====================================================================
def sensitivity(year=2050, path="Stated Policies", price=15.0):
    """Returns rows: (driver, low case, high case, effect_low, effect_high,
    share_low, share_high) where effect = high-LFP minus low-LFP (pts) and
    share = recycled share of demand in the low-LFP future (%)."""
    g = globals()

    def outcome(p=price):
        lo = run(path, "Low LFP", p)[year]["share_pct"]
        hi = run(path, "High LFP", p)[year]["share_pct"]
        return hi - lo, lo

    def with_(changes, p=price):
        saved = {k: g[k] for k in changes}
        g.update(changes)
        try:
            return outcome(p)
        finally:
            g.update(saved)

    def lfp_end(x):
        t = {k: dict(v) for k, v in LFP_SHARE.items()}
        t["High LFP"][2050] = x
        return {"LFP_SHARE": t}

    def deploy_scale(f):
        t = {k: dict(v) for k, v in DEPLOY.items()}
        t[path][2050] = t[path][2050] * f
        return {"DEPLOY": t}

    def li_lfp(kg):
        return {"LCE_PER_KWH": {"NMC": LCE_PER_KWH["NMC"], "LFP": kg * 5.32}}

    def lfp_cost(delta):
        t = {k: dict(v) for k, v in ECON.items()}
        t["LFP"]["cost_us"] += delta
        t["LFP"]["cost_cn"] += delta
        return {"ECON": t}

    cases = [
        ("Lithium price ($10.5 / $20 per kg)", "10.5", "20", None, None),
        ("Recycling at China cost (0% / 85%)", "0%", "85%", {"CHINA_SHARE": 0.0}, {"CHINA_SHARE": 0.85}),
        ("LFP recycling cost (+$1 / -$1 per kWh)", "+1", "-1", lfp_cost(1.0), lfp_cost(-1.0)),
        ("High-LFP share in 2050 (70% / 90%)", "70%", "90%", lfp_end(0.70), lfp_end(0.90)),
        ("Plant profit spread sigma ($1 / $3)", "1", "3", {"SIGMA": 1.0}, {"SIGMA": 3.0}),
        ("Collection rate (50% / 90%)", "50%", "90%", {"COLLECTION": 0.5}, {"COLLECTION": 0.9}),
        ("Battery life (10 / 15 years)", "10", "15", {"LIFE_MEAN": 10.0}, {"LIFE_MEAN": 15.0}),
        ("2050 deployment (x0.75 / x1.25)", "x0.75", "x1.25", deploy_scale(0.75), deploy_scale(1.25)),
        ("Li content of LFP (0.07 / 0.09 kg/kWh)", "0.07", "0.09", li_lfp(0.07), li_lfp(0.09)),
    ]
    rows = []
    for name, a, b, ca, cb in cases:
        if ca is None:   # price case
            ea, sa = outcome(10.5)
            eb, sb = outcome(20.0)
        else:
            ea, sa = with_(ca)
            eb, sb = with_(cb)
        rows.append((name, a, b, ea, eb, sa, sb))
    # climate pathway, for comparison
    ec, sc = outcome_path("Current Policies", year, price)
    en, sn = outcome_path("Net Zero 2050", year, price)
    rows.append(("Climate pathway (Current / Net Zero)", "CP", "NZ", ec, en, sc, sn))
    rows.sort(key=lambda r: -abs(r[4] - r[3]))
    return rows


def outcome_path(path, year, price):
    lo = run(path, "Low LFP", price)[year]["share_pct"]
    hi = run(path, "High LFP", price)[year]["share_pct"]
    return hi - lo, lo


def gap_closing_cost(path="Stated Policies", lfp_path="High LFP", price=15.0, year=2050, target=0.95):
    """Gap-closing cost (paper, Output 3): subsidy per kWh that lifts LFP recycling so that
    `target` of plants are viable, and its annual cost (USD bn)."""
    need = SIGMA * 1.6449 if abs(target - 0.95) < 1e-9 else SIGMA * _inv_cdf(target)
    sub = max(0.0, need - profit("LFP", price))
    r = run(path, lfp_path, price)[year]
    lfp_gwh = r["eol_gwh"] * r["lfp_share_eol"] * COLLECTION
    return sub, sub * lfp_gwh * 1e6 / 1e9   # USD/kWh, USD bn per year


def _inv_cdf(p):
    lo, hi = -10.0, 10.0
    for _ in range(100):
        mid = (lo + hi) / 2
        if normal_cdf(mid) < p:
            lo = mid
        else:
            hi = mid
    return mid


# =====================================================================
# OUTPUTS (printed when the file is run)
# =====================================================================
def main():
    # =====================================================================
    # 3. CHECK: does the economics reproduce the IEA chart?
    # =====================================================================
    print("=" * 72)
    print("CHECK 1: model vs IEA (2024) Fig. 3.2-3.3, gross profit USD/kWh, US")
    print("=" * 72)
    ili = {"NMC": [6.5, 30.5, 12.5], "LFP": [5.3, 24.3, 11.5]}     # Li value in each case
    oth = {"NMC": [16.5, 24.5, 19.5], "LFP": [5.7, 6.2, 5.5]}      # other metals
    iea = {"NMC": [2.0, 15.0, 5.4], "LFP": [-2.7, 3.3, -1.0]}
    for c in ("NMC", "LFP"):
        for i, case in enumerate(["Aug-2024", "2022-23 avg", "2015-24 avg"]):
            e = ECON[c]
            model = e["keep"] * (ili[c][i] + oth[c][i]) - e["cost_us"]
            print(f"  {c} {case:12s} IEA {iea[c][i]:+5.1f}   model {model:+5.1f}")
    print("  China, Aug-2024: IEA NMC +6.5, LFP +2.3   model "
          f"NMC {profit('NMC', P_AUG2024, 'china'):+.1f}, LFP {profit('LFP', P_AUG2024, 'china'):+.1f}")

    # =====================================================================
    # 4. RESULTS
    # =====================================================================
    print()
    print("=" * 72)
    print("RESULT 1: break-even lithium price (USD/kg) - recycling pays above this")
    print("=" * 72)
    for c in ("NMC", "LFP"):
        print(f"  {c}:  US cost {breakeven(c, 'us'):5.1f}   China cost {breakeven(c, 'china'):5.1f}"
              f"   blend ({CHINA_SHARE:.0%} China) {breakeven(c):5.1f}")

    print()
    print("=" * 72)
    print("RESULT 2: profit per kWh (blend) and share of plants that profit")
    print("=" * 72)
    for p in PRICES:
        print(f"  ${p:4.1f}/kg   NMC {profit('NMC', p):+5.2f} USD/kWh ({viable_fraction('NMC', p):4.0%} viable)"
              f"   LFP {profit('LFP', p):+5.2f} USD/kWh ({viable_fraction('LFP', p):4.0%} viable)")

    print()
    print("=" * 72)
    print("RESULT 3: recycled lithium as % of EV lithium demand, and the LFP effect")
    print("  effect = high-LFP minus low-LFP, in percentage points (negative = less")
    print("  recycled lithium in a more LFP-heavy world)")
    print("=" * 72)
    for year in (2040, 2050):
        print(f"  --- {year} ---")
        print(f"  {'Pathway':17s} {'Price':>6s} {'Low LFP':>8s} {'High LFP':>9s} {'Effect':>8s}")
        for path in DEPLOY:
            for p in PRICES:
                lo = run(path, "Low LFP", p)[year]["share_pct"]
                hi = run(path, "High LFP", p)[year]["share_pct"]
                print(f"  {path:17s} {p:6.1f} {lo:7.1f}% {hi:8.1f}% {hi - lo:+7.1f}")

    print()
    print("=" * 72)
    print("RESULT 4: 2050 volumes, Stated Policies, $15/kg (kt LCE)")
    print("=" * 72)
    for lf in ("Low LFP", "High LFP"):
        r = run("Stated Policies", lf, 15.0)[2050]
        print(f"  {lf:8s}: demand {r['demand_kt']:6.0f}   recyclable if all plants ran {r['technical_kt']:6.0f}"
              f"   actually recycled {r['secondary_kt']:6.0f}   gap {r['technical_kt'] - r['secondary_kt']:5.0f}")

    # =====================================================================
    # 5. CHECK: 2050 retirements vs IEA end-of-life feedstock
    # =====================================================================
    print()
    print("=" * 72)
    print("CHECK 2: batteries retiring in 2050 (TWh) vs IEA (2024) EV Battery Supply")
    print("  Chain Sustainability: STEPS 5.5, NZE >9 TWh (incl. storage and scrap)")
    print("=" * 72)
    for path in DEPLOY:
        print(f"  {path:17s} {run(path, 'Low LFP', 15.0)[2050]['eol_gwh'] / 1000:4.1f} TWh")

    print()
    print("=" * 72)
    print("RESULT 5: what drives the LFP effect? (Stated Policies, $15/kg, 2050)")
    print("  one input changed at a time; effect in percentage points")
    print("=" * 72)
    for name, a, b, ea, eb, sa, sb in sensitivity():
        print(f"  {name:42s} {ea:+5.1f} to {eb:+5.1f}   (swing {abs(eb - ea):4.1f})")
    base_e, base_s = outcome_path("Stated Policies", 2050, 15.0)
    print(f"  {'Reference case':42s} {base_e:+5.1f}")

    print()
    print("=" * 72)
    print("RESULT 6: cost of closing the gap - subsidy for 95% of LFP plants to be viable")
    print("=" * 72)
    for p in PRICES:
        sub, bn = gap_closing_cost(price=p)
        print(f"  ${p:4.1f}/kg: {sub:4.2f} USD/kWh  ->  about {bn:4.1f} bn USD in 2050 (Stated, high LFP)")


if __name__ == "__main__":
    main()
