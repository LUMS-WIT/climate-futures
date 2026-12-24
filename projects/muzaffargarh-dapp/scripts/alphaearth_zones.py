"""AlphaEarth spatial assessment of greater Muzaffargarh (Google Earth Engine).

What it does
------------
1. Zones: k-means clustering of the 2023 AlphaEarth Foundations annual embeddings
   (GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL: 64 values per 10 m pixel, unit-length vectors).
2. Interpreting the zones: each zone is cross-tabulated with ESA WorldCover 2021 land cover and
   JRC Global Surface Water occurrence, so zones are labelled from independent data, not by eye.
   (Embedding dimensions have no meaning on their own.)
3. Flood change: cosine similarity between a pixel's 2021 and 2022 embeddings (dot product of
   unit vectors). Low similarity = the land surface changed that year; 2022 was the flood year.
   2021 vs 2023 is also computed to see what persisted after the flood.

District: FAO GAUL 2015 level-2 polygon "Muzaffargarh" = the pre-2022 district (incl. Kot Addu).

Before the first run (once):  earthengine authenticate      (opens a browser sign-in)
Usage:  python scripts/alphaearth_zones.py [--project mzg-dapp] [--k 5]
Writes: outputs/figures/alphaearth_zones_2023.png, alphaearth_change_2021_2022.png,
        alphaearth_panel.png; outputs/tables/alphaearth_zone_stats.csv
"""
import argparse
import io
import urllib.request
from pathlib import Path

import ee
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
FIGS, TABLES = ROOT / "outputs" / "figures", ROOT / "outputs" / "tables"

EMBEDDINGS = "GOOGLE/SATELLITE_EMBEDDING/V1/ANNUAL"
WORLDCOVER = "ESA/WorldCover/v200"          # 2021, 10 m
SURFACE_WATER = "JRC/GSW1_4/GlobalSurfaceWater"
GAUL2 = "FAO/GAUL/2015/level2"            # deprecated in EE but kept on purpose: it has the pre-2022 (unsplit) district
STATS_SCALE = 100                          # m; enough for district-level shares
import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "src"))
from mzg.config import load_spatial  # noqa: E402

SPATIAL = load_spatial()
CRS = SPATIAL["utm_crs"]                   # metric projection, so the 100 m scale is a true 100 m
WC_CLASSES = {10: "tree", 20: "shrub", 30: "grass", 40: "cropland", 50: "built-up", 60: "bare/sparse",
              80: "water", 90: "wetland"}
ZONE_COLOURS = ["#2a9d8f", "#e9c46a", "#f4a261", "#e76f51", "#264653", "#8ab17d", "#9b5de5", "#577590"]


def district():
    fc = ee.FeatureCollection(GAUL2).filter(ee.Filter.And(
        ee.Filter.eq("ADM0_NAME", SPATIAL["country"]), ee.Filter.eq("ADM2_NAME", SPATIAL["gaul_level2"])))
    if fc.size().getInfo() == 0:
        raise SystemExit(f"{SPATIAL['gaul_level2']} not found in FAO GAUL level 2; check config/district.yaml spatial.")
    return fc.geometry()


def embedding(year, aoi):
    return (ee.ImageCollection(EMBEDDINGS).filterDate(f"{year}-01-01", f"{year + 1}-01-01")
            .filterBounds(aoi).mosaic().clip(aoi))


def similarity(a, b):
    return a.multiply(b).reduce(ee.Reducer.sum()).rename("similarity")


def thumbnail(image, aoi, vis, path, outline=True):
    """Download a PNG of an image clipped to the district, with the boundary drawn on top."""
    img = image.visualize(**vis)
    if outline:
        border = ee.Image().byte().paint(ee.FeatureCollection([ee.Feature(aoi)]), 1, 2).visualize(palette=["000000"])
        img = img.blend(border)
    url = img.getThumbURL({"region": aoi.bounds(), "dimensions": 1400, "format": "png"})
    data = urllib.request.urlopen(url, timeout=300).read()
    path.write_bytes(data)
    return plt.imread(io.BytesIO(data))


