"""Use the AlphaEarth zones inside the model: satellite-measured 2022 flood impact on cropland.

For each AlphaEarth zone (same k-means as alphaearth_zones.py), measure how much WorldCover cropland
changed between 2021 and 2022 (cosine similarity of the yearly embeddings below a threshold), then
the district-wide share of cropland that changed. That share becomes a satellite-based flood shock
(crop area multiplier = 1 - share) in config/scenarios.yaml -> stress_tests -> flood_2022_satellite,
next to the statistics-based flood analogue.

Threshold: a pixel "changed" if its 2021-22 similarity is below the district's 5th percentile
(also reported for the 10th percentile and for the change that persisted into 2023).

Usage:  python scripts/alphaearth_flood_exposure.py [--project mzg-dapp] [--k 5]
Writes: outputs/tables/alphaearth_flood_exposure.csv, updates config/scenarios.yaml
"""
import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.stdout.reconfigure(encoding="utf-8")

import ee  # noqa: E402
import pandas as pd  # noqa: E402

import alphaearth_zones as az  # noqa: E402  (same boundary, embeddings and clustering)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="mzg-dapp")
    ap.add_argument("--k", type=int, default=5)
    args = ap.parse_args()
    ee.Initialize(project=args.project)

    aoi = az.district()
    e21, e22, e23 = (az.embedding(y, aoi) for y in (2021, 2022, 2023))
    training = e23.sample(region=aoi, scale=30, numPixels=8000, seed=42, geometries=False)
    zones = e23.cluster(ee.Clusterer.wekaKMeans(args.k, seed=42).train(training)).rename("zone")
    sim22, sim23 = az.similarity(e21, e22), az.similarity(e21, e23)

    q = sim22.reduceRegion(ee.Reducer.percentile([5, 10]), aoi, az.STATS_SCALE, crs=az.CRS,
                           maxPixels=1e9).getInfo()
    p5, p10 = q["similarity_p5"], q["similarity_p10"]
    crop = ee.Image(ee.ImageCollection(az.WORLDCOVER).first()).select("Map").eq(40)
    area = ee.Image.pixelArea()
    bands = ee.Image.cat(
        area.updateMask(crop).rename("crop"),
        area.updateMask(crop.And(sim22.lt(p5))).rename("crop_changed_p5"),
        area.updateMask(crop.And(sim22.lt(p10))).rename("crop_changed_p10"),
        area.updateMask(crop.And(sim22.lt(p5)).And(sim23.lt(p5))).rename("crop_changed_persisting"),
    ).unmask(0)
    groups = bands.addBands(zones).reduceRegion(
        ee.Reducer.sum().repeat(4).group(groupField=4, groupName="zone"),
        aoi, 30, crs=az.CRS, maxPixels=1e10).get("groups").getInfo()

    stats = pd.read_csv(ROOT / "outputs" / "tables" / "alphaearth_zone_stats.csv")
    rows = []
    for g in groups:
        z = g["zone"] + 1
        c, c5, c10, cp = (v / 1e4 for v in g["sum"])
        label = stats.loc[stats["zone"] == z, "main_land_cover"].iat[0] if (stats["zone"] == z).any() else ""
        rows.append({"zone": z, "land_cover": label, "cropland_ha": round(c),
                     "changed_2022_p5_ha": round(c5), "changed_2022_p10_ha": round(c10),
                     "changed_and_persisting_2023_ha": round(cp),
                     "share_changed_p5": round(c5 / c, 3) if c else 0})
    df = pd.DataFrame(rows).sort_values("zone")
    tot = df[["cropland_ha", "changed_2022_p5_ha", "changed_2022_p10_ha", "changed_and_persisting_2023_ha"]].sum()
    share5, share10 = tot["changed_2022_p5_ha"] / tot["cropland_ha"], tot["changed_2022_p10_ha"] / tot["cropland_ha"]
    df["share_of_district_changed_cropland"] = (df["changed_2022_p5_ha"] / tot["changed_2022_p5_ha"]).round(3)
    df.to_csv(ROOT / "outputs" / "tables" / "alphaearth_flood_exposure.csv", index=False)
    pd.set_option("display.width", 220)
    print(df.to_string(index=False))
    print(f"\nThresholds: p5 = {p5:.3f}, p10 = {p10:.3f} (2021-22 similarity)")
    print(f"District cropland changed in 2022: {share5:.1%} (p5), {share10:.1%} (p10); "
          f"persisting into 2023: {tot['changed_and_persisting_2023_ha'] / tot['cropland_ha']:.1%}")

    # write the satellite-based flood shock into scenarios.yaml (text edit keeps the comments)
    mult = round(1 - share5, 3)
    from mzg.config import config_dir_default
    path = config_dir_default() / "scenarios.yaml"
    text = path.read_text(encoding="utf-8")
    block = (f"  flood_2022_satellite:\n"
             f"    note: \"AlphaEarth 2021-22 embedding change on WorldCover cropland: {share5:.1%} of cropland changed "
             f"(similarity < district p5 = {p5:.3f}); written by scripts/alphaearth_flood_exposure.py\"\n"
             f"    years: [2030]\n"
             f"    shock: {{crops.wheat.area_ha: {mult}, crops.rice.area_ha: {mult}, crops.maize.area_ha: {mult}, "
             f"crops.sugarcane.area_ha: {mult}}}\n")
    if "flood_2022_satellite:" in text:
        text = re.sub(r"  flood_2022_satellite:\n(?:    .*\n)+", block, text)
    else:
        text = text.replace("  drought_then_flood:\n", block + "  drought_then_flood:\n")
    path.write_text(text, encoding="utf-8")
    print(f"Wrote stress test flood_2022_satellite (crop area x {mult}) to {path}")


if __name__ == "__main__":
    main()
