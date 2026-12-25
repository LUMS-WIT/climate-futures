"""Scenario definitions for PK-POWER.

Policy scenarios
- LC    : least cost. Existing RLNG take-or-pay contracts respected; no limit on renewable build pace
          beyond physical build-rate limits (technologies.csv).
- CP    : current plans. As LC, but utility solar and wind additions capped at the IGCEP 2025-35
          reference-case pace to 2035 (solar 11,544 MWp and wind 5,133 MW installed by 2035).
- NDC   : as LC, plus renewable (incl. hydro) generation share >= 60% from 2030 (NDC 2.0 target)
          and >= 62% from 2035 (NDC 3.0 indicative 2035 share).
- DEEP  : NDC plus a declining power-sector CO2 cap (deep decarbonisation; carbon price from the dual).

Demand futures (SSP-consistent narratives; growth rates from IGCEP 2025-35 Table E1 demand cases,
whose GDP assumptions are 3.52% / 4.95% / 6.37%):
- SSP3 (regional rivalry, slow growth)  : 2.6%/yr to 2035, 2.2% after
- SSP2 (middle of the road)             : 3.5%/yr to 2035, 3.0% after  (default)
- SSP5 (fossil-fuelled rapid growth)    : 4.4%/yr to 2035, 3.8% after

Other stress tests
- ROOF : behind-the-meter solar keeps surging beyond IGCEP assumptions (+20 GW by 2030 ... +50 GW by 2050)
- HEAT : climate stress (RCP-high style): +6% summer demand by 2050 from cooling and 10% less hydro energy
"""

CONTRACTS = {"min_rlng_share": {2025: 0.175, 2030: 0.10}}   # FY25 RLNG share 17.48%; contracts run to ~2031-32

# Base-year calibration to observed FY25 operation (applied to 2025 only):
# Thar coal ran at ~45% capacity factor (15.55 TWh from 3,960 MW) because of mine output and
# evacuation limits; local gas plants receive allocated gas (8.82% of generation in FY25).
CALIB_2025 = {"avail_override": {"coal_thar_ex": {2025: 0.58}}, "max_share": {"gas_ex": {2025: 0.0882}}}

IGCEP_PACE = {"cum_new_cap": {"solar": {2030: 6000, 2035: 10794},
                              "wind": {2030: 1500, 2035: 3288}}}

NDC_RE = {"re_share": {2030: 0.60, 2035: 0.62, 2040: 0.62, 2045: 0.62, 2050: 0.62}}

DEEP_CAP = {"emission_cap": {2035: 15.0, 2040: 10.0, 2045: 6.0, 2050: 3.0}}

DEMAND = {
    "SSP3": {"growth_to_2035": 0.026, "growth_after_2035": 0.022},
    "SSP2": {"growth_to_2035": 0.035, "growth_after_2035": 0.030},
    "SSP5": {"growth_to_2035": 0.044, "growth_after_2035": 0.038},
}

ROOF = {"rooftop_extra_GW": {2030: 20, 2035: 30, 2040: 40, 2045: 45, 2050: 50}}
HEAT = {"cooling_uplift": 0.06, "hydro_mult": 0.90}


def merge(*dicts):
    out = {}
    for d in dicts:
        for k, v in d.items():
            if isinstance(v, dict) and isinstance(out.get(k), dict):
                out[k] = {**out[k], **v}
            else:
                out[k] = v
    return out


POLICY = {
    "LC": merge(CONTRACTS, CALIB_2025),
    "CP": merge(CONTRACTS, CALIB_2025, IGCEP_PACE),
    "NDC": merge(CONTRACTS, CALIB_2025, NDC_RE),
    "DEEP": merge(CONTRACTS, CALIB_2025, NDC_RE, DEEP_CAP),
}


def scenario(policy="CP", demand="SSP2", roof=False, heat=False, **extra):
    out = merge(POLICY[policy], DEMAND[demand], ROOF if roof else {}, HEAT if heat else {})
    out.update(extra)  # explicit overrides replace whole entries
    return out