def zone_stats(zones, aoi, k, sim_flood, sim_after):
    """Area, WorldCover mix, water occurrence and similarity for each zone."""
    wc = ee.Image(ee.ImageCollection(WORLDCOVER).first()).select("Map")
    occ = ee.Image(SURFACE_WATER).select("occurrence").unmask(0)
    combo = zones.multiply(1000).add(wc).rename("combo")
    hist = combo.reduceRegion(ee.Reducer.frequencyHistogram(), aoi, STATS_SCALE, crs=CRS,
                              maxPixels=1e9).get("combo").getInfo()
    # true area per zone (pixel counts are only used for land-cover shares)
    area_groups = (ee.Image.pixelArea().addBands(zones.rename("zone"))
                   .reduceRegion(ee.Reducer.sum().group(groupField=1, groupName="zone"),
                                 aoi, STATS_SCALE, crs=CRS, maxPixels=1e9).get("groups").getInfo())
    areas = {g["zone"]: g["sum"] / 1e6 for g in area_groups}

    per_zone = (ee.Image.cat(occ.rename("water_occ"), sim_flood.rename("sim_flood"), sim_after.rename("sim_after"))
                .addBands(zones.rename("zone"))
                .reduceRegion(ee.Reducer.mean().repeat(3).group(groupField=3, groupName="zone"),
                              aoi, STATS_SCALE, crs=CRS, maxPixels=1e9).get("groups").getInfo())
    means = {g["zone"]: g["mean"] for g in per_zone}

    rows = []
    for z in range(k):
        counts = {int(key) % 1000: v for key, v in hist.items() if int(key) // 1000 == z}
        n = sum(counts.values())
        mix = {WC_CLASSES.get(c, f"class{c}"): cnt / n for c, cnt in counts.items()} if n else {}
        top = sorted(mix.items(), key=lambda kv: -kv[1])[:3]
        m = means.get(z, [np.nan] * 3)
        rows.append({
            "zone": z + 1,
            "area_km2": round(areas.get(z, 0.0), 0),
            "main_land_cover": ", ".join(f"{name} {share:.0%}" for name, share in top),
            **{f"share_{name}": round(share, 3) for name, share in mix.items()},
            "mean_water_occurrence_pct": round(m[0], 1),
            "mean_similarity_2021_2022": round(m[1], 3),
            "mean_similarity_2021_2023": round(m[2], 3),
        })
    df = pd.DataFrame(rows).fillna(0)
    df["area_share"] = (df["area_km2"] / df["area_km2"].sum()).round(3)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default="mzg-dapp", help="Google Cloud project registered for Earth Engine")
    ap.add_argument("--k", type=int, default=5, help="number of zones")
    args = ap.parse_args()

    ee.Initialize(project=args.project)
    aoi = district()
    print(f"District area (GAUL): {aoi.area(maxError=100).getInfo() / 1e6:,.0f} km2")

    e21, e22, e23 = (embedding(y, aoi) for y in (2021, 2022, 2023))

    # 1. zones from 2023 embeddings
    training = e23.sample(region=aoi, scale=30, numPixels=8000, seed=42, geometries=False)
    clusterer = ee.Clusterer.wekaKMeans(args.k, seed=42).train(training)
    zones = e23.cluster(clusterer).rename("zone")

    # 3. change
    sim_flood, sim_after = similarity(e21, e22), similarity(e21, e23)

    # 2. statistics
    stats = zone_stats(zones, aoi, args.k, sim_flood, sim_after)
    TABLES.mkdir(parents=True, exist_ok=True)
    FIGS.mkdir(parents=True, exist_ok=True)
    stats.to_csv(TABLES / "alphaearth_zone_stats.csv", index=False)
    pd.set_option("display.width", 200)
    print(stats[["zone", "area_km2", "area_share", "main_land_cover", "mean_water_occurrence_pct",
                 "mean_similarity_2021_2022", "mean_similarity_2021_2023"]].to_string(index=False))

    q = sim_flood.reduceRegion(ee.Reducer.percentile([5, 25, 50]), aoi, STATS_SCALE, crs=CRS,
                               maxPixels=1e9).getInfo()
    print("Similarity 2021-2022 percentiles (p5, p25, p50):", {k: round(v, 3) for k, v in q.items()})
    lo, hi = q["similarity_p5"], q["similarity_p50"]

    # figures
    palette = ZONE_COLOURS[:args.k]
    z_img = thumbnail(zones, aoi, {"min": 0, "max": args.k - 1, "palette": palette},
                      FIGS / "alphaearth_zones_2023.png")
    c_img = thumbnail(sim_flood, aoi, {"min": lo, "max": hi, "palette": ["#b2182b", "#f4a582", "#f7f7f7"]},
                      FIGS / "alphaearth_change_2021_2022.png")

    fig, axes = plt.subplots(1, 2, figsize=(13, 8), constrained_layout=True)
    axes[0].imshow(z_img)
    axes[0].set_title("Zones from AlphaEarth embeddings, 2023 (k-means)")
    axes[0].legend(handles=[Patch(color=palette[i], label=f"Zone {r.zone}: {r.main_land_cover}")
                            for i, r in stats.iterrows()], loc="lower left", fontsize=8, framealpha=0.9)
    axes[1].imshow(c_img)
    axes[1].set_title("Change 2021 → 2022 (flood year): low embedding similarity = changed surface")
    sm = plt.cm.ScalarMappable(cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "c", ["#b2182b", "#f4a582", "#f7f7f7"]), norm=plt.Normalize(lo, hi))
    fig.colorbar(sm, ax=axes[1], shrink=0.6, label="cosine similarity of 2021 and 2022 embeddings")
    for ax in axes:
        ax.axis("off")
    fig.suptitle("Greater Muzaffargarh (pre-2022 district) — Google DeepMind AlphaEarth Foundations "
                 "Satellite Embedding V1", fontsize=11)
    fig.savefig(FIGS / "alphaearth_panel.png", dpi=150)
    plt.close(fig)
    print("Figures:", FIGS / "alphaearth_panel.png")
    slide_figure(z_img, c_img, stats, palette, lo, hi)


