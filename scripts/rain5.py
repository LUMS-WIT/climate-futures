import csv, json, glob, numpy as np, rasterio
from rasterio.features import geometry_mask
UP="/mnt/user-data/uploads/"
F=UP+"62f38e5f-chirps20GlobalAnnualP05_bafc_ce1b_e8e3.csv"
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
tif=glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]
with rasterio.open(tif) as s: a=s.read(1); T=s.transform; shape=s.shape
valid=a>0
rows,cols=np.indices(shape); lon=T.c+(cols+0.5)*T.a; lat=T.f+(rows+0.5)*T.e
rows_=list(csv.reader(open(F)))[2:]
yrs=sorted({r[0][:4] for r in rows_}); print(yrs[0],yrs[-1],len(yrs))
cell={}  # (ilat,ilon)->{year:val}
for r in rows_:
    if r[3] in("","NaN"): continue
    la,lo=float(r[1]),float(r[2]); k=(int(round((la-23.525)/0.05)),int(round((lo-66.525)/0.05)))
    cell.setdefault(k,{})[r[0][:4]]=float(r[3])
res={}
for n in("Punjab","Sindh"):
    mk=geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True)&valid
    ii=np.floor((lat[mk]-23.5)/0.05).astype(int); jj=np.floor((lon[mk]-66.5)/0.05).astype(int)
    from collections import Counter
    w=Counter(zip(ii.tolist(),jj.tolist()))
    tot=sum(w.values()); miss=sum(v for k,v in w.items() if k not in cell)
    print(n,"irrigated px",tot,"in cells missing from CSV:",miss)
    res[n]={}
    for y in yrs:
        num=den=0
        for k,v in w.items():
            if k in cell and y in cell[k]: num+=v*cell[k][y]; den+=v
        res[n][y]=num/den if den else None
json.dump(res,open("rain_irrigated_weighted.json","w"))
for n in res:
    v={y:x for y,x in res[n].items() if x is not None}
    base=[x for y,x in v.items() if 2000<=int(y)<=2018]
    mean=np.mean(base); print(f"\n{n} irrigated-area-weighted rainfall, mean 2000-2018 = {mean:.1f} mm")
    for y in ("2002","2004","2010","2015","2018"): print(f"  {y}: {v[y]:6.1f} mm  ({100*(v[y]/mean-1):+.1f}% vs mean)  rank {sorted(base).index(v[y])+1} of {len(base)} (1=driest)")
