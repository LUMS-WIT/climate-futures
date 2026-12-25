import glob, json, numpy as np, rasterio
from rasterio.features import geometry_mask
UP="/mnt/user-data/uploads/"
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
YRS=[2002,2004,2005,2010,2014,2015,2018]; K=[4,5,6,7,8,9]; R=[10,11,12,1,2,3]
def tif(y,m): return glob.glob(f"{UP}*MOD_CMRSET_ETa_IBIS_{y}_{m:02d}.tif")[0]
with rasterio.open(tif(2015,1)) as s: T=s.transform; shape=s.shape
masks={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
out={n:{} for n in masks}; px={}
for y in YRS:
    ann=np.zeros(shape,np.float32); kh=np.zeros(shape,np.float32); rb=np.zeros(shape,np.float32)
    ok=np.ones(shape,bool); mm={n:{} for n in masks}
    for m in range(1,13):
        with rasterio.open(tif(y,m)) as s: a=s.read(1).astype("float32")
        v=a>0; ok&=v; e=np.where(v,a/100.0,0).astype(np.float32)
        ann+=e
        if m in K: kh+=e
        if m in R: rb+=e
        for n,mk in masks.items(): mm[n][m]=float(a[mk&v].mean()/100.0)
    for n in masks:
        d=mm[n]; out[n][str(y)]=dict(monthly=d,annual_total=sum(d.values()),kharif_total=sum(d[m] for m in K),rabi_total=sum(d[m] for m in R))
    px[f"ann{y}"]=np.where(ok,ann,np.nan); px[f"kh{y}"]=np.where(ok,kh,np.nan); px[f"rb{y}"]=np.where(ok,rb,np.nan)
    print(y,{n:round(out[n][str(y)]["annual_total"],1) for n in masks})
json.dump(out,open("province_eta_7yr.json","w"))
np.savez_compressed("px7.npz",**px)