def zone_name(r):
    """Plain-language zone name from the WorldCover mix (rule-based, so it is traceable)."""
    g = lambda k: r.get(k, 0) or 0  # noqa: E731
    if g("share_water") > 0.15:
        return "Riverine (kacha) belt"
    if g("share_built-up") > 0.08:
        return "Orchards & settlements"
    if g("share_bare/sparse") > 0.10:
        return "Thal-edge cropland"
    if g("share_cropland") > 0.90:
        return "Intensive canal cropland"
    return "Canal cropland"


def slide_figure(z_img, c_img, stats, palette, lo, hi):
    """Large-type version for the presentation (outputs/figures/slides/fig_alphaearth.png)."""
    out = FIGS / "slides"
    out.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"font.size": 19, "figure.facecolor": "#FBFBF8", "savefig.facecolor": "#FBFBF8"})
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 7.2))  # shown 1150 px wide: 19 pt ~ 24 px
    axes[0].imshow(z_img)
    axes[0].set_title("Land-surface zones, 2023", fontsize=23)
    axes[0].legend(handles=[Patch(color=palette[i], label=f"{zone_name(r)} ({r.area_share:.0%})")
                            for i, r in stats.iterrows()], loc="lower right", fontsize=19, framealpha=0.95,
                   title="zone (share of area)", title_fontsize=19, bbox_to_anchor=(1.08, 0.0))
    axes[1].imshow(c_img)
    axes[1].set_title("Change 2021 → 2022 (flood)", fontsize=23)
    sm = plt.cm.ScalarMappable(cmap=matplotlib.colors.LinearSegmentedColormap.from_list(
        "c", ["#b2182b", "#f4a582", "#f7f7f7"]), norm=plt.Normalize(lo, hi))
    cb = fig.colorbar(sm, ax=axes[1], shrink=0.6, pad=0.02)
    cb.set_label("2021 vs 2022 similarity\n(red = surface changed)", fontsize=19)
    for ax in axes:
        ax.axis("off")
    fig.subplots_adjust(left=0.01, right=0.93, top=0.92, bottom=0.13, wspace=0.12)
    fig.text(0.01, 0.012, "Source: AlphaEarth Satellite Embedding V1 (k-means, k = 5); names from ESA WorldCover 2021;"
             "\nboundary FAO GAUL 2015 (pre-2022 district)", fontsize=18, color="#5B6475")
    fig.savefig(out / "fig_alphaearth.png", dpi=150)
    plt.close(fig)
    print("Slide figure:", out / "fig_alphaearth.png")


if __name__ == "__main__":
    main()
