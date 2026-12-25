import geopandas as gpd, pandas as pd
from message_ix_models.util import package_data_path
from message_ix_models.model.water.data.pre_processing._pid_crosswalk import CROSSWALK

w = package_data_path("water")
adm1 = gpd.read_file(w/"delineation/raw/geoboundaries/geoBoundaries-PAK-ADM1_simplified.geojson")
adm2 = gpd.read_file(w/"delineation/raw/geoboundaries/geoBoundaries-PAK-ADM2_simplified.geojson")
bcu = gpd.read_file(w/"network/raw/Indus_bcu.shp"); bcu["node"] = bcu["PID"].map(CROSSWALK)

pj = adm1[adm1.shapeName == "Punjab"].union_all()
d = adm2[adm2.geometry.representative_point().within(pj)].copy().to_crs(6933)
d["area"] = d.geometry.area
ov = gpd.overlay(d[["shapeName","area","geometry"]], bcu.to_crs(6933)[["node","geometry"]], how="intersection")
ov["w"] = ov.geometry.area / ov["area"]
ov = ov[ov.node.astype(str).str.endswith("PAKISTAN")].groupby(["shapeName","node"], as_index=False).w.sum()
ov["w"] = ov.w / ov.groupby("shapeName").w.transform("sum")

c = pd.read_csv("NEST-Pakistan/NEST_IRB/data/raw_sources/ag_census_2024_table_8_11_punjab.csv")
c = c[c.admin_unit.str.endswith(" DISTRICT")].copy()
c["shapeName"] = (c.admin_unit.str.replace(" DISTRICT","",regex=False).str.title()
    .replace({"Sheikhupura":"Sheikhpura","Vehari":"Vihari","Chiniot":"Jhang","Nankana Sahib":"Sheikhpura"}))
cols = ["tubewells_electric","tubewells_solar","tubewells_diesel","tubewells_petrol","tubewells_others"]
c = c.groupby("shapeName", as_index=False)[cols].sum()

m = ov.merge(c, on="shapeName")
for k in cols: m[k] = m[k] * m.w
n = m.groupby("node")[cols].sum(); tot = n.sum(axis=1)
out = (n.div(tot, axis=0)*100).round(1)
out.columns = [x.replace("tubewells_","")+"_pct" for x in out.columns]
out["n_tubewells"] = tot.round(0)
out.reset_index().to_csv("project_outputs/node_census_shares.csv", index=False)
print(out)

fr = pd.read_csv(w/"crops/irrigation_electricity_fraction_IRB.csv").set_index("node")["fraction"]
cmp_ = out[["electric_pct"]].join((fr*100).rename("model_csv_fraction_pct"))
print("\nCensus grid-electric share vs the (unused) model CSV fraction:\n", cmp_)
cmp_.to_csv("project_outputs/validation_fraction_vs_census.csv")
