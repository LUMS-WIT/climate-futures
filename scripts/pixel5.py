import json, numpy as np, rasterio, glob
from rasterio.features import geometry_mask
UP="/mnt/user-data/uploads/"
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
def tif(y,m): return glob.glob(f"{UP}*MOD_CMRSET_ETa_IBIS_{y}_{m:02d}.tif")[0]
with rasterio.open(tif(2015,1)) as s: T=s.transform; shape=s.shape
masks={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
def annual(y,months=range(1,13)):
    acc=np.zeros(shape,np.float32); ok=np.ones(shape,bool)
    for m in months:
        with rasterio.open(tif(y,m)) as s: a=s.read(1).astype("float32")
        ok&=a>0; acc+=a/100.0
    return np.where(ok,acc,np.nan)
KH=[4,5,6,7,8,9]
A={y:annual(y) for y in(2002,2004,2010,2015,2018)}
Kz={y:annual(y,KH) for y in(2002,2004,2010,2015,2018)}
out={}
for lab,D in(("annual",A),("kharif",Kz)):
    base=(D[2010]+D[2015])/2
    print(f"\n== {lab.upper()} pixel-level loss vs wet baseline (mean of 2010,2015) ==")
    for n,mk in masks.items():
        print(n)
        for y in(2002,2004,2018):
            ok=mk&np.isfinite(base)&np.isfinite(D[y])&(base>0)
            ch=100*(D[y][ok]/base[ok]-1)
            out[f"{lab}_{n}_{y}"]=dict(n=int(ok.sum()),median=float(np.median(ch)),p10=float(np.percentile(ch,10)),
                 share_lt_minus10=float((ch<-10).mean()*100),share_lt_minus20=float((ch<-20).mean()*100),share_gain=float((ch>0).mean()*100))
            d=out[f"{lab}_{n}_{y}"]
            print(f"  {y}: n={d['n']:,}  median {d['median']:+5.1f}%  worst-decile {d['p10']:+6.1f}%  share losing >10%: {d['share_lt_minus10']:4.1f}%  >20%: {d['share_lt_minus20']:4.1f}%  share gaining: {d['share_gain']:4.1f}%")
json.dump(out,open("pixel_results.json","w"))
# independent check of province annual totals via a different route (pixel stacks)
for n,mk in masks.items():
    for y in(2018,):
        v=A[y][mk&np.isfinite(A[y])]; print("check",n,y,"mean of per-pixel annual totals (all-12-month-valid px):",round(float(v.mean()),1))
