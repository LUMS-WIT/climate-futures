"""Cost of pumping groundwater: diesel vs grid vs solar, one 7.46 kW tubewell in Punjab.

Reproduces the results of ENV_462_Economics_side.xlsx. Run: python pumping_costs.py
"""
import matplotlib
matplotlib.use("Agg")  # save charts to files without opening windows
import matplotlib.pyplot as plt
import pandas as pd

# ---- Inputs (sources are listed in the README and the spreadsheet) ----
BASE = dict(diesel=341, tariff=28.9, solar_cost=1_350_000, rate=0.15, depth=50)
FIXED_PER_KW, MIN_BILL = 400, 2000          # Rs/kW/month, Rs/month
DISCHARGE, HOURS, MAX_HOURS = 30, 1000, 2400  # m3/h, h/year, h/year
PUMP_KW, EFF_ELECTRIC, EFF_DIESEL, DIESEL_KWH = 7.46, 0.55, 0.20, 9.8
ELECTRIC_SET, DIESEL_SET, CONNECTION = 145_000 + 30_000, 185_000 + 30_000, 450_000
SOLAR_LIFE, ELECTRIC_LIFE, CONNECTION_LIFE, DIESEL_LIFE = 20, 10, 25, 8
SOLAR_MAINT, SOLAR_REPLACE, REPLACE_YEAR = 0.01, 0.15, 10
SOLAR_DEPTH_FIXED = 0.3                     # share of solar cost not rising with depth
ELECTRIC_MAINT, DIESEL_MAINT = 10_000, 15_000
VOLUME = DISCHARGE * HOURS                  # 30,000 m3/year
TECHS = ["Diesel", "Grid", "Solar"]


def crf(rate, years):
    """Capital recovery factor: turns a purchase price into a yearly cost."""
    return 1 / years if rate == 0 else rate * (1 + rate) ** years / ((1 + rate) ** years - 1)


def costs(**changes):
    """Yearly cost parts for each technology. Any BASE input can be changed."""
    p = {**BASE, **changes}
    r = p["rate"]
    hydraulic_kw = 0.002725 * p["depth"] * DISCHARGE
    electric_kw = hydraulic_kw / EFF_ELECTRIC
    litres_per_hour = hydraulic_kw / (EFF_DIESEL * DIESEL_KWH)
    # pump purchase prices stay the same at all depths; solar size grows with depth
    solar_capital = p["solar_cost"] * (
        SOLAR_DEPTH_FIXED + (1 - SOLAR_DEPTH_FIXED) * p["depth"] / BASE["depth"])
    replacement = SOLAR_REPLACE / (1 + r) ** REPLACE_YEAR
    return {
        "Diesel": dict(equipment=DIESEL_SET * crf(r, DIESEL_LIFE), maintenance=DIESEL_MAINT,
                       grid_fixed=0, running_per_m3=p["diesel"] * litres_per_hour / DISCHARGE),
        "Grid": dict(equipment=ELECTRIC_SET * crf(r, ELECTRIC_LIFE)
                               + CONNECTION * crf(r, CONNECTION_LIFE),
                     maintenance=ELECTRIC_MAINT,
                     grid_fixed=12 * max(MIN_BILL, FIXED_PER_KW * max(PUMP_KW, electric_kw)),
                     running_per_m3=p["tariff"] * electric_kw / DISCHARGE),
        "Solar": dict(equipment=solar_capital * crf(r, SOLAR_LIFE) * (1 + replacement),
                      maintenance=solar_capital * SOLAR_MAINT,
                      grid_fixed=0, running_per_m3=0.0),
    }


def fixed(c):
    return c["equipment"] + c["maintenance"] + c["grid_fixed"]


def per_m3(c, volume=VOLUME):
    return fixed(c) / volume + c["running_per_m3"]


def break_even(c, other):
    """Volume above which solar is cheaper than the other technology."""
    return max(0, (fixed(c["Solar"]) - fixed(c[other])) / c[other]["running_per_m3"])


