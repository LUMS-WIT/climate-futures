"""Levelised cost of water (Rs per litre) for all 18 site and system options.

Run after script 1:   python scripts/2_costs.py
Method: all costs over 20 years divided by all litres, both discounted (report section 6.5).
Prices are the low / central / high inputs in the report's Tables 13 and B.3.

NOT stated in the report, so set here to the simple values that best reproduce its central costs:
  yearly upkeep = 2% of panel cost, 0.5% of inverter cost, 0% of battery cost, 2% of silica-gel hardware.
Agreement for systems B and C is therefore partly fitted. System A uses published inputs only.
"""
import csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = json.load(open(f"{ROOT}/results/model_outputs.json"))
KWP = {"Gwadar": 3.5, "Thar": 2.5, "Soon Valley": 2.0}
CENTRAL = dict(rate=.06, tariff=37.44, fixed=12000, tax=1.18, landed=1.5, install=.15, machine_life=10, machine_upkeep=.04,
               modules=30, balance=40, inverter=227500, inverter_life=10, battery=55000, battery_life=10, gel=899, gel_life=5,
               collector=160000, bed=150000, fan=30000, treatment=25000, consumables=6000, tank=10000, testing=5000, export=0)
CHEAP = dict(rate=.03, tariff=28.91, fixed=0, tax=1.0, landed=1.3, install=.10, machine_life=15, machine_upkeep=.02,
             modules=28.8, balance=25, inverter=135000, inverter_life=12, battery=40000, battery_life=15, gel=500, gel_life=10,
             collector=140000, bed=80000, fan=15000, treatment=15000, consumables=3200, tank=6000, testing=2000, export=11.30)
SYS = ["A", "B1", "B2", "B3", "B4", "C"]
REPORT = {"Gwadar": [48.3, 42.2, 37.8, 63.5, 36.7, 73.0], "Thar": [68.2, 68.0, 73.9, 228.4, 106.6, 88.9],
          "Soon Valley": [86.5, 87.6, 103.7, 386.1, 195.8, 83.3]}
REPORT_BEST = {"Gwadar": [19.3, 12.0, 12.5, 22.4, 12.5, 26.9], "Thar": [26.4, 19.3, 23.1, 76.8, 34.0, 31.6],
               "Soon Valley": [32.9, 25.8, 32.9, 129.0, 61.9, 29.8]}
REPORT_LOW = {"Gwadar": [84.7, 72.9, 63.9, 101.7, 63.2, 151.0], "Thar": [120.4, 125.2, 142.9, 738.8, 152.7, 208.7],
              "Soon Valley": [145.1, 153.1, 188.5, 1141.2, 235.1, 180.5]}
LOW_WATER = {"Gwadar": [11.3, 11.3, 11.3, 3.7, 9.3, 1.8], "Thar": [4.9, 4.9, 4.9, .5, 3.7, 1.3], "Soon Valley": [3.7, 3.7, 3.7, .3, 2.4, 1.5]}
HIGH_WATER = {"Gwadar": [25.6, 25.6, 25.6, 8.1, 22.4, 4.2], "Thar": [13.4, 13.4, 13.4, 2.2, 7.9, 3.6], "Soon Valley": [9.5, 9.5, 9.5, 1.3, 4.3, 3.8]}

def cost(site, sys_, water=None, **change):
    p = {**CENTRAL, **change}; m = M[site][sys_]; scale = water / m["water"] if water else 1
    items = [(p["treatment"] + p["tank"], 10, 0)]                                     # (price, life in years, yearly upkeep share)
    if sys_ != "C":
        machine = 645.53 * 308.28 * p["landed"]                                       # euro price x exchange rate x landed multiplier
        items.append((machine * (1 + p["install"]), p["machine_life"], p["machine_upkeep"] / (1 + p["install"])))
    if sys_[0] == "B":
        items += [(KWP[site] * 1000 * (p["modules"] + p["balance"]), 25, .02), (p["inverter"], p["inverter_life"], .005)]
        if sys_ in ("B2", "B4"): items.append((10 * p["battery"], p["battery_life"], 0))
    if sys_ == "C":
        items += [(27 * p["gel"], p["gel_life"], .02), (p["collector"] * 1.15, 20, .02), (p["bed"], 20, .02), (p["fan"], 10, .02)]
    total, litres = sum(i[0] for i in items), 0
    for t in range(1, 21):
        aged = (1 - .995 ** (t - 1)) / .1                                             # panels lose 0.5% a year
        w = (m["water"] + (m["water90"] - m["water"]) * aged) * scale * 365
        g = m["grid"] + (m["grid90"] - m["grid"]) * aged
        c = sum(a * u for a, _, u in items) + p["consumables"] + p["testing"] - m.get("surplus", 0) * 365 * p["export"]
        if g: c += ((g + .10) * 365 * p["tariff"] + p["fixed"]) * p["tax"]            # 0.10 kWh/day for UV treatment
        c += sum(a for a, life, _ in items if t % life == 0 and t < 20)
        if t == 20: c -= sum(a * (-20 % life) / life for a, life, _ in items)         # value left in longer-lived parts
        total += c * (1 + p["rate"]) ** -t; litres += w * (1 + p["rate"]) ** -t
    return total / litres

if __name__ == "__main__":
    rows = []
    print("Rs per litre            central: report rebuilt |  best case: report rebuilt | low water: report rebuilt")
    for s in REPORT:
        for i, c in enumerate(SYS):
            a, b, l = cost(s, c), cost(s, c, HIGH_WATER[s][i], **CHEAP), cost(s, c, LOW_WATER[s][i])
            rows.append([s, c, REPORT[s][i], round(a, 1), REPORT_BEST[s][i], round(b, 1), REPORT_LOW[s][i], round(l, 1)])
            print(f"{s:12s} {c:3s} {REPORT[s][i]:16.1f} {a:7.1f}  {REPORT_BEST[s][i]:17.1f} {b:7.1f} {REPORT_LOW[s][i]:18.1f} {l:7.1f}")
    with open(f"{ROOT}/results/costs.csv", "w", newline="") as f:
        csv.writer(f).writerows([["site", "system", "central_report", "central_rebuilt", "best_case_report", "best_case_rebuilt", "low_water_report", "low_water_rebuilt"]] + rows)
    gap = lambda i: max(abs(r[i + 1] / r[i] - 1) for r in rows) * 100
    print(f"largest gap: central {gap(2):.1f}%, best case {gap(4):.0f}%, low water {gap(6):.0f}%")
    d = [cost(s, c, rate=.12) for s in REPORT for c in ("A", "B2", "C")]; print(f"12% discount rate, A, B2 and C: Rs {min(d):.0f}-{max(d):.0f} (report 46-125)")
    for s, n, c in (("Gwadar", 7.08, "B4"), ("Thar", 5.70, "B1"), ("Soon Valley", 5.77, "A")):
        m = n * 3 * 365 / 12 * cost(s, c); print(f"household, {s} {c}: Rs {m:,.0f} a month = {m/721.57:.0f}% of mean rural income, {m/417.14:.0f}% for the poorest fifth")
