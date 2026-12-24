"""Extract Pakistan's population (all variants) from UN World Population Prospects 2024.

The UN file covers every country and variant (~30+ MB compressed). This script streams it,
keeps only Pakistan (LocID 586), and saves a small CSV for the repo.

Usage:  python scripts/fetch_wpp_pakistan.py            # download from the UN
        python scripts/fetch_wpp_pakistan.py local.csv.gz  # use an already-downloaded copy
Writes: data/raw/wpp2024_pakistan.csv  (population in persons; growth rates printed for 2069-71)
"""
import csv
import gzip
import io
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "raw" / "wpp2024_pakistan.csv"
URL = ("https://population.un.org/wpp/assets/Excel%20Files/1_Indicator%20(Standard)/CSV_FILES/"
       "WPP2024_TotalPopulationBySex.csv.gz")
PAKISTAN = "586"
VARIANTS = {"Low", "Medium", "High"}


def open_source(arg):
    if arg:
        return gzip.open(arg, "rt", encoding="utf-8", errors="replace")
    raw = urllib.request.urlopen(URL, timeout=600)
    return io.TextIOWrapper(gzip.GzipFile(fileobj=raw), encoding="utf-8", errors="replace")


def main():
    rows = []
    with open_source(sys.argv[1] if len(sys.argv) > 1 else None) as fh:
        for r in csv.DictReader(fh):
            if r["LocID"] == PAKISTAN and r["Variant"] in VARIANTS:
                rows.append({"variant": r["Variant"], "year": int(r["Time"]),
                             "population": round(float(r["PopTotal"]) * 1000)})  # file is in thousands
    rows.sort(key=lambda r: (r["variant"], r["year"]))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["variant", "year", "population"])
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {OUT}")

    pop = {(r["variant"], r["year"]): r["population"] for r in rows}
    for v in ("Low", "Medium", "High"):
        g = ((pop[(v, 2070)] / pop[(v, 2069)] - 1) + (pop[(v, 2071)] / pop[(v, 2070)] - 1)) / 2
        print(f"  {v:>6}: 2070 = {pop[(v, 2070)]:,}  growth 2069-71 = {g:.4%}")


if __name__ == "__main__":
    main()
