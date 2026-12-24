"""Paper figures: key figure and Figures 1-4.  Run:  python scripts/7_paper_figures.py  (needs matplotlib)
The plotted values are the project report's tables (see Supplementary Tables S2-S4), typed in below."""
import os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "figures"); os.makedirs(OUT, exist_ok=True)
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
plt.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':8.5})
INK,SEC,GR='#191919','#666666','#E4E4E4'; BL,OR,AQ='#257de0','#f47230','#00b894'
S=['Gwadar','Thar','Soon Valley']; CF=['A','B1','B2','B3','B4','C']
def clean(ax,g='x'):
    ax.set_axisbelow(True); ax.grid(axis=g,color=GR,lw=.6)
    for s in('top','right','bottom','left'): ax.spines[s].set_visible(False)
    ax.tick_params(length=0,colors=SEC,labelsize=8)
def hd(f,x,h,s,y=.955,d=.055):
    f.text(x,y,h,fontsize=10,weight='bold',color=INK,va='center'); f.text(x,y-d,s,fontsize=8,color=SEC,va='center')
# Fig 1
f=plt.figure(figsize=(7.2,3.3),dpi=300); a=f.add_axes([.115,.2,.32,.6]); b=f.add_axes([.53,.2,.46,.6])
H={'Running':([94,60,51],BL),'Stopped: frost':([6,18,36],'#9aa3ad'),'Stopped: air too dry':([.4,22,14],OR)}
L=[0,0,0]
for k,(v,c) in H.items():
    a.barh([2,1,0],v,.5,left=L,color=c,edgecolor='white',lw=1.2,label=k)
    for y,x,l in zip([2,1,0],v,L):
        if x>=6: a.text(l+x/2,y,f'{x}%',ha='center',va='center',fontsize=7 if x<8 else 8.2,color='white' if c==BL else INK,weight='bold')
    L=[p+q for p,q in zip(L,v)]
clean(a); a.grid(False); a.set_yticks([2,1,0],S); a.tick_params(axis='y',labelsize=9,labelcolor=INK); a.set_xticks([]); a.set_xlim(0,101)
a.legend(loc='upper center',bbox_to_anchor=(.42,-.01),ncol=3,frameon=False,fontsize=7.4,handlelength=.9,handleheight=.9,columnspacing=.9,handletextpad=.4)
W=[[18.9,15.9,5.9,3.6],[9.9,5.3,1.5,3.0],[7.0,2.8,.9,3.2]]; Q=[[.16,.17,.27,.001],[.28,.44,.55,.04],[.35,.58,.61,.005]]
x=0; tx=[];tl=[]
for i in range(3):
    for j in range(4):
        w=W[i][j]; b.bar(x,w*Q[i][j],.74,color=BL); b.bar(x,w*(1-Q[i][j]),.74,bottom=w*Q[i][j],color='#b5d3f5')
        b.text(x,w+.35,f'{w:.1f}',ha='center',fontsize=8.2,color=INK,weight='bold'); tx.append(x); tl.append(['A','B4','B3','C'][j]); x+=1
    b.text(x-2.5,21.6,S[i],ha='center',fontsize=9,color=INK,weight='bold'); x+=.7
clean(b,'y'); b.set_xticks(tx,tl); b.tick_params(axis='x',labelsize=8.5,labelcolor=INK); b.set_ylim(0,23); b.set_yticks([0,5,10,15,20])
hd(f,.005,'Frost and dry air stop the machine','Share of hours, 2020–2024, grid machine'); hd(f,.5,'Water made per device','Litres per day; dark = within published lab range')
f.savefig(OUT+'/f1.png',facecolor='white')
# range charts
def rng(ax,D,col,log,fmt,lab):
    y=20; ty=[];tl=[]
    for i in range(3):
        ax.text(-.005,y+.15,S[i],transform=ax.get_yaxis_transform(),ha='right',va='center',fontsize=9,weight='bold',color=INK); y-=1
        for j in range(6):
            l,m,h=D[i][j]; ax.plot([l,h],[y,y],color=col,lw=2.6,alpha=.38,solid_capstyle='round',zorder=2); ax.plot(m,y,'o',ms=6.2,color=col,mec='white',mew=.8,zorder=4)
            ax.text(1.01,y,fmt(m),transform=ax.get_yaxis_transform(),va='center',fontsize=8,color=INK); ty.append(y);tl.append(lab[j]); y-=1
        y-=.35
    clean(ax); ax.set_xscale('log'); ax.set_yticks(ty,tl); ax.tick_params(axis='y',labelsize=7.8,labelcolor=INK); ax.set_ylim(y+.6,20.6); ax.minorticks_off()
