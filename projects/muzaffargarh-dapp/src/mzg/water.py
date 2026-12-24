"""Water balance: demand, canal supply, groundwater pumping and recharge (all m3/year)."""
from __future__ import annotations

M3_PER_HA_PER_MM = 10.0  # 1 mm of water over 1 ha = 10 m3


def net_irrigation_need(p: dict, dT: float) -> float:
    """Crop water that irrigation must supply (after effective rain), scaled up for warming."""
    base = sum(c["area_ha"] * c["net_irrigation_mm"] * M3_PER_HA_PER_MM for c in p["crops"].values())
    # demand_multiplier: district-wide effect of demand-side measures (e.g. M2 drip/sprinkler)
    return base * p["water"]["demand_multiplier"] * (1 + p["water"]["et_sensitivity_per_degC"] * dT)


def balance(p: dict, pop: float, dT: float, frac: float) -> dict:
    """Annual water balance.

    frac = share of the way from base year to end year (drives linear scenario changes).
    Domestic and livestock water are assumed to come from groundwater and get priority.
    """
    w, needs = p["water"], p["needs"]
    area_m2 = p["area_km2"] * 1e6

    net_need = net_irrigation_need(p, dT)
    field_need = net_need / w["field_efficiency"]
    domestic = pop * needs["domestic_water_l_per_person_day"] * 365 / 1000
    livestock = p["livestock"]["heads"] * p["livestock"]["water_l_per_head_day"] * 365 / 1000
    dl = domestic + livestock

    canal_div = w["canal_diversion_m3"] * (1 + p["climate"]["canal_change_by_end"] * frac)
    conveyance_loss = canal_div * w["conveyance_loss"]
    canal_farm = canal_div - conveyance_loss

    rain_m = p["water"]["rainfall_mm"] / 1000 * (1 + p["climate"]["rainfall_change_by_end"] * frac)
    fixed_recharge = (
        w["seepage_recharge_fraction"] * conveyance_loss
        + rain_m * area_m2 * w["rain_recharge_fraction"]
        + w["lateral_inflow_m3"]
        + w["managed_recharge_m3"]
    )
    a = w["field_loss_recharge_fraction"] * (1 - w["field_efficiency"])  # return flow per m3 at field

    def recharge(pumping: float) -> float:
        field_water = canal_farm + max(0.0, pumping - dl)
        return fixed_recharge + a * field_water

    gw_irrigation_need = max(0.0, field_need - canal_farm)
    pumping = dl + gw_irrigation_need * (1 + w["pumping_rebound"])

    cap = w["pumping_cap_fraction_of_recharge"]
    if cap is not None:
        # recharge is linear in pumping above dl, so solve pumping = cap * recharge(pumping)
        r_at_dl = recharge(dl)
        max_pumping = cap * (r_at_dl - a * dl) / (1 - cap * a)
        capped = min(pumping, max(max_pumping, dl))  # never cut drinking/livestock water
        # partial compliance: only this share of the excess above the cap is actually cut
        pumping = pumping - w["pumping_cap_compliance"] * (pumping - capped)

    field_water = canal_farm + max(0.0, pumping - dl)
    crop_water = min(field_water * w["field_efficiency"], net_need)
    deficit = 1 - crop_water / net_need if net_need > 0 else 0.0
    rech = recharge(pumping)

    total_need = field_need + dl
    return {
        "domestic_m3": domestic,
        "livestock_m3": livestock,
        "irrigation_need_m3": field_need,
        "canal_diversion_m3": canal_div,
        "canal_at_farm_m3": canal_farm,
        "pumping_m3": pumping,
        "recharge_m3": rech,
        "net_abstraction_m3": pumping - rech,
        "irrigation_deficit": deficit,
        # renewable water (canal at farm + aquifer recharge) / total need
        "water_sr": (canal_farm + rech) / total_need,
    }


def depth_change(p: dict, net_abstraction_m3: float) -> float:
    """Change in water table depth (m, positive = deeper) from a simple bucket model."""
    return net_abstraction_m3 / (p["area_km2"] * 1e6 * p["groundwater"]["specific_yield"])