def summary(**changes):
    c = costs(**changes)
    row = {t: round(per_m3(c[t]), 2) for t in TECHS}
    row["Cheapest"] = min(TECHS, key=lambda t: per_m3(c[t]))
    row["Break-even vs diesel"] = round(break_even(c, "Diesel"))
    row["Break-even vs grid"] = round(break_even(c, "Grid"))
    return row


SCENARIOS = {
    "Base case": {},
    "Diesel Rs281": dict(diesel=281),
    "Diesel Rs520": dict(diesel=520),
    "Tariff Rs25.30": dict(tariff=25.3),
    "Tariff +20%": dict(tariff=28.9 * 1.2),
    "Solar Rs0.95m": dict(solar_cost=950_000),
    "Solar Rs2.0m": dict(solar_cost=2_000_000),
    "Interest 12%": dict(rate=0.12),
    "Interest 20%": dict(rate=0.20),
    "Solar-favourable": dict(diesel=450, tariff=28.9 * 1.2, solar_cost=950_000, rate=0.12),
    "Solar-unfavourable": dict(diesel=281, tariff=25.3, solar_cost=1_500_000, rate=0.18),
}
DEPTHS = [30, 40, 50, 60, 70]
VOLUMES = [10_000, 20_000, 30_000, 40_000, 50_000]


def charts():
    base = costs()
    # 1. yearly cost against water pumped
    plt.figure(figsize=(8, 5))
    xs = range(0, 50_001, 5_000)
    for t in TECHS:
        plt.plot(xs, [(fixed(base[t]) + base[t]["running_per_m3"] * x) / 1000 for x in xs], label=t)
    plt.xlabel("Water pumped per year (m³)")
    plt.ylabel("Yearly cost (Rs thousand)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("cost_vs_volume.png", dpi=200)
    plt.close()
    # 2. cost per m3 against depth
    plt.figure(figsize=(8, 5))
    for t in TECHS:
        plt.plot(DEPTHS, [per_m3(costs(depth=d)[t]) for d in DEPTHS], marker="o", label=t)
    plt.xlabel("Pumping depth (m)")
    plt.ylabel("Cost of pumping (Rs/m³)")
    plt.legend()
    plt.tight_layout()
    plt.savefig("cost_vs_depth.png", dpi=200)
    plt.close()
    # 3. where the cost comes from
    parts = pd.DataFrame({
        "Equipment": [base[t]["equipment"] / VOLUME for t in TECHS],
        "Maintenance": [base[t]["maintenance"] / VOLUME for t in TECHS],
        "Grid fixed charge": [base[t]["grid_fixed"] / VOLUME for t in TECHS],
        "Fuel / electricity": [base[t]["running_per_m3"] for t in TECHS]}, index=TECHS)
    ax = parts.plot.bar(stacked=True, figsize=(8, 5), rot=0)
    ax.set_ylabel("Cost of pumping (Rs/m³)")
    plt.tight_layout()
    plt.savefig("cost_parts.png", dpi=200)
    plt.close()


def main():
    base = costs()
    print(pd.DataFrame(base).T.round(2), "\n")
    print("One solar pump can supply", DISCHARGE * MAX_HOURS, "m3/year\n")
    sens = pd.DataFrame({k: summary(**v) for k, v in SCENARIOS.items()}).T
    depth = pd.DataFrame({d: summary(depth=d) for d in DEPTHS}).T.rename_axis("depth_m")
    grid = pd.DataFrame(
        [[min(TECHS, key=lambda t: per_m3(costs(depth=d)[t], v)) for v in VOLUMES] for d in DEPTHS],
        index=pd.Index(DEPTHS, name="depth_m"), columns=VOLUMES)
    for name, table in [("sensitivity", sens), ("by_depth", depth), ("cheapest_grid", grid)]:
        print(table, "\n")
        table.to_csv(f"{name}.csv")
    charts()


if __name__ == "__main__":
    main()
