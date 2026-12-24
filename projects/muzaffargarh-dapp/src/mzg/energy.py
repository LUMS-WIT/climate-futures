"""Energy balance: household basic need + tubewell pumping vs electricity available (GWh/year)."""
from __future__ import annotations

RHO_WATER = 1000.0  # kg/m3
G = 9.81            # m/s2
J_PER_KWH = 3.6e6


def kwh_per_m3(lift_m: float, efficiency: float) -> float:
    """Electricity to lift 1 m3 of water by lift_m metres: rho*g*H / (3.6e6 * eta)."""
    return RHO_WATER * G * lift_m / (J_PER_KWH * efficiency)


def balance(p: dict, pop: float, years_since_base: int, depth_m: float, pumping_m3: float) -> dict:
    e = p["energy"]
    supply = e["grid_supply_gwh"] * (1 + e["grid_growth"]) ** years_since_base + e["solar_supply_gwh"]

    lift = depth_m + p["groundwater"]["drawdown_m"]
    pumping_gwh = pumping_m3 * e["electric_tubewell_share"] * kwh_per_m3(lift, e["pump_efficiency"]) / 1e6
    households = pop / p["population"]["household_size"]
    household_gwh = households * p["needs"]["household_electricity_kwh_per_year"] / 1e6

    return {
        "energy_supply_gwh": supply,
        "pumping_energy_gwh": pumping_gwh,
        "household_energy_gwh": household_gwh,
        "energy_sr": supply / (pumping_gwh + household_gwh),
    }
