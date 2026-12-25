"""Build representative-day profiles (5 days x 24 hours) for Pakistan's grid.

Representative days: winter (DJF), spring (MAM), summer (JJA, average day),
summer peak (the 10 hottest days), autumn (SON). Each day has a weight in days/year.

Everything here is a documented, calibrated assumption (see README and methods note):
- Seasonal demand factors are calibrated to NEPRA monthly generation reports
  (e.g. June 2025 13,744 GWh vs an average month of 10,597 GWh -> summer about 1.30).
- Hourly load shapes follow the known pattern: summer night peak (cooling),
  winter morning and evening peaks.
- Solar is computed from solar geometry at 30 deg N (central Punjab/Sindh)
  with seasonal clearness, then scaled to the IGCEP utility capacity factor.
- Wind follows the Gharo-Jhimpir monsoon pattern (strong May-Sept, weak in winter),
  scaled to IGCEP's 42% for new turbines and to the FY25 observed 24% for the existing fleet.
- Hydro seasonal capacity factors follow the snow/glacier-melt cycle and are scaled so the
  annual average matches FY25 hydro generation (about 42.6%).
"""
import numpy as np
import pandas as pd
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
H = np.arange(24)

DAYS = {  # name: (weight days/yr, representative day-of-year, seasonal demand factor, clearness, wind season CF, hydro season CF)
    "winter":      (90, 15,  0.72, 0.62, 0.18, 0.18),
    "spring":      (92, 105, 1.00, 0.70, 0.38, 0.40),
    "summer":      (82, 196, 1.27, 0.60, 0.60, 0.72),
    "summer_peak": (10, 170, 1.58, 0.66, 0.50, 0.72),
    "autumn":      (91, 288, 0.98, 0.68, 0.30, 0.40),
}

# Hourly load shapes (relative, normalised later to mean 1 per day)
SHAPES = {
    "winter": [0.70, 0.66, 0.64, 0.63, 0.65, 0.72, 0.88, 1.05, 1.12, 1.10, 1.06, 1.03,
               1.00, 0.98, 0.98, 1.00, 1.08, 1.25, 1.38, 1.35, 1.25, 1.08, 0.90, 0.78],
    "spring": [0.86, 0.82, 0.79, 0.77, 0.77, 0.80, 0.88, 0.97, 1.03, 1.06, 1.08, 1.09,
               1.09, 1.08, 1.08, 1.08, 1.09, 1.12, 1.18, 1.20, 1.17, 1.10, 1.00, 0.92],
    "summer": [1.05, 1.00, 0.96, 0.93, 0.91, 0.90, 0.91, 0.93, 0.96, 0.98, 1.00, 1.02,
               1.03, 1.04, 1.05, 1.05, 1.04, 1.03, 1.03, 1.05, 1.08, 1.10, 1.10, 1.08],
}
SHAPES["summer_peak"] = SHAPES["summer"]
SHAPES["autumn"] = SHAPES["spring"]


def solar_shape(doy, clearness, lat=30.0):
    """Hourly clear-sky-weighted output (relative) from solar geometry."""
    decl = 23.45 * np.sin(np.radians(360 * (284 + doy) / 365))
    hour_angle = 15 * (H + 0.5 - 12)
    cosz = (np.sin(np.radians(lat)) * np.sin(np.radians(decl)) +
            np.cos(np.radians(lat)) * np.cos(np.radians(decl)) * np.cos(np.radians(hour_angle)))
    cosz = np.clip(cosz, 0, None)
    return clearness * cosz ** 0.8  # tracking-like flattening


def build(solar_cf_target=0.228, rooftop_cf_target=0.17, wind_new_cf=0.42, wind_ex_cf=0.24,
          hydro_cf_target=0.426):
    rows = []
    for name, (w, doy, dem, clear, wcf, hcf) in DAYS.items():
        shape = np.array(SHAPES[name]);  shape = shape / shape.mean()
        sol = solar_shape(doy, clear)
        wind = wcf * (1 + 0.30 * np.sin(2 * np.pi * (H - 11) / 24))  # afternoon/evening maximum
        for h in H:
            rows.append(dict(day=name, hour=int(h), weight=w, load=dem * shape[h],
                             solar=sol[h], wind=wind[h], hydro=hcf))
    df = pd.DataFrame(rows)
    wsum = (df.groupby("day").weight.first()).sum()
    assert wsum == 365
    def annual_mean(col):
        return (df[col] * df.weight).sum() / (24 * 365)
    df["load"] = df["load"] / annual_mean("load")  # mean hourly load = 1
    s = annual_mean("solar")
    df["solar_cf"] = df["solar"] * solar_cf_target / s
    df["rooftop_cf"] = df["solar"] * rooftop_cf_target / s
    wm = annual_mean("wind")
    df["wind_new_cf"] = (df["wind"] * wind_new_cf / wm).clip(upper=1)
    df["wind_ex_cf"] = (df["wind"] * wind_ex_cf / wm).clip(upper=1)
    hm = annual_mean("hydro")
    df["hydro_cf"] = df["hydro"] * hydro_cf_target / hm
    return df[["day", "hour", "weight", "load", "solar_cf", "rooftop_cf", "wind_new_cf", "wind_ex_cf", "hydro_cf"]]


if __name__ == "__main__":
    df = build()
    df.to_csv(DATA / "profiles.csv", index=False)
    w = df.weight
    print("annual mean load", (df.load * w).sum() / 8760)
    print("peak/mean", df.load.max())
    for c in ["solar_cf", "rooftop_cf", "wind_new_cf", "wind_ex_cf", "hydro_cf"]:
        print(c, round((df[c] * w).sum() / 8760, 3))
