"""Food access check: what does the basic calorie need cost, against incomes and the poverty line?

The sufficiency model asks whether the district PRODUCES enough food. Access is different: a household
can live in a food-surplus district and still not afford food. This snapshot prices the basic need
(2,350 kcal per adult equivalent per day) as if met entirely from wheat flour (atta), the cheapest
staple, and compares it with the poverty line, wages and household spending.

Usage:  python scripts/affordability.py
Writes: outputs/tables/affordability.csv
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.stdout.reconfigure(encoding="utf-8")

import pandas as pd  # noqa: E402


def main():
    sys.path.insert(0, str(ROOT / "src"))
    from mzg.config import config_dir_default
    a = yaml.safe_load(open(config_dir_default() / "affordability.yaml", encoding="utf-8"))
    kg_per_ae_month = a["kcal_per_adult_equivalent_day"] / a["atta_kcal_per_kg"] * 30.4
    hh_ae = a["household"]["size"] * a["household"]["adult_equivalent_factor"]
    pov = a["poverty_line_rs_per_adult_eq_month"]["2024-25 (MoPDSI preliminary)"]
    wage = a["punjab_minimum_wage_rs_month"]["FY2025-26"]
    day = a["rural_unskilled_wage_rs_day"]["Multan, Nov 2026"]
    cons = a["household"]["rural_consumption_rs_month"]

    rows = []
    for label, price in a["atta_price_rs_per_kg"].items():
        per_ae = kg_per_ae_month * price
        per_hh = per_ae * hh_ae
        rows.append({
            "atta_price": label, "rs_per_kg": price,
            "basic_kcal_cost_rs_per_adult_eq_month": round(per_ae),
            "share_of_poverty_line_2024_25": round(per_ae / pov, 3),
            "household_cost_rs_month": round(per_hh),
            "share_of_rural_household_spending": round(per_hh / cons, 3),
            "share_of_minimum_wage_household": round(per_hh / wage, 3),
            "labour_days_per_month_household": round(per_hh / day, 1),
        })
    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "outputs" / "tables" / "affordability.csv", index=False)
    pd.set_option("display.width", 220)
    print(f"Atta for the basic need: {kg_per_ae_month:.1f} kg per adult equivalent per month; "
          f"household = {hh_ae:.2f} adult equivalents\n")
    print(out.to_string(index=False))
    mpi = a["multidimensional_poverty"]
    print(f"\nMultidimensional poverty headcount, Muzaffargarh: {mpi['Muzaffargarh']} vs Multan {mpi['Multan']}")

    # energy as a basic need at household level
    e = a["energy_access"]
    hh_size = e["district_household_size"]
    energy = pd.DataFrame([
        {"indicator": "households with grid electricity (lighting)", "households": e["electricity_grid"],
         "share": round(e["electricity_grid"] / e["households"], 3)},
        {"indicator": "households with solar panel", "households": e["solar_panel"],
         "share": round(e["solar_panel"] / e["households"], 3)},
        {"indicator": "households with neither (Tier-0 energy access)", "households": e["other_or_none"],
         "share": round(e["other_or_none"] / e["households"], 3)},
        {"indicator": "people in those households (x district household size 6.23)", "households": round(e["other_or_none"] * hh_size),
         "share": None},
    ])
    energy.to_csv(ROOT / "outputs" / "tables" / "energy_access.csv", index=False)
    print("\nHousehold energy access (Census 2023, Table 22):")
    print(energy.to_string(index=False))

    # water as a basic need at household level: access (census) vs quality (sampling studies)
    w = a["water_access"]
    n = w["households"]
    access = [{"indicator": f"households: {k.replace('_', ' ')}", "households": w[k], "share": round(w[k] / n, 4),
               "source": "Census 2023, Table 23"}
              for k in ("improved_source", "inside_dwelling", "tap_water", "motor_pump", "filtration_plant", "bottled")]
    quality = [{"indicator": q["what"], "households": None, "share": q["share"], "source": q["source"]}
               for q in w["quality_evidence"]]
    water = pd.DataFrame(access + quality)
    water.to_csv(ROOT / "outputs" / "tables" / "water_access.csv", index=False)
    print("\nHousehold drinking water: access (census) vs quality (sampling):")
    pd.set_option("display.max_colwidth", 80)
    print(water.to_string(index=False))
    treated = (w["filtration_plant"] + w["bottled"]) / n
    print(f"\nOnly {treated:.1%} of households use treated water (filtration plant or bottled); "
          f"{(w['tap_water'] + w['motor_pump']) / n:.1%} draw tap or pumped water, mostly groundwater.")


if __name__ == "__main__":
    main()
