import json, glob, numpy as np, rasterio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.patches import Rectangle, FancyBboxPatch
from rasterio.features import geometry_mask
UP="/mnt/user-data/uploads/"

# Deck palette
NAVY="#0a1f4d"; MIDBLUE="#4a7ba8"; LIGHTBLUE="#c9dde8"; WHITE="#ffffff"; SOFT="#e8eef5"
PUN="#5aa3f0"; SIN="#f29a4a"  # lighter for dark background
INK="#1a2a4a"; SUB="#6b7a95"; GRID="#2d4169"

plt.rcParams.update({
    "font.family":"DejaVu Sans","font.size":11,
    "axes.edgecolor":"#8899bb","axes.labelcolor":"#dde5f0","xtick.color":"#dde5f0","ytick.color":"#dde5f0",
    "axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":NAVY,"axes.facecolor":NAVY,
    "savefig.facecolor":NAVY,"text.color":"#f0f4fa"
})

# ========= FIG A: Four-panel map 2002, 2004, 2005, 2018 ==========
P=np.load("px7.npz")
g=json.load(open(UP+"7c34db1a-geoBoundaries-PAK-ADM1.geojson"))
geo={f["properties"]["shapeName"]:f["geometry"] for f in g["features"]}
tif=glob.glob(UP+"*MOD_CMRSET_ETa_IBIS_2015_07.tif")[0]
with rasterio.open(tif) as s: T=s.transform; shape=s.shape
masks={n:geometry_mask([geo[n]],out_shape=shape,transform=T,invert=True) for n in("Punjab","Sindh")}
ref=(P["kh2014"]+P["kh2015"])/2
allm=masks["Punjab"]|masks["Sindh"]