LB=['Grid (A)','Grid + solar (B1)','Grid + solar + battery (B2)','Solar only (B3)','Solar + battery (B4)','Silica gel (C)']
C=[[(19.3,48.3,84.7),(12,42.2,72.9),(12.5,37.8,63.9),(22.4,63.5,101.7),(12.5,36.7,63.2),(26.9,73,151)],
[(26.4,68.2,120.4),(19.3,68,125.2),(23.1,73.9,142.9),(76.8,228.4,738.8),(34,106.6,152.7),(31.6,88.9,208.7)],
[(32.9,86.5,145.1),(25.8,87.6,153.1),(32.9,103.7,188.5),(129,386.1,1141.2),(61.9,195.8,235.1),(29.8,83.3,180.5)]]
f=plt.figure(figsize=(7.2,4.5),dpi=300); a=f.add_axes([.24,.075,.69,.80]); rng(a,C,OR,1,lambda v:f'Rs {int(v+.5)}',LB)
a.axvspan(10,31.6,color='#ededed',zorder=0); a.axvline(14.2,color=INK,lw=1.3,ls=(0,(3,2)),zorder=3); a.set_xlim(8.5,1300); a.set_xticks([10,30,100,300,1000],['Rs 10','30','100','300','1,000'])
a.text(15,20.25,'delivered bottled water: Rs 14 (grey band: Rs 10–32)',fontsize=7.8,color=INK,va='center')
hd(f,.005,'No option reaches the bottled-water price in the central case','Cost per litre, log scale. Dot: central estimate. Bar: all-optimistic case to low-water case',.965,.04); f.savefig(OUT+'/f2.png',facecolor='white')
G=[[(.38,.58,1.03),(.25,.37,.66),(.10,.14,.25),(.06,.08,.14),(.03,.045,.08),(.24,.28,.58)],[(.25,.37,.61),(.20,.29,.49),(.13,.19,.33),(.16,.23,.75),(.08,.11,.16),(.16,.19,.46)],[(.27,.40,.61),(.21,.31,.49),(.17,.25,.40),(.23,.33,.97),(.12,.18,.22),(.14,.17,.36)]]
f=plt.figure(figsize=(7.2,4.5),dpi=300); a=f.add_axes([.24,.075,.69,.80]); rng(a,G,AQ,1,lambda v:f'{v:.3f}' if v<.05 else f'{v:.2f}',LB)
a.axvspan(.0025,.0033,color='#d5d5d5',zorder=0); a.set_xlim(.002,1.3); a.set_xticks([.003,.01,.03,.1,.3,1],['0.003','0.01','0.03','0.1','0.3','1'])
a.text(.0037,20.25,'seawater desalination at Gwadar, electricity only: about 0.003',fontsize=7.8,color=INK,va='center')
hd(f,.005,'Solar power helps, but does not close the gap with desalination','kg CO₂e per litre, log scale. Dot: central estimate. Bar: high-water to low-water case',.965,.04); f.savefig(OUT+'/f3.png',facecolor='white')
# Fig 4
P,F='#cfeae0','#f6d2d2'
g={0:['ffpp','ffpp','ffpp','fppp','ffpp','ffpp'],1:['fpfp','fpfp','fpfp','fpff','fpfp','ffpp'],2:['fpfp','fpfp','fpfp','fpff','fpfp','ffpp']}
f=plt.figure(figsize=(7.2,4.9),dpi=300); a=f.add_axes([.01,.02,.43,.79]); b=f.add_axes([.735,.045,.225,.765])
y=20
for i in range(3):
    a.text(0,y,S[i],fontsize=9,weight='bold',color=INK,va='center'); y-=1
    for j in range(6):
        a.text(.12,y,['Grid (A)','Grid+solar (B1)','…+battery (B2)','Solar only (B3)','Solar+batt. (B4)','Silica gel (C)'][j],fontsize=7.4,color=INK,va='center')
        for k,c in enumerate(g[i][j]):
            base=(j==0 and k==3); a.add_patch(Rectangle((1.75+k*.82,y-.44),.78,.88,fc='#ededed' if base else(P if c=='p' else F)))
            a.text(2.14+k*.82,y,'baseline' if base else('pass' if c=='p' else 'fail'),ha='center',va='center',fontsize=6.6 if base else 7.4,color=SEC if base else('#0b5e45' if c=='p' else '#8f1f1f'),weight='normal' if base or c=='p' else 'bold')
        y-=1
    y-=.35
