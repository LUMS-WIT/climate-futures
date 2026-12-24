"""Satellite cross-checks (blurb: "satellite data cross-checks crop and groundwater estimates").

1. Cropland area: ESA WorldCover 2021 (10 m, Sentinel-1/2 based) cropland inside the district
   boundary, compared with the Crop Reporting Service and Agricultural Census 2024 areas.
2. GRACE / GRACE-FO terrestrial water storage, as a REGIONAL check only (instructor: GRACE's
   ~300 km resolution cannot resolve a district). Province-mean trend in cm of water per year,
   compared with the storage change implied by the model's groundwater trends.

Usage:  python scripts/satellite_checks.py [--project mzg-dapp]
Writes: outputs/tables/satellite_checks.csv, outputs/tables/grace_monthly.csv,
        outputs/figures/grace_regional.png
"""
import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.stdout.reconfigure(encoding="utf-8")

import ee  # noqa: E402
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from mzg import load_config  # noqa: E402
from mzg.config import load_spatial  # noqa: E402

GRACE = "NASA/GRACE/MASS_GRIDS_V04/MASCON_CRI"   # JPL RL06.3 mascons, CRI-filtered, lwe_thickness in cm
WORLDCOVER = "ESA/WorldCover/v200"


def trend_cm_per_year(df, start, end):
    d = df[(df["date"] >= start) & (df["date"] < end)]
    t = (d["date"] - d["date"].min()).dt.days / 365.25
    slope = np.polyfit(t, d["lwe_cm"], 1)[0]
    return slope, len(d)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="mzg-dapp")
    args = ap.parse_args()
    sp = load_spatial()
    cfg = load_config()
    ee.Initialize(project=args.project)

    gaul2 = ee.FeatureCollection("FAO/GAUL/2015/level2").filter(ee.Filter.And(
        ee.Filter.eq("ADM0_NAME", sp["country"]), ee.Filter.eq("ADM2_NAME", sp["gaul_level2"]))).geometry()
    gaul1 = ee.FeatureCollection("FAO/GAUL/2015/level1").filter(ee.Filter.And(
        ee.Filter.eq("ADM0_NAME", sp["country"]), ee.Filter.eq("ADM1_NAME", sp["gaul_level1"]))).geometry()

    # 1. cropland area
    wc = ee.Image(ee.ImageCollection(WORLDCOVER).first()).select("Map")
    crop_m2 = ee.Image.pixelArea().updateMask(wc.eq(40)).reduceRegion(
        ee.Reducer.sum(), gaul2, 30, crs=sp["utm_crs"], maxPixels=1e10).getInfo()["area"]
    gaul_km2 = gaul2.area(maxError=100).getInfo() / 1e6
    crop_ha = crop_m2 / 1e4
    official_km2 = cfg["district"]["area_km2"]
    crop_ha_scaled = crop_ha * official_km2 / gaul_km2
    model_cropped_ha = sum(c["area_ha"] for c in cfg["district"]["crops"].values())
    rows = [
        {"check": "WorldCover 2021 cropland (net area), GAUL polygon", "value": round(crop_ha), "unit": "ha"},
        {"check": f"... scaled to official district area ({official_km2} vs GAUL {gaul_km2:.0f} km2)",
         "value": round(crop_ha_scaled), "unit": "ha"},
        {"check": "Agricultural Census 2024 cultivated area (net)", "value": 610474, "unit": "ha"},
        {"check": "Crop Reporting Service total cropped area 2021-22 (gross)", "value": 728000, "unit": "ha"},
        {"check": "Agricultural Census 2024 cropped area (gross)", "value": 1044191, "unit": "ha"},
        {"check": "Model crop areas (gross, config/district.yaml)", "value": round(model_cropped_ha), "unit": "ha"},
        {"check": "Implied cropping intensity: CRS gross / satellite net", "value": round(728000 / crop_ha_scaled, 2), "unit": "-"},
        {"check": "Implied cropping intensity: census gross / satellite net", "value": round(1044191 / crop_ha_scaled, 2), "unit": "-"},
        {"check": "Census's own intensity (gross / net)", "value": 1.71, "unit": "-"},
    ]

    # 2. GRACE regional trend
    col = ee.ImageCollection(GRACE).select("lwe_thickness")

    def province_mean(img):
        v = img.reduceRegion(ee.Reducer.mean(), gaul1, 50000, maxPixels=1e9).get("lwe_thickness")
        return ee.Feature(None, {"t": img.get("system:time_start"), "lwe": v})
    feats = col.map(province_mean).filter(ee.Filter.notNull(["lwe"])).getInfo()["features"]
    g = pd.DataFrame([{"date": pd.to_datetime(f["properties"]["t"], unit="ms"), "lwe_cm": f["properties"]["lwe"]}
                      for f in feats]).sort_values("date")
    g.to_csv(ROOT / "outputs" / "tables" / "grace_monthly.csv", index=False)
    for label, a, b in (("GRACE 2002-2017", "2002-01-01", "2017-07-01"),
                        ("GRACE-FO 2018-2024", "2018-06-01", "2025-01-01"),
                        ("Full record 2002-2024", "2002-01-01", "2025-01-01"),
                        ("2007-2019 (period of the ADB district trend)", "2007-01-01", "2020-01-01")):
        s, n = trend_cm_per_year(g, a, b)
        rows.append({"check": f"GRACE {sp['gaul_level1']} province-mean storage trend, {label} ({n} months)",
                     "value": round(s, 2), "unit": "cm water / yr"})
    sy = cfg["district"]["groundwater"]["specific_yield"]
    obs = cfg["district"]["groundwater"]["observed_trend_m_per_year"]
    rows.append({"check": "District storage change implied by observed trend (0.06 m/yr x Sy), 2007-19",
                 "value": round(-obs * sy * 100, 2), "unit": "cm water / yr"})
    rows.append({"check": "District storage change implied by model 2023+ decline (~0.37 m/yr x Sy)",
                 "value": round(-0.37 * sy * 100, 2), "unit": "cm water / yr"})

    out = pd.DataFrame(rows)
    out.to_csv(ROOT / "outputs" / "tables" / "satellite_checks.csv", index=False)
    pd.set_option("display.width", 200, "display.max_colwidth", 95)
    print(out.to_string(index=False))

    fig, ax = plt.subplots(figsize=(10, 3.8), constrained_layout=True)
    ax.plot(g["date"], g["lwe_cm"], lw=1, color="#1b6ca8")
    ax.plot(g["date"], g["lwe_cm"].rolling(12, min_periods=6, center=True).mean(), lw=2.2, color="black",
            label="12-month mean")
    ax.set_ylabel("Water storage anomaly, cm")
    ax.set_title(f"GRACE/GRACE-FO terrestrial water storage, {sp['gaul_level1']} province mean (regional check only)")
    ax.legend()
    fig.savefig(ROOT / "outputs" / "figures" / "grace_regional.png", dpi=150)
    print("Figure:", ROOT / "outputs" / "figures" / "grace_regional.png")


if __name__ == "__main__":
    main()