cmap=LinearSegmentedColormap.from_list("d",[SIN,"#f7c7a4","#2a3e65","#a8c8ec",PUN]); norm=TwoSlopeNorm(vmin=-40,vcenter=0,vmax=40)
f=4
H=(shape[0]//f)*f; Wd=(shape[1]//f)*f

fig=plt.figure(figsize=(14,8),dpi=180,facecolor=NAVY)
years=[2002,2004,2005,2018]
rains_p=[-41,-30,0,-13]; rains_s=[-73,-60,-47,-56]
ext=[T.c,T.c+Wd*T.a,T.f+H*T.e,T.f]
for i,y in enumerate(years):
    ax=fig.add_subplot(1,4,i+1)
    ch=100*(P[f"kh{y}"]/ref-1)
    c=np.where(allm&np.isfinite(ch),ch,np.nan)[:H,:Wd].reshape(H//f,f,Wd//f,f)
    with np.errstate(all="ignore"): cb=np.nanmean(c,axis=(1,3))
    ax.imshow(cb,extent=ext,cmap=cmap,norm=norm,interpolation="nearest")
    for n in("Punjab","Sindh"):
        geom=geo[n]; polys=[geom["coordinates"]] if geom["type"]=="Polygon" else geom["coordinates"]
        for p in polys:
            a=np.array(p[0]); ax.plot(a[:,0],a[:,1],color="#8ea5c8",lw=0.6,alpha=0.85)
    ax.set_xlim(ext[0]-0.5,ext[1]+0.3);ax.set_ylim(23.6,34.0);ax.set_aspect("equal")
    ax.set_xticks([]);ax.set_yticks([])
    for sp in ax.spines.values(): sp.set_visible(False)
    ax.set_title(str(y),fontsize=18,color="#f0f4fa",fontweight="bold",pad=6,loc="center")
    ax.text(0.5,-0.05,f"Rain: Punjab {rains_p[i]:+d}%  ·  Sindh {rains_s[i]:+d}%",ha="center",va="top",transform=ax.transAxes,fontsize=8.2,color="#9ab0d0")
fig.suptitle("Where crop water use fell in each drought year  ·  Kharif, vs 2014/15 average",fontsize=14,color="#f0f4fa",fontweight="bold",y=0.97,x=0.5)
# colour bar
cax=fig.add_axes([0.25,0.06,0.5,0.018])
cb=matplotlib.colorbar.ColorbarBase(cax,cmap=cmap,norm=norm,orientation="horizontal",extend="both")
cb.set_label("Change in Kharif ETa (%)",color="#c8d4e8",fontsize=9); cb.outline.set_edgecolor(NAVY)
cax.tick_params(colors="#c8d4e8",labelsize=8)
fig.text(0.5,0.015,"Pixel means over ~2 km blocks; irrigated canal commands only.  Source: CSIRO CMRSET ETa; geoBoundaries.",ha="center",fontsize=7.5,color="#7f93b5")
fig.subplots_adjust(left=0.01,right=0.99,top=0.9,bottom=0.12,wspace=0.05)
fig.savefig("deck_fig_fourmap.png",facecolor=NAVY); plt.close()

# ========= FIG B: Tail-end gradient ==========
rows=np.arange(shape[0]); lat=(T.f+(rows+0.5)*T.e)[:,None]*np.ones(shape)
PB=[(27.5,29.5,"S Punjab"),(29.5,31.0,"C-S Punjab"),(31.0,32.5,"C-N Punjab"),(32.5,34.0,"N Punjab")]
SB=[(23.5,25.5,"Lower Sindh"),(25.5,26.5,"L-C Sindh"),(26.5,27.5,"U-C Sindh"),(27.5,28.6,"Upper Sindh")]
def bandvals(mask,bands,year):
    ch=100*(P[f"kh{year}"]/ref-1); out=[]
    for a,b,_ in bands:
        ok=mask&np.isfinite(ch)&(lat>=a)&(lat<b); out.append(np.median(ch[ok]))
    return out
fig,axs=plt.subplots(1,2,figsize=(11,5),dpi=180,sharey=True,facecolor=NAVY)
yrs=[2002,2004,2005,2018]
palette=["#8ab4e8","#5aa3f0","#2b7bd0",PUN]  # 2018 = brightest
for ax,bands,prov,title in ((axs[0],PB[::-1],"Punjab","Punjab  ·  south → north"),(axs[1],SB,"Sindh","Sindh  ·  south → north")):
    ax.set_facecolor(NAVY)
    xs=np.arange(len(bands))
    for i,y in enumerate(yrs):
        v=bandvals(masks[prov],bands,y)
        ax.plot(xs,v,"o-",color=palette[i] if prov=="Punjab" else ["#f7bf8f","#f29a4a","#e07718",SIN][i],
                lw=2.4 if y==2018 else 1.3, markersize=8 if y==2018 else 5,
                label=str(y),alpha=1.0 if y==2018 else 0.75)
    ax.axhline(0,color="#5a6f90",lw=0.8)
    ax.set_xticks(xs); ax.set_xticklabels([b[2] for b in bands],fontsize=9,color="#dde5f0",rotation=0)
    ax.set_title(title,fontsize=12,color="#f0f4fa",fontweight="bold",pad=10,loc="left")
    ax.yaxis.grid(True,color=GRID,lw=0.6); ax.set_axisbelow(True)
    for sp in ("top","right"): ax.spines[sp].set_visible(False)
    ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
axs[0].set_ylabel("Median change in Kharif ETa (%)",fontsize=10,color="#c8d4e8")
axs[1].legend(frameon=False,loc="lower right",fontsize=9,labelcolor="#f0f4fa",ncol=4)
fig.suptitle("The burden sits at the tail end of the system",fontsize=14,color="#f0f4fa",fontweight="bold",y=0.98,x=0.11,ha="left")
fig.text(0.11,0.93,"Median pixel-level change by latitude band, vs 2014/15 Kharif average.",fontsize=9.5,color="#9ab0d0",ha="left")
fig.text(0.5,0.015,"Source: CSIRO CMRSET ETa, 500 m pixels within irrigated canal commands.",ha="center",fontsize=7.5,color="#7f93b5")
fig.tight_layout(rect=(0.02,0.04,0.98,0.90))
fig.savefig("deck_fig_gradient.png",facecolor=NAVY); plt.close()

# ========= FIG C: Kotri flows ==========
K={"2010-11":54.53,"2011-12":13.82,"2012-13":6.01,"2013-14":18.33,"2014-15":6.86,"2015-16":36.61,"2016-17":10.57,"2017-18":9.49,"2018-19":1.79,"2019-20":12.66}
fig,ax=plt.subplots(figsize=(10,4.8),dpi=180,facecolor=NAVY)
ax.set_facecolor(NAVY)
labels=list(K.keys()); vals=list(K.values())
colors=[SIN if l=="2018-19" else MIDBLUE for l in labels]
bars=ax.bar(range(len(vals)),vals,color=colors,edgecolor=NAVY,linewidth=2,width=0.7)
ax.axhline(10,color="#f0f4fa",lw=1.2,linestyle="--",alpha=0.7)
ax.text(len(vals)-0.4,10.6,"Sindh's position in Accord: 10 MAF min flow",fontsize=8.5,color="#dde5f0",ha="right",style="italic")
for i,v in enumerate(vals):
    ax.text(i,v+1,f"{v:.1f}",ha="center",va="bottom",fontsize=9,color="#f0f4fa",fontweight="bold" if labels[i]=="2018-19" else "normal")
ax.set_xticks(range(len(vals))); ax.set_xticklabels([l.replace("-20","-"+l[2:4]) for l in labels],rotation=30,ha="right",fontsize=9,color="#dde5f0")
ax.set_ylabel("Flow below Kotri Barrage (MAF)",fontsize=10,color="#c8d4e8")
ax.set_ylim(0,60); ax.yaxis.grid(True,color=GRID,lw=0.6); ax.set_axisbelow(True)
for sp in ("top","right"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.set_title("The delta gets what's left — and in 2018-19, almost nothing",fontsize=14,color="#f0f4fa",fontweight="bold",pad=10,loc="left")
fig.text(0.125,0.90,"Annual escapage below Kotri; 2018-19 was the lowest of the decade on record.",fontsize=9.5,color="#9ab0d0")
fig.text(0.5,0.02,"Source: Pakistan Statistical Year Book 2022, Table 1.19.",ha="center",fontsize=7.5,color="#7f93b5")
fig.tight_layout(rect=(0,0.04,1,0.88))
fig.savefig("deck_fig_kotri.png",facecolor=NAVY); plt.close()

# ========= FIG D: Same cut, different loss — redone in deck palette ==========
W={"Punjab":{2014:35.52,2015:33.16,2018:28.45},"Sindh":{2014:33.20,2015:32.88,2018:29.43}}
E=json.load(open("province_eta_7yr.json"))
dw={n:100*(W[n][2018]/np.mean([W[n][2014],W[n][2015]])-1) for n in W}
de={n:100*(E[n]["2018"]["kharif_total"]/np.mean([E[n]["2014"]["kharif_total"],E[n]["2015"]["kharif_total"]])-1) for n in W}
fig,ax=plt.subplots(figsize=(9,5.2),dpi=180,facecolor=NAVY); ax.set_facecolor(NAVY)
x=np.arange(2); bw=0.34
for i,(n,c) in enumerate((("Punjab",PUN),("Sindh",SIN))):
    v=[dw[n],de[n]]
    xs=x+(i-0.5)*(bw+0.04)
    ax.bar(xs,v,bw,color=c,edgecolor=NAVY,linewidth=2.5,label=n)
    for xi,vi in zip(xs,v): ax.text(xi,vi-0.9,f"{vi:+.1f}%",ha="center",va="top",fontsize=11.5,color="#f0f4fa",fontweight="bold")
ax.axhline(0,color="#5a6f90",lw=0.8)
ax.set_xticks(x); ax.set_xticklabels(["Canal water withdrawn\n(official records)","Crop water use\n(satellite ETa)"],fontsize=10.5,color="#f0f4fa")
ax.set_ylabel("Change: Kharif 2018 vs the 2014/15 average (%)",fontsize=10,color="#c8d4e8")
ax.set_ylim(-23,2); ax.yaxis.grid(True,color=GRID,lw=0.6); ax.set_axisbelow(True)
for sp in ("top","right"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False,loc="lower right",fontsize=11,labelcolor="#f0f4fa")
ax.set_title("Punjab's canal cut was larger — yet Sindh's crops lost more",fontsize=13.5,color="#f0f4fa",fontweight="bold",pad=10,loc="left")
fig.text(0.125,0.91,"Kharif season, April–September.  Reference = average of 2014 & 2015.",fontsize=9.5,color="#9ab0d0")
fig.text(0.5,0.02,"Sources: Pakistan Statistical Year Book 2022 Table 1.17; CSIRO CMRSET ETa.",ha="center",fontsize=7.5,color="#7f93b5")
fig.tight_layout(rect=(0,0.04,1,0.88))
fig.savefig("deck_fig_samecut.png",facecolor=NAVY); plt.close()

# ========= FIG E: Seven-year Kharif comparison ==========
Yr=["2002","2004","2005","2010","2014","2015","2018"]
em={n:np.mean([E[n][y]["kharif_total"] for y in Yr]) for n in("Punjab","Sindh")}
anom={n:[100*(E[n][y]["kharif_total"]/em[n]-1) for y in Yr] for n in em}
fig,ax=plt.subplots(figsize=(11,5.2),dpi=180,facecolor=NAVY); ax.set_facecolor(NAVY)
x=np.arange(7); bw=0.36
for i,(n,c) in enumerate((("Punjab",PUN),("Sindh",SIN))):
    xs=x+(i-0.5)*(bw+0.04); ax.bar(xs,anom[n],bw,color=c,edgecolor=NAVY,linewidth=2,label=n)
    for xi,vi in zip(xs,anom[n]): ax.text(xi,vi+(0.4 if vi>=0 else -0.4),f"{vi:+.0f}",ha="center",va="bottom" if vi>=0 else "top",fontsize=9,color="#f0f4fa")
ax.axhline(0,color="#5a6f90",lw=0.8)
# Highlight 2018
ax.axvspan(5.5,6.5,color="#f29a4a",alpha=0.08,zorder=0)
ax.set_xticks(x); ax.set_xticklabels(Yr,fontsize=11,color="#f0f4fa",fontweight="bold")
ax.set_ylabel("Kharif ETa vs the seven-year mean (%)",fontsize=10,color="#c8d4e8")
ax.set_ylim(-14,12); ax.yaxis.grid(True,color=GRID,lw=0.6); ax.set_axisbelow(True)
for sp in ("top","right"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False,loc="upper left",fontsize=11,labelcolor="#f0f4fa",ncol=2)
ax.set_title("Only in 2018 did Sindh's Kharif crops fall well below Punjab's",fontsize=13.5,color="#f0f4fa",fontweight="bold",pad=10,loc="left")
# annotate 2018 gap
ax.annotate("The 2018 gap",xy=(6.18,-10),xytext=(5.0,-12),fontsize=10,color=SIN,fontweight="bold",
            arrowprops=dict(arrowstyle="->",color=SIN,lw=1.3))
fig.text(0.125,0.91,"Rainfall failed for Sindh in 2002, 2004, 2005 and 2018 — but only 2018 shows the asymmetric gap.",fontsize=9.5,color="#9ab0d0")
fig.text(0.5,0.02,"Source: CSIRO CMRSET ETa, provincial means over irrigated canal commands.",ha="center",fontsize=7.5,color="#7f93b5")
fig.tight_layout(rect=(0,0.04,1,0.88))
fig.savefig("deck_fig_sevenyear.png",facecolor=NAVY); plt.close()

# ========= FIG F: People exposed =========
d=json.load(open("pop_exposure.json"))
fig,ax=plt.subplots(figsize=(9,5.2),dpi=180,facecolor=NAVY); ax.set_facecolor(NAVY)
Y=[2002,2004,2005,2018]; x=np.arange(4); bw=0.36
for i,(n,c) in enumerate((("Punjab",PUN),("Sindh",SIN))):
    pct=[100*d[f"all_{y}_{n}"]["lt20"]/d[f"all_{y}_{n}"]["pop_m"] for y in Y]
    mn =[d[f"all_{y}_{n}"]["lt20"] for y in Y]
    xs=x+(i-0.5)*(bw+0.04); ax.bar(xs,pct,bw,color=c,edgecolor=NAVY,linewidth=2,label=n)
    for xi,vi,m in zip(xs,pct,mn):
        ax.text(xi,vi+0.6,f"{vi:.0f}%",ha="center",va="bottom",fontsize=10,color="#f0f4fa",fontweight="bold")
        ax.text(xi,vi+2.4,f"{m:.1f}M",ha="center",va="bottom",fontsize=8.5,color="#9ab0d0")
ax.axvspan(2.5,3.5,color="#f29a4a",alpha=0.08,zorder=0)
ax.set_xticks(x); ax.set_xticklabels([str(y) for y in Y],fontsize=12,color="#f0f4fa",fontweight="bold")
ax.set_ylabel("Share of residents of irrigated areas (%)",fontsize=10,color="#c8d4e8")
ax.set_ylim(0,38); ax.yaxis.grid(True,color=GRID,lw=0.6); ax.set_axisbelow(True)
for sp in ("top","right"): ax.spines[sp].set_visible(False)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False,loc="upper left",fontsize=11,labelcolor="#f0f4fa")
ax.set_title("In 2018, 7.6 million people in Sindh's irrigated zone lost sharply",fontsize=13.5,color="#f0f4fa",fontweight="bold",pad=10,loc="left")
fig.text(0.125,0.91,"Residents living where Kharif crop water use fell by more than 20% vs the 2014/15 average.",fontsize=9.5,color="#9ab0d0")
fig.text(0.5,0.02,"Sources: WorldPop 2020 (modelled); CSIRO CMRSET ETa.  'Residents' includes towns and cities.",ha="center",fontsize=7.5,color="#7f93b5")
fig.tight_layout(rect=(0,0.04,1,0.88))
fig.savefig("deck_fig_population.png",facecolor=NAVY); plt.close()

# ========= FIG G: Conceptual buffer diagram ==========
fig,ax=plt.subplots(figsize=(11,5.5),dpi=180,facecolor=NAVY); ax.set_facecolor(NAVY)
ax.set_xlim(0,10); ax.set_ylim(0,6); ax.axis("off")
# river line
ax.plot([0.5,9.5],[3,3],color=MIDBLUE,lw=18,solid_capstyle="round",alpha=0.85,zorder=1)
ax.plot([0.5,9.5],[3,3],color="#a8c8ec",lw=10,solid_capstyle="round",alpha=0.6,zorder=2)
# Head → Tail labels
ax.text(0.5,4.3,"HEAD",fontsize=11,color="#9ab0d0",fontweight="bold")
ax.text(9.5,4.3,"TAIL (Arabian Sea)",fontsize=11,color="#9ab0d0",fontweight="bold",ha="right")
# PUNJAB box
from matplotlib.patches import FancyBboxPatch
p1=FancyBboxPatch((0.5,0.3),4.0,2.0,boxstyle="round,pad=0.08",fc=PUN,ec="none",alpha=0.22,zorder=0)
ax.add_patch(p1); ax.text(2.5,1.9,"PUNJAB",fontsize=15,color=PUN,fontweight="bold",ha="center")
ax.text(2.5,1.3,"Rain:  ~305 mm/year",fontsize=10,color="#f0f4fa",ha="center")
ax.text(2.5,0.85,"Groundwater:  pumped, depleting",fontsize=10,color="#f0f4fa",ha="center")
ax.text(2.5,0.55,"Buffer:  YES",fontsize=11,color=PUN,ha="center",fontweight="bold")
# SINDH box
p2=FancyBboxPatch((5.5,0.3),4.0,2.0,boxstyle="round,pad=0.08",fc=SIN,ec="none",alpha=0.22,zorder=0)
ax.add_patch(p2); ax.text(7.5,1.9,"SINDH",fontsize=15,color=SIN,fontweight="bold",ha="center")
ax.text(7.5,1.3,"Rain:  ~147 mm/year",fontsize=10,color="#f0f4fa",ha="center")
ax.text(7.5,0.85,"Groundwater:  saline, waterlogged",fontsize=10,color="#f0f4fa",ha="center")
ax.text(7.5,0.55,"Buffer:  LIMITED",fontsize=11,color=SIN,ha="center",fontweight="bold")
# Delta
ax.text(9.6,2.6,"◆ delta",fontsize=10,color="#a8c8ec",ha="right")
# Barrages
for xp,nm in ((1.5,"Jinnah"),(3.2,"Chashma"),(4.4,"Taunsa"),(5.4,"Guddu"),(6.6,"Sukkur"),(8.4,"Kotri")):
    ax.plot([xp,xp],[2.7,3.3],color="#f0f4fa",lw=2.2,solid_capstyle="round")
    ax.text(xp,3.65,nm,fontsize=7.8,color="#c8d4e8",ha="center",rotation=0)
ax.text(5,5.3,"THE INDUS SYSTEM:  WHO HAS A BUFFER WHEN THE RIVER RUNS LOW?",fontsize=14,color="#f0f4fa",fontweight="bold",ha="center")
ax.text(5,4.75,"Each province's capacity to absorb a canal shortfall is different.",fontsize=10.5,color="#9ab0d0",ha="center",style="italic")
fig.savefig("deck_fig_buffer.png",facecolor=NAVY); plt.close()

print("All deck figures created.")
