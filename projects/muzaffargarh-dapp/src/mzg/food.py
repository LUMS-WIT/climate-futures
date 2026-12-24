"""Food balance: local food-energy production vs basic need (kcal/year).

This tests production-based availability (can local output cover local need),
not affordability or access.
"""
from __future__ import annotations


def balance(p: dict, pop: float, dT: float, irrigation_deficit: float) -> dict:
    f = p["food"]
    usable = 1 - f["post_harvest_loss"] - f["seed_feed_fraction"]

    kcal = 0.0
    for c in p["crops"].values():
        if not c["food"]:
            continue
        # FAO-33 yield response factor Ky per crop (falls back to the food-level default)
        ky = c.get("ky", f["yield_response_to_water_deficit"])
        water_factor = max(0.0, 1 - ky * irrigation_deficit)
        heat_factor = max(0.0, 1 - c["heat_sensitivity_per_degC"] * dT)
        kg = c["area_ha"] * c["yield_t_ha"] * 1000 * heat_factor * water_factor
        kcal += kg * c["edible_fraction"] * c["kcal_per_kg"] * usable

    need = pop * p["population"]["adult_equivalent_factor"] * p["needs"]["food_kcal_per_adult_equivalent_day"] * 365
    return {"food_supply_kcal": kcal, "food_need_kcal": need, "food_sr": kcal / need}
