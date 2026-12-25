import json, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from rasterio.features import geometry_mask
import rasterio, glob
UP="/mnt/user-data/uploads/"
BLUE,ORANGE,INK,SUB,GRID="#257de0","#f47230","#191919","#666666","#e6e6e6"
plt.rcParams.update({"font.family":"DejaVu Sans","axes.edgecolor":"#bbbbbb","axes.labelcolor":SUB,"xtick.color":SUB,"ytick.color":SUB,"axes.spines.top":False,"axes.spines.right":False})
E=json.load(open("province_eta_7yr.json")); Rn=json.load(open("rain_irrigated_weighted.json"))
W={"Punjab":{2014:35.52,2015:33.16,2018:28.45},"Sindh":{2014:33.20,2015:32.88,2018:29.43}}
out={}
# ---- Fig A: same canal cut, different loss (Kharif 2018 vs mean 2014,2015)
dw={};de={}
for n in W:
    dw[n]=100*(W[n][2018]/np.mean([W[n][2014],W[n][2015]])-1)
    de[n]=100*(E[n]["2018"]["kharif_total"]/np.mean([E[n]["2014"]["kharif_total"],E[n]["2015"]["kharif_total"]])-1)
out["kharif_2018_vs_ref"]={n:dict(canal_pct=dw[n],eta_pct=de[n],ratio=de[n]/dw[n]) for n in W}
fig,ax=plt.subplots(figsize=(7,4.3),dpi=200)
x=np.arange(2);bw=0.34
for i,(n,c) in enumerate((("Punjab",BLUE),("Sindh",ORANGE))):
    v=[dw[n],de[n]]
    b=ax.bar(x+(i-0.5)*(bw+0.03),v,bw,color=c,label=n,edgecolor="white",linewidth=1.5)
    for xi,vi in zip(x+(i-0.5)*(bw+0.03),v): ax.text(xi,vi-0.7,f"{vi:.1f}%",ha="center",va="top",fontsize=10,color=INK,fontweight="bold")
ax.axhline(0,color="#999",lw=0.8)
ax.set_xticks(x);ax.set_xticklabels(["Canal water withdrawn\n(Kharif, Year Book)","Crop water use\n(Kharif ETa, satellite)"],fontsize=10,color=INK)
ax.set_ylabel("Change in Kharif 2018 vs the 2014 and 2015 average (%)",fontsize=9)
ax.set_ylim(-23,2);ax.yaxis.grid(True,color=GRID,lw=0.7);ax.set_axisbelow(True)
ax.legend(frameon=False,loc="lower right",fontsize=10)
ax.set_title("Punjab's canal cut was larger, but Sindh's crop water use fell more",fontsize=11.5,color=INK,loc="left",pad=10)
fig.text(0.01,0.01,"Sources: Pakistan Statistical Year Book Table 1.17; CSIRO CMRSET ETa. Kharif = April to September.",fontsize=7,color=SUB)
fig.tight_layout(rect=(0,0.03,1,1));fig.savefig("fig7_same_cut_different_loss.png");plt.close()
# ---- Fig B: seven-year Kharif ETa anomaly by province with rain anomaly in labels
Y=["2002","2004","2005","2010","2014","2015","2018"]
allY=[str(y) for y in range(2001,2019)]
rm={n:np.mean([Rn[n][y] for y in allY]) for n in("Punjab","Sindh")}
em={n:np.mean([E[n][y]["kharif_total"] for y in Y]) for n in("Punjab","Sindh")}
anom={n:[100*(E[n][y]["kharif_total"]/em[n]-1) for y in Y] for n in em}
ra={n:[100*(Rn[n][y]/rm[n]-1) for y in Y] for n in em}
out["kharif_anom_7yr"]=anom;out["rain_anom_7yr"]=ra
fig,ax=plt.subplots(figsize=(7.4,5.0),dpi=200);x=np.arange(7);bw=0.36
for i,(n,c) in enumerate((("Punjab",BLUE),("Sindh",ORANGE))):
    xs=x+(i-0.5)*(bw+0.03);ax.bar(xs,anom[n],bw,color=c,label=n,edgecolor="white",linewidth=1.5)
    for xi,vi in zip(xs,anom[n]): ax.text(xi,vi+(0.5 if vi>=0 else -0.5),f"{vi:+.0f}",ha="center",va="bottom" if vi>=0 else "top",fontsize=8,color=INK)
