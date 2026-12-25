import json, glob, numpy as np, rasterio
from rasterio.features import geometry_mask, rasterize
UP="/mnt/user-data/uploads/"
P=np.load("px7.npz"); pop=np.load("pop_on_eta_grid.npy").astype(np.float64)
with rasterio.open(glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]) as s: T=s.transform; shape=s.shape
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson")); geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
prov={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
ref=(P["kh2014"]+P["kh2015"])/2
rows=np.arange(shape[0]); lat=(T.f+(rows+0.5)*T.e)[:,None]*np.ones(shape)
area=(abs(T.a)*111.32*np.cos(np.radians(lat)))*(abs(T.e)*110.57)   # km2 per pixel
dens=pop/area
out={}
def stats(mask,ch,w):
    ok=mask&np.isfinite(ch)&(w>0); p=w[ok]; c=ch[ok]
    return dict(pop_m=p.sum()/1e6, wmean=float((p*c).sum()/p.sum()), lt10=float(p[c<-10].sum()/1e6), lt20=float(p[c<-20].sum()/1e6))
for rural,label in((False,"all people in irrigated pixels"),(True,"excluding dense urban pixels (>1000/km2)")):
    w=np.where(dens<1000,pop,0) if rural else pop
    print("\n==",label)
    for y in(2002,2004,2005,2018):
        ch=100*(P[f"kh{y}"]/ref-1)
        for n,mk in prov.items():
            d=stats(mk,ch,w); out[f"{'rural' if rural else 'all'}_{y}_{n}"]=d
            print(f" {y} {n:6}: people in command {d['pop_m']:5.1f}M | pop-weighted mean change {d['wmean']:+5.1f}% | lose>10%: {d['lt10']:5.1f}M ({100*d['lt10']/d['pop_m']:4.1f}%) | lose>20%: {d['lt20']:5.1f}M ({100*d['lt20']/d['pop_m']:4.1f}%)")
json.dump(out,open("pop_exposure.json","w"),indent=1)
# district table for 2018 (excluding dense urban)
gd=json.load(open(UP+"62755d8d-geoBoundaries-PAK-ADM2_simplified.geojson"))["features"]
ids=rasterize([(f["geometry"],i+1) for i,f in enumerate(gd)],out_shape=shape,transform=T,fill=0,dtype="int32")
names=[f["properties"]["shapeName"] for f in gd]
w=np.where(dens<1000,pop,0); ch=100*(P["kh2018"]/ref-1); ok=np.isfinite(ch)&(w>0)&(ids>0)
tot=np.bincount(ids[ok],weights=w[ok],minlength=len(gd)+1); l20=np.bincount(ids[ok&(ch<-20)],weights=w[ok&(ch<-20)],minlength=len(gd)+1)
l10=np.bincount(ids[ok&(ch<-10)],weights=w[ok&(ch<-10)],minlength=len(gd)+1)
# province of each district = majority province mask
rowsd=[]
for i,nm in enumerate(names,1):
    m=ids==i
    pr="Punjab" if (m&prov["Punjab"]).sum()>(m&prov["Sindh"]).sum() and (m&prov["Punjab"]).sum()>0 else ("Sindh" if (m&prov["Sindh"]).sum()>0 else "other")
    if tot[i]>20000 and pr!="other": rowsd.append((nm,pr,tot[i],l10[i],l20[i]))
for pr in("Sindh","Punjab"):
    r=[x for x in rowsd if x[1]==pr]
    print(f"\n{pr} districts, Kharif 2018 (people in irrigated, non-dense pixels): top 8 by people losing >20%")
    for nm,_,t,a,b in sorted(r,key=lambda x:-x[4])[:8]: print(f"  {nm:20} {t/1e3:7.0f}k in command | >10%: {100*a/t:4.0f}% | >20%: {b/1e3:6.0f}k ({100*b/t:4.0f}%)")
json.dump([dict(name=n,prov=p,pop=t,lt10=a,lt20=b) for n,p,t,a,b in rowsd],open("district_exposure_2018.json","w"))
