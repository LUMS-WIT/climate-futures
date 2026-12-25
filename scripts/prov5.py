import glob, json, numpy as np, rasterio
from rasterio.features import geometry_mask
UP="/mnt/user-data/uploads/"
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
YRS=[2002,2004,2010,2015,2018]; K=[4,5,6,7,8,9]; R=[10,11,12,1,2,3]
def tif(y,m): return glob.glob(f"{UP}*MOD_CMRSET_ETa_IBIS_{y}_{m:02d}.tif")[0]
with rasterio.open(tif(2015,1)) as s: T=s.transform; shape=s.shape
masks={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
SC=100.0
stack={}   # year -> (12,H,W) float32 mm
for y in YRS:
    arr=np.zeros((12,)+shape,np.float32)
    for m in range(1,13):
        with rasterio.open(tif(y,m)) as s: a=s.read(1).astype("float32")
        arr[m-1]=np.where(a>0,a/SC,np.nan)
    stack[y]=arr
    print(y,"max monthly mm",np.nanmax(arr),"mean valid px",np.isfinite(arr[6]).sum())
out={}
for n,mk in masks.items():
    out[n]={}
    for y in YRS:
        mm={m:float(np.nanmean(stack[y][m-1][mk])) for m in range(1,13)}
        out[n][y]=dict(monthly=mm,annual=float(np.mean(list(mm.values()))),
          kharif=float(np.mean([mm[m] for m in K])),rabi=float(np.mean([mm[m] for m in R])),
          annual_total=float(sum(mm.values())),
          nvalid=int(np.isfinite(stack[y][6][mk]).sum()))
for n in out:
    print("\n",n)
    for y in YRS:
        d=out[n][y]; print(f" {y} annual_total={d['annual_total']:7.1f} mm  kharif_mean={d['kharif']:6.1f} rabi_mean={d['rabi']:6.1f} nvalid={d['nvalid']}")
json.dump({n:{str(y):d for y,d in out[n].items()} for n in out},open("province_eta_5yr.json","w"))
np.savez_compressed("annual_px.npz",**{str(y):np.nanmean(np.where(np.isfinite(stack[y]).all(0),stack[y],np.nan),axis=0) if False else stack[y].mean(0) for y in YRS})