ax.axhline(0,color="#999",lw=0.8)
ax.set_xticks(x);ax.set_xticklabels([f"{y}\nrain\nP {ra['Punjab'][i]:+.0f}%\nS {ra['Sindh'][i]:+.0f}%".replace("-","\u2212") for i,y in enumerate(Y)],fontsize=8,color=INK)
ax.set_ylabel("Kharif ETa vs the seven-year mean (%)",fontsize=9)
ax.yaxis.grid(True,color=GRID,lw=0.7);ax.set_axisbelow(True);ax.set_ylim(-19,13)
ax.legend(frameon=False,loc="upper left",fontsize=10,ncol=2)
ax.set_title("Kharif crop water use by year: Sindh fell well below Punjab only in 2018",fontsize=11.5,color=INK,loc="left",pad=10)
fig.text(0.01,0.01,"Under each year: rainfall vs the 2001 to 2018 mean (P = Punjab, S = Sindh), CHIRPS, irrigated area. Seven years only.",fontsize=7,color=SUB)
fig.tight_layout(rect=(0,0.03,1,1));fig.savefig("fig8_seven_year_kharif.png");plt.close()
# ---- pixel-level and map
P=np.load("px7.npz")
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
tif=glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]
with rasterio.open(tif) as s: T=s.transform;shape=s.shape
masks={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
ref=(P["kh2014"]+P["kh2015"])/2
pix={}
for y in(2002,2004,2005,2010,2014,2018):
    ch=100*(P[f"kh{y}"]/ref-1)
    for n,mk in masks.items():
        ok=mk&np.isfinite(ch)&(ref>0); v=ch[ok]
        pix[f"{y}_{n}"]=dict(median=float(np.median(v)),lt10=float((v<-10).mean()*100),lt20=float((v<-20).mean()*100),gain=float((v>0).mean()*100),n=int(ok.sum()))
out["pixel_kharif_vs_ref"]=pix
ch=100*(P["kh2018"]/ref-1); allm=masks["Punjab"]|masks["Sindh"]
f=3;H=(shape[0]//f)*f;Wd=(shape[1]//f)*f
c=np.where(allm,ch,np.nan)[:H,:Wd].reshape(H//f,f,Wd//f,f)
with np.errstate(all="ignore"): cb=np.nanmean(c,axis=(1,3))
cmap=LinearSegmentedColormap.from_list("d",[ORANGE,"#f6c3a3","#f2f2f2","#a9cdf3",BLUE]);norm=TwoSlopeNorm(vmin=-40,vcenter=0,vmax=40)
ext=[T.c,T.c+Wd*T.a,T.f+H*T.e,T.f]
fig,ax=plt.subplots(figsize=(6.6,6.6),dpi=200)
im=ax.imshow(cb,extent=ext,cmap=cmap,norm=norm,interpolation="nearest")
for n in("Punjab","Sindh"):
    geom=geo[n];polys=[geom["coordinates"]] if geom["type"]=="Polygon" else geom["coordinates"]
    for p in polys:
        a=np.array(p[0]);ax.plot(a[:,0],a[:,1],color="#333",lw=0.8)
ax.set_xlim(ext[0],ext[1]);ax.set_ylim(23.8,34.0);ax.set_aspect("equal");ax.set_xticks([]);ax.set_yticks([])
for s in ax.spines.values(): s.set_visible(False)
ax.text(73.6,33.3,"PUNJAB",fontsize=10,color=INK,fontweight="bold",ha="center");ax.text(67.6,24.4,"SINDH",fontsize=10,color=INK,fontweight="bold",ha="center")
cbar=fig.colorbar(im,ax=ax,shrink=0.55,pad=0.01,extend="both");cbar.set_label("Change in Kharif ETa, 2018 vs 2014/2015 average (%)",fontsize=8,color=SUB)
cbar.ax.tick_params(labelsize=8)
ax.set_title("Where irrigated land lost crop water use in Kharif 2018",fontsize=11.5,color=INK,loc="left")
fig.text(0.02,0.015,"Pixel means over about 1.5 km blocks; canal-command areas only. Source: CSIRO CMRSET ETa; geoBoundaries.",fontsize=7,color=SUB)
fig.tight_layout(rect=(0,0.03,1,1));fig.savefig("fig9_map_kharif_2018.png");plt.close()
json.dump(out,open("findings7.json","w"),indent=1)
print(json.dumps(out["kharif_2018_vs_ref"],indent=1))
for k,v in pix.items(): print(k,{a:round(b,1) for a,b in v.items()})
