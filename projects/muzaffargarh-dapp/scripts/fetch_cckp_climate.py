"""Extract CMIP6 projections for greater Muzaffargarh from the World Bank CCKP data files.

Why this script exists
----------------------
The CCKP API (cckpapi.worldbank.org) returns Pakistan only at national level; its Punjab /
district geocodes return no data. CCKP also publishes the underlying global 0.25-degree
ensemble files (NetCDF) on a public S3 bucket. This script reads just the rows of those files
that cover the district (HTTP range requests, ~100 KB per file instead of ~4 MB) and averages
the grid cells inside a box around the district.

What it computes
----------------
For tas (mean temperature, degC), pr (precipitation, mm), hd35 / hd40 (days > 35 / 40 degC):
  - anomaly vs 1995-2014 for 2020-39, 2040-59, 2060-79, SSP2-4.5 and SSP5-8.5,
    ensemble median, p10 and p90
  - the 1995-2014 historical baseline (median)
Each value is a cos(latitude)-weighted mean over the box, plus the single grid point nearest
Muzaffargarh city as a check.

Limitation: the box is a rectangle, not the district polygon (rivers form the real boundary).

Usage:  python scripts/fetch_cckp_climate.py
Writes: data/raw/cckp_cmip6_muzaffargarh.csv
Needs:  numpy only (the NetCDF-3 header is parsed by hand below).
"""
import csv
import struct
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "cckp_cmip6_muzaffargarh.csv"
BASE = "https://wbg-cckp.s3.amazonaws.com/data/cmip6-x0.25/"

import sys  # noqa: E402

sys.path.insert(0, str(ROOT / "src"))
from mzg.config import load_spatial  # noqa: E402

_SP = load_spatial()
BOX = _SP["climate_box"]          # Muzaffargarh: grid centres 29.00-30.75 N, 70.75-71.50 E (32 cells)
CITY = tuple(_SP["city"])         # district HQ, for the nearest-point check

VARIABLES = ["tas", "pr", "hd35", "hd40"]
SCENARIOS = ["ssp245", "ssp585"]
PERIODS = ["2020-2039", "2040-2059", "2060-2079"]
STATS = ["median", "p10", "p90"]


def file_url(var, product, scenario, period, stat):
    return (f"{BASE}{var}/ensemble-all-{scenario}/{product}-{var}-annual-mean_cmip6-x0.25_"
            f"ensemble-all-{scenario}_climatology_{stat}_{period}.nc")


# ---------------------------------------------------------------- HTTP range reads
def get_bytes(url, start, end, tries=5):
    """Download bytes start..end (inclusive) of a file, retrying on network errors."""
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"Range": f"bytes={start}-{end}"})
            return urllib.request.urlopen(req, timeout=180).read()
        except Exception:  # noqa: BLE001 - retry any network error
            if attempt == tries - 1:
                raise
            time.sleep(3)


# ---------------------------------------------------------------- minimal NetCDF-3 reader
# NetCDF "classic" files start with a header listing dimensions, attributes and, for each
# variable, its dimensions, type and byte offset. Data are stored big-endian, row by row.
NC_TYPES = {1: (">i1", 1), 2: ("S1", 1), 3: (">i2", 2), 4: (">i4", 4), 5: (">f4", 4), 6: (">f8", 8)}


class _Header:
    def __init__(self, data):
        self.d, self.p = data, 0

    def int32(self):
        v = struct.unpack(">i", self.d[self.p:self.p + 4])[0]
        self.p += 4
        return v

    def name(self):
        n = self.int32()
        s = self.d[self.p:self.p + n].decode("latin1")
        self.p += (n + 3) // 4 * 4          # names are padded to 4 bytes
        return s

    def attributes(self):
        self.int32()                        # tag (attribute list or absent)
        out = {}
        for _ in range(self.int32()):
            key, nc_type, count = self.name(), self.int32(), self.int32()
            dtype, size = NC_TYPES[nc_type]
            raw = self.d[self.p:self.p + count * size]
            self.p += (count * size + 3) // 4 * 4
            out[key] = raw.decode("latin1") if nc_type == 2 else np.frombuffer(raw, dtype)
        return out


def read_header(url):
    """Return {variable: {'dims': [(name, size)], 'type': int, 'offset': int, 'attrs': {}}}."""
    data = get_bytes(url, 0, 65535)
    if data[:3] != b"CDF":
        raise ValueError(f"Not a NetCDF-3 file: {url}")
    version = data[3]                       # 1 = 32-bit offsets, 2 = 64-bit offsets
    h = _Header(data)
    h.p = 4
    h.int32()                               # number of records (unused)
    h.int32()                               # dimension list tag
    dims = [(h.name(), h.int32()) for _ in range(h.int32())]
    h.attributes()                          # global attributes (unused)
    h.int32()                               # variable list tag
    variables = {}
    for _ in range(h.int32()):
        name = h.name()
        dim_ids = [h.int32() for _ in range(h.int32())]
        attrs = h.attributes()
        nc_type = h.int32()
        h.int32()                           # vsize (unused)
        fmt, width = (">q", 8) if version == 2 else (">i", 4)
        offset = struct.unpack(fmt, data[h.p:h.p + width])[0]
        h.p += width
        variables[name] = {"dims": [dims[i] for i in dim_ids], "type": nc_type,
                           "offset": offset, "attrs": attrs}
    return variables


