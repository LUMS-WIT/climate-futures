"""Emission combinations and pass/fail gates.   Run after scripts 1 and 2:   python scripts/5_decision_tests.py

81 emission combinations = low, central and high values of four inputs: grid factor, panel hardware,
battery hardware and water yield (3 x 3 x 3 x 3). The report does not name its four inputs, so this is our choice.
270 gate combinations = 10 bottled-water prices x 3 evidence bars x 3 reliability bars x 3 daily-service bars.
The report does not list its ten prices either; the ones below cover the same Rs 10-200 range.
A reliability pass means the relative test OR the daily-service test is met, the more lenient reading.
The multi-criteria scores and 20,000 random weightings are NOT here: the individual scores are not in the report.
"""
import csv, importlib.util, itertools, json, os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("costs", f"{HERE}/2_costs.py"); K = importlib.util.module_from_spec(spec); spec.loader.exec_module(K)
M = K.M; YEARS = 365 * 20
GRID = {"Gwadar": (.604, .722, .958), "Thar": (.321, .380, .484), "Soon Valley": (.289, .342, .435)}
PANEL = (375 + 290, 592 + 457, 720 + 556); BATT = (56, 81, 106)                       # kg CO2e per kWp and per kWh
def emissions(s, c, grid, panel, batt, water):
    m = M[s][c]; g = m["grid"] + (m["grid90"] - m["grid"]) * .5 + (.10 if m["grid"] else 0)
    made = 100 if c != "C" else 4 * 101 + 27 * 3 * 4                                  # machine (assumed), or collector and gel
    if c[0] == "B": made += K.KWP[s] * panel
    if c in ("B2", "B4"): made += 20 * batt
    return (g * YEARS * grid + made) / (water * YEARS)
share, out = {}, []
print("Emissions, central (kg CO2e per litre) and share of 81 combinations that beat the grid machine")
for s in GRID:
    for i, c in enumerate(K.SYS):
        base = emissions(s, c, GRID[s][1], PANEL[1], BATT[1], M[s][c]["water"]); wins = 0
        for g, p, b, w in itertools.product(range(3), repeat=4):
            pick = lambda c_, j: (K.LOW_WATER[s][j], M[s][c_]["water"], K.HIGH_WATER[s][j])[w]
            wins += emissions(s, c, GRID[s][g], PANEL[p], BATT[b], pick(c, i)) < emissions(s, "A", GRID[s][g], PANEL[p], BATT[b], pick("A", 0))
        share[s, c] = 100 * wins / 81; out.append([s, c, round(base, 3), None if c == "A" else round(share[s, c])])
        print(f"  {s:12s} {c:3s} {base:.3f}" + ("" if c == "A" else f"   {share[s, c]:.0f}%"))
gate = {}
for s in GRID:
    for c in K.SYS:
        m = M[s][c]; lab = m.get("lab_pct", {"Gwadar": .1, "Thar": 4, "Soon Valley": .5}[s])   # silica-gel shares are the report's
        gate[s, c] = (K.cost(s, c), lab, m["low_day_pct"], m["days20_two"], c != "A" and share[s, c] >= 95)
print("\nGates at the central price of Rs 14.2: cost, evidence (25%), reliability (25%), climate")
for k, (co, lab, bad, _, cl) in gate.items():
    print(f"  {k[0]:12s} {k[1]:3s}", *("pass" if x else "fail" for x in (co <= 14.2, lab >= 25, bad <= 25)), "baseline" if k[1] == "A" else ("pass" if cl else "fail"))
PRICES = (10, 13.2, 14.2, 20, 31.6, 40, 63.5, 100, 150, 200); passes = {}
for price, ev, rel, srv in itertools.product(PRICES, (15, 25, 35), (20, 25, 35), (80, 90, 95)):
    ok = [k for k, (co, lab, bad, d2, cl) in gate.items() if co <= price and lab >= ev and (bad <= rel or d2 >= srv) and cl]
    passes.setdefault(price, set()).update(ok)
print("\n270 gate combinations: options that pass under at least one threshold set")
for p in PRICES: print(f"  Rs {p:>5}: {sorted(passes[p]) or 'none'}")
with open(f"{ROOT}/results/decision_tests.csv", "w", newline="") as f:
    csv.writer(f).writerows([["site", "system", "emissions_kg_per_L", "pct_of_81_beating_grid", "cost_Rs_per_L", "lab_tested_pct", "days_below_half_pct"]] +
        [r + [round(gate[r[0], r[1]][0], 1), round(gate[r[0], r[1]][1], 1), round(gate[r[0], r[1]][2], 1)] for r in out])