for k,t in enumerate(['Cost','Evidence','Reliability','Climate']): a.text(2.14+k*.82,20.1,t,ha='center',va='center',fontsize=7.6,weight='bold',color=INK)
a.set_xlim(0,5.05); a.set_ylim(y+.6,20.7); a.axis('off')
M=[[('Restore desalination plant',.69,0),('Dam pipelines',.69,0),('Delivered bottled water',.56,0),('Rooftop rainwater',.53,0),('AWH: grid',.28,1),('AWH: solar + battery',.25,1)],
[('Repair and fund RO plants',.69,0),('Naukot–Mithi pipeline',.69,0),('Rainwater (roofs, ponds)',.59,0),('Delivered bottled water',.47,0),('AWH: grid / grid + solar',.22,1),('AWH: solar + battery',.16,1)],
[('Regulated groundwater',.75,0),('Protect springs and lakes',.66,0),('Rooftop rainwater',.59,0),('Delivered bottled water',.56,0),('AWH: grid',.22,1),('AWH: silica gel',.12,1)]]
y=20; ty=[];tl=[]
for i in range(3):
    b.text(-.86,y,S[i],fontsize=9,weight='bold',color=INK,va='center',clip_on=False); y-=1
    for n,v,k in M[i]:
        b.barh(y,v,.66,color=OR if k else BL); b.text(v+.015,y,f'{v:.2f}',va='center',fontsize=7.6,color=INK); ty.append(y);tl.append(n); y-=1
    y-=.35
clean(b); b.grid(False); b.set_yticks(ty,tl); b.tick_params(axis='y',labelsize=7.6,labelcolor=INK); b.set_xticks([]); b.set_xlim(0,.85); b.set_ylim(y+.6,20.7)
hd(f,.005,'Every option fails the cost gate','Four pass/fail tests, none can offset another',.965,.038); hd(f,.5,'AWH ranks last among safe options','Score 0–1, equal weights, team judgement; orange = AWH',.965,.038)
f.savefig(OUT+'/f4.png',facecolor='white')