def read_1d(url, var):
    n = var["dims"][0][1]
    dtype, size = NC_TYPES[var["type"]]
    return np.frombuffer(get_bytes(url, var["offset"], var["offset"] + n * size - 1), dtype).astype(float)


def read_lat_rows(url, var, i0, i1):
    """Rows i0..i1 of a (time=1, lat, lon) variable, as a 2-D array."""
    n_lon = var["dims"][-1][1]
    dtype, size = NC_TYPES[var["type"]]
    start = var["offset"] + i0 * n_lon * size
    end = var["offset"] + (i1 + 1) * n_lon * size - 1
    rows = np.frombuffer(get_bytes(url, start, end), dtype).astype(float).reshape(i1 - i0 + 1, n_lon)
    rows[rows > 1e19] = np.nan              # fill value for missing cells
    return rows


# ---------------------------------------------------------------- extraction
def main():
    jobs = [(v, "anomaly", s, p, st) for v in VARIABLES for s in SCENARIOS for p in PERIODS for st in STATS]
    jobs += [(v, "climatology", "historical", "1995-2014", "median") for v in VARIABLES]

    # the grid is the same in every file, so read lat/lon once
    first = file_url(*jobs[0])
    hdr = read_header(first)
    lat, lon = read_1d(first, hdr["lat"]), read_1d(first, hdr["lon"])
    lat_idx = np.where((lat >= BOX["lat"][0]) & (lat <= BOX["lat"][1]))[0]
    lon_idx = np.where((lon >= BOX["lon"][0]) & (lon <= BOX["lon"][1]))[0]
    city_i, city_j = int(np.argmin(abs(lat - CITY[0]))), int(np.argmin(abs(lon - CITY[1])))
    i0, i1 = min(lat_idx.min(), city_i), max(lat_idx.max(), city_i)
    weights = np.cos(np.deg2rad(lat[lat_idx]))[:, None] * np.ones((len(lat_idx), len(lon_idx)))
    print(f"Box: {len(lat_idx)} x {len(lon_idx)} cells, lat {lat[lat_idx].min()}-{lat[lat_idx].max()}, "
          f"lon {lon[lon_idx].min()}-{lon[lon_idx].max()}; city point {lat[city_i]}, {lon[city_j]}")

    def extract(job):
        try:
            return _extract(job)
        except Exception as err:  # noqa: BLE001 - record and continue
            # e.g. some historical hot-day files are NetCDF-4 (HDF5), which this reader cannot parse
            return {"variable": job[0], "product": job[1], "scenario": job[2], "period": job[3],
                    "stat": job[4], "error": str(err)[:120], "url": file_url(*job)}

    def _extract(job):
        var, product, scenario, period, stat = job
        url = file_url(*job)
        v = read_header(url)[f"{product}-{var}-annual-mean"]
        rows = read_lat_rows(url, v, i0, i1)
        box = rows[lat_idx - i0][:, lon_idx]
        ok = np.isfinite(box)
        units = v["attrs"].get("units", "")
        return {
            "variable": var, "product": product, "scenario": scenario, "period": period, "stat": stat,
            "units": units.strip() if isinstance(units, str) else "",
            "box_mean": round(float((box * weights)[ok].sum() / weights[ok].sum()), 3),
            "city_point": round(float(rows[city_i - i0, city_j]), 3),
            "box_min": round(float(np.nanmin(box)), 3),
            "box_max": round(float(np.nanmax(box)), 3),
            "accessed": date.today().isoformat(),
            "url": url,
        }

    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(extract, jobs))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    fields = list(next(r for r in results if "error" not in r)) + ["error"]
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fields, restval="")
        writer.writeheader()
        writer.writerows(results)

    failed = [r for r in results if r.get("error")]
    print(f"{len(results) - len(failed)} values -> {OUT}")
    for r in failed:
        print(f"  not read: {r['variable']} {r['scenario']} {r['period']} {r['stat']}: {r['error']}")
    for r in results:
        if r["variable"] == "tas" and r["stat"] == "median" and not r.get("error"):
            print(f"  tas {r['scenario']:>10} {r['period']}: box {r['box_mean']:+.2f}  city {r['city_point']:+.2f} {r['units']}")


if __name__ == "__main__":
    main()
