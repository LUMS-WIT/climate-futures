import json, glob, numpy as np, rasterio
from scipy.ndimage import uniform_filter
from rasterio.features import geometry_mask, rasterize
UP="/mnt/user-data/uploads/"
P=np.load("px7.npz"); pop=np.load("pop_on_eta_grid.npy").astype(np.float64)
with rasterio.open(glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]) as s: T=s.transform; shape=s.shape
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson")); geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
prov={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
ref=(P["kh2014"]+P["kh2015"])/2
rows=np.arange(shape[0]); lat=(T.f+(rows+0.5)*T.e)[:,None]*np.ones(shape)
area=(abs(T.a)*111.32*np.cos(np.radians(lat)))*(abs(T.e)*110.57)
K=11  # about 5 km window
dens5=uniform_filter(pop,size=K,mode="constant")*K*K/uniform_filter(area,size=K,mode="constant")/(K*K)
dens5=uniform_filter(pop,size=K,mode="constant")/uniform_filter(area,size=K,mode="constant")
print("share of people living in pixels whose 5 km neighbourhood is dense, by threshold (inside irrigated pixels)")
valid=np.isfinite(ref)
for th in(500,800,1000,1500,2000):
    print(f" >{th}/km2:",{n:round(100*pop[prov[n]&valid&(dens5>th)].sum()/pop[prov[n]&valid].sum(),1) for n in prov},"% urban-like")
json.dump({"ok":1},open("tmp.json","w")); np.save("dens5.npy",dens5.astype(np.float32))
