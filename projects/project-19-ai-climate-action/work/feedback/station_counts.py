"""Open station data by country, for the presentation feedback 'why is data a bottleneck in Pakistan but not elsewhere?'.

Downloads NOAA's public station lists (no registration) and counts stations for Pakistan (PK), India (IN) and Germany (GM).
GHCN-Daily: stations with daily precipitation or maximum temperature reported in 2025 or later.
ISD: synoptic (hourly) stations whose last report is in the newest month of the station history file.
Run: python3 work/feedback/station_counts.py  (downloads about 50 MB to a temporary folder)
"""
import csv, os, tempfile, urllib.request
SRC = {"ghcnd-stations.txt": "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-stations.txt",
       "ghcnd-inventory.txt": "https://www.ncei.noaa.gov/pub/data/ghcn/daily/ghcnd-inventory.txt",
       "isd-history.csv": "https://www.ncei.noaa.gov/pub/data/noaa/isd-history.csv"}
AREA = {"PK": 796_100, "IN": 3_287_263, "GM": 357_680}  # km², World Bank surface area 2024 (AG.SRF.TOTL.K2), accessed 13 Dec 2026
tmp = tempfile.mkdtemp()
for f, u in SRC.items():
    urllib.request.urlretrieve(u, os.path.join(tmp, f))
inv = {}
for line in open(os.path.join(tmp, "ghcnd-inventory.txt")):
    p = line.split()
    if p[3] in ("PRCP", "TMAX") and int(p[5]) >= 2025:
        inv.setdefault(p[0][:2], set()).add(p[0])
isd = list(csv.DictReader(open(os.path.join(tmp, "isd-history.csv"))))
last = max(r["END"] for r in isd if r["END"])
print(f"ISD station history ends {last}")
print("country,ghcnd_all,ghcnd_recent,ghcnd_recent_per_100k_km2,isd_all,isd_active")
for c in AREA:
    allg = sum(1 for l in open(os.path.join(tmp, "ghcnd-stations.txt")) if l.startswith(c))
    rec = len(inv.get(c, ()))
    a = [r for r in isd if r["CTRY"] == c]
    act = [r for r in a if r["END"] >= last[:6] + "01"]
    print(f"{c},{allg},{rec},{100_000 * rec / AREA[c]:.1f},{len(a)},{len(act)}")