# ---------- key figure ----------
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family':['Liberation Sans','DejaVu Sans'],'font.size':9})
INK,SEC,GR='#191919','#666666','#E4E4E4'; BL,OR,DK='#257de0','#f47230','#191919'
sites=['Gwadar','Thar','Soon Valley']; subs=['humid coast','hot desert','cool inland valley']
W=[(11.3,18.9,25.6),(4.9,9.9,13.4),(3.7,7.0,9.5)]; need=[3*7.08,3*5.70,3*5.77]
C=[(12.5,36.7,63.2),(19.3,68.0,125.2),(29.8,83.3,180.5)]
cfg=['solar + battery','grid + solar','solar-heated silica gel']
do=['Power and maintain\nthe desalination plant','Repair the broken\nwater-treatment plants','Regulate pumping and\nharvest rainwater']
f=plt.figure(figsize=(7.2,3.95),dpi=300)
a=f.add_axes([.125,.2,.275,.64]); b=f.add_axes([.45,.2,.30,.64]); c=f.add_axes([.785,.2,.21,.64])
y=[2,1,0]
for ax in(a,b,c): ax.set_ylim(-.55,2.8)
for ax,D,col in((a,W,BL),(b,C,OR)):
    ax.set_axisbelow(True); ax.grid(axis='x',color=GR,lw=.6)
    for s in('top','right','bottom'): ax.spines[s].set_visible(False)
    ax.spines['left'].set_color('#999'); ax.tick_params(length=0,colors=SEC,labelsize=8); ax.set_yticks([])
    for yy,(l,m,h) in zip(y,D):
        ax.barh(yy,m,.34,color=col,zorder=2)
        ax.plot([l,h],[yy,yy],color=DK,lw=1.1,zorder=4)
        for e in(l,h): ax.plot([e,e],[yy-.07,yy+.07],color=DK,lw=1.1,zorder=4)
a.set_xlim(0,29); b.set_xlim(0,195); a.set_xticks([0,10,20]); b.set_xticks([0,50,100,150])
for yy,n,(l,m,h) in zip(y,need,W):
    a.plot([n,n],[yy-.27,yy+.27],color=DK,lw=2.4,zorder=5)
    a.text(.2,yy+.27,f'{m:.1f} L',ha='left',va='bottom',fontsize=10,weight='bold',color=INK)
a.text(need[0]+.4,2.30,'one household\ndrinks 21 L',ha='center',va='bottom',fontsize=7.6,color=INK,linespacing=1)
a.text(need[1],1.30,'17 L',ha='center',va='bottom',fontsize=7.6,color=INK); a.text(need[2],.30,'17 L',ha='center',va='bottom',fontsize=7.6,color=INK)
b.axvline(14.2,color=DK,lw=1.4,ls=(0,(3,2)),zorder=5)
b.text(17.5,2.66,'delivered bottled water: Rs 14',ha='left',va='center',fontsize=7.6,color=INK)
for yy,(l,m,h),k in zip(y,C,cfg):
    b.text(17.5,yy+.21,f'Rs {m:.0f}',ha='left',va='bottom',fontsize=10,weight='bold',color=INK)
    b.text(62,yy+.225,f'{m/14.2:.1f}× bottled',ha='left',va='bottom',fontsize=8.2,color=INK)
    b.text(17.5,yy-.21,k,ha='left',va='top',fontsize=7.6,color=SEC)
for yy,s,u in zip(y,sites,subs):
    f.text(.004,.2+.64*(yy+.55)/3.35+.012,s,fontsize=10,weight='bold',color=INK,va='center')
    f.text(.004,.2+.64*(yy+.55)/3.35-.03,u,fontsize=7.6,color=SEC,va='center')
c.axis('off'); c.set_xlim(0,1)
for yy,t in zip(y,do):
    c.add_patch(FancyBboxPatch((.03,yy-.3),.94,.6,boxstyle='round,pad=0,rounding_size=.05',fc='#F3F3F3',ec='none'))
    c.text(.5,yy,t,ha='center',va='center',fontsize=7.6,color=INK,linespacing=1.25)
for x,n,h,s in((.125,'1','A machine makes little water','Litres per day, best-yielding machine'),(.45,'2','Each litre is expensive','Rupees per litre, cheapest air-to-water option'),(.785,'3','Fix what exists first','Better public priority')):
    f.text(x,.955,h,fontsize=10,weight='bold',color=INK,va='center'); f.text(x,.905,s,fontsize=8,color=SEC,va='center')
f.text(.004,.07,'Bars: central model estimate. Thin lines: low to high scenario (water); all-optimistic to low-water case (cost). Household need: 3 L per person per day at\nprovincial average household size. Bottled-water price: median of five urban listings (range Rs 10–32); rural prices could not be verified. Costs provisional.',fontsize=6.7,color=SEC,va='center',linespacing=1.35)
f.savefig(OUT+'/key.png',facecolor='white')
