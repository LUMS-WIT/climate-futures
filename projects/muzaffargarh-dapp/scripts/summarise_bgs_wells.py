"""Summarise measured depth to water table in greater Muzaffargarh from the BGS well dataset.

Source: MacAllister, Krishan, Basharat & MacDonald (2021), "A century of groundwater
accumulation in Pakistan and northwest India" (dataset), BGS / NERC, Open Government Licence,
doi 10.5285/150c95f7-18bf-4f66-880b-8364b7257b26. File India_Pakistan_WL_NGDC.xlsx:
~68,800 October (post-monsoon) water-level readings, metres below ground level (WL_MBGL).

The district is approximated by a box between the Indus and Chenab (BOX below); a few wells
of neighbouring districts may fall inside it. Shares are shares of WELLS, not of land area.

Usage:  python scripts/summarise_bgs_wells.py                  # downloads the file (~2.8 MB)
        python scripts/summarise_bgs_wells.py local.xlsx       # use a downloaded copy
Writes: data/raw/bgs_wells_muzaffargarh_by_year.csv
Needs:  pandas, openpyxl
"""
import sys
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "bgs_wells_muzaffargarh_by_year.csv"
URL = ("https://webservices.bgs.ac.uk/accessions/download/167240"
       "?fileName=India_Pakistan_WL_NGDC.xlsx")
sys.path.insert(0, str(ROOT / "src"))
from mzg.config import load_spatial  # noqa: E402

BOX = load_spatial()["wells_box"]   # Muzaffargarh: 70.85-71.30 E, 29.40-30.80 N
WATERLOGGED_M = 1.5   # IWASRI: depth to water <= 1.5 m counts as waterlogged


def download_resumable(url, attempts=20):
    """The BGS server often drops the connection; resume with HTTP Range requests until complete."""
    import http.client
    data, expected = b"", None
    for _ in range(attempts):
        req = urllib.request.Request(url, headers={"Range": f"bytes={len(data)}-"} if data else {})
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                if expected is None:
                    expected = int(resp.headers.get("Content-Length") or 0)
                while True:
                    chunk = resp.read(65536)
                    if not chunk:
                        break
                    data += chunk
        except (http.client.IncompleteRead, OSError):
            pass
        if expected and len(data) >= expected:
            return data
    raise SystemExit(f"Download incomplete after {attempts} attempts ({len(data)} of {expected} bytes).")


def load(path=None):
    if path is None:
        path = ROOT / "data" / "raw" / "external" / "India_Pakistan_WL_NGDC.xlsx"
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(download_resumable(URL))
    df = pd.read_excel(path)
    df = df[pd.to_numeric(df["WL_MBGL"], errors="coerce").notna()].copy()
    df["WL_MBGL"] = df["WL_MBGL"].astype(float)
    # DATE is read as a date by openpyxl, or as an Excel serial day number from other exports
    serial = pd.to_numeric(df["DATE"], errors="coerce")
    df["date"] = pd.to_datetime(df["DATE"].where(serial.isna()), errors="coerce").fillna(
        pd.to_datetime(serial, unit="D", origin="1899-12-30"))
    df["year"] = df["date"].dt.year
    return df


def main():
    df = load(sys.argv[1] if len(sys.argv) > 1 else None)
    box = df[df["LONG"].between(*BOX["lon"]) & df["LAT"].between(*BOX["lat"])]
    rows = []
    for year, g in box.groupby("year"):
        d = g["WL_MBGL"]
        rows.append({
            "year": year, "wells": len(d),
            "median_m": round(d.median(), 2),
            "p25_m": round(d.quantile(0.25), 2), "p75_m": round(d.quantile(0.75), 2),
            "share_below_1_5m": round((d <= WATERLOGGED_M).mean(), 3),
            "share_below_3m": round((d <= 3.0).mean(), 3),
        })
    out = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT, index=False)
    print(f"{len(box)} readings, {box['OW_ID'].nunique()} wells in box -> {OUT}")
    print(out.to_string(index=False))
    recent = out[out["wells"] >= 50].tail(5)
    if len(recent) >= 2:
        slope = pd.Series(recent["median_m"].values, index=recent["year"]).pipe(
            lambda s: (s.iloc[-1] - s.iloc[0]) / (s.index[-1] - s.index[0]))
        print(f"Median change over last {len(recent)} well-covered years: {slope:+.3f} m/yr (positive = deepening)")


if __name__ == "__main__":
    main()
