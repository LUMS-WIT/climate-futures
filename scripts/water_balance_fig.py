import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Patch
NAVY="#0a1f4d"
WHITE="#ffffff"; NAVY_MED="#162D5E"; GRID="#2d4169"
RAIN="#5aa3f0"      # light blue — rain
CANAL="#2b7bd0"     # medium blue — canal
GW="#f2c94a"        # amber — groundwater
GW_UNUSABLE="#8a7a3f" # dim amber — saline unusable
ETA_LINE="#f29a4a"  # orange — eta demand

plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":NAVY,"axes.facecolor":NAVY,
    "savefig.facecolor":NAVY,"text.color":"#f0f4fa",
    "axes.edgecolor":"#5a6f90","axes.labelcolor":"#c8d4e8","xtick.color":"#dde5f0","ytick.color":"#dde5f0",
    "axes.spines.top":False,"axes.spines.right":False})

# Province water supply (mm/ha/year equivalent, approximate)
# Punjab:  Rain 305 + Canal 360 + Usable groundwater 290 = 955 mm/ha supply
# Sindh:   Rain 150 + Canal 1420 + Usable groundwater 50 = 1620 mm/ha supply  (incl. saline not counted)
provinces = ["PUNJAB", "SINDH"]
rain =      [305, 150]
canal =     [360, 1420]
groundwater=[290, 50]
eta_demand= [820, 830]

fig, ax = plt.subplots(figsize=(10, 5.6), dpi=180, facecolor=NAVY)
ax.set_facecolor(NAVY)

x = np.arange(2)
bw = 0.48

# Stacked bars
ax.bar(x, rain, bw, color=RAIN, edgecolor=NAVY, linewidth=2, label="Rainfall", zorder=3)
ax.bar(x, canal, bw, bottom=rain, color=CANAL, edgecolor=NAVY, linewidth=2, label="Canal water", zorder=3)
bottom_gw = [r+c for r,c in zip(rain, canal)]
ax.bar(x, groundwater, bw, bottom=bottom_gw, color=GW, edgecolor=NAVY, linewidth=2, label="Usable groundwater", zorder=3)

# ETa demand line
for i,d in enumerate(eta_demand):
    ax.plot([x[i]-bw/2-0.03, x[i]+bw/2+0.03], [d, d], color=ETA_LINE, lw=3, zorder=5, solid_capstyle="round")
    ax.text(x[i]-bw/2-0.12, d, f"ETa\n{d} mm", fontsize=10, color=ETA_LINE, va="center", ha="right", fontweight="bold")

# Value labels inside bars
WHITE="#ffffff"
def lbl(xp, yc, h, text, col=WHITE):
    if h<120: return
    ax.text(xp, yc+h/2, text, ha="center", va="center", fontsize=11, color=col, fontweight="bold")

lbl(0, 0, rain[0], f"{rain[0]} mm")
lbl(0, rain[0], canal[0], f"{canal[0]} mm")
lbl(0, rain[0]+canal[0], groundwater[0], f"{groundwater[0]} mm")
lbl(1, 0, rain[1], f"{rain[1]} mm", col="#1a2a4a")
lbl(1, rain[1], canal[1], f"{canal[1]} mm")
lbl(1, rain[1]+canal[1], groundwater[1], f"{groundwater[1]}", col="#1a2a4a")

# Totals on top
totals = [sum([rain[i],canal[i],groundwater[i]]) for i in range(2)]
for i,t in enumerate(totals):
    ax.text(x[i], t+40, f"total supply\n{t} mm/ha", ha="center", fontsize=10, color="#c9dde8", fontweight="bold")

# Canal dependency annotation at the bottom
for i, p in enumerate(provinces):
    pct = round(100*canal[i]/totals[i])
    col = ETA_LINE if pct>60 else RAIN
    ax.text(x[i], -170, f"Canal dependency:  {pct}%", ha="center", fontsize=11, color=col, fontweight="bold")

ax.set_xticks(x)
ax.set_xticklabels(provinces, fontsize=14, fontweight="bold", color="#f0f4fa")
ax.set_ylabel("Water supply per hectare of irrigated land (mm/year)", fontsize=10, color="#c8d4e8")
ax.set_ylim(-230, 2100)
ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")

# Legend
handles = [
    Patch(facecolor=RAIN, edgecolor=NAVY, label="Rainfall"),
    Patch(facecolor=CANAL, edgecolor=NAVY, label="Canal water"),
    Patch(facecolor=GW, edgecolor=NAVY, label="Usable groundwater"),
    plt.Line2D([0],[0],color=ETA_LINE, lw=3, label="ETa — crop water demand")
]
ax.legend(handles=handles, frameon=False, loc="upper center", ncol=4, fontsize=10, labelcolor="#f0f4fa", bbox_to_anchor=(0.5, 1.08))

ax.set_title("Where each province's water comes from — and why Sindh is fragile", fontsize=14, color="#f0f4fa", fontweight="bold", pad=38, loc="left")
fig.text(0.125, 0.92, "Sources contribute very different shares. Sindh's irrigation lives on canal water; Punjab's has rain and groundwater to fall back on.",
         fontsize=10, color="#9ab0d0")
fig.text(0.5, 0.01, "Estimates: CHIRPS rainfall; PBS Year Book canal withdrawals; World Bank 2020 groundwater extraction. mm/ha equivalents for irrigated area.",
         ha="center", fontsize=7.5, color="#7f93b5")

fig.tight_layout(rect=(0, 0.03, 1, 0.84))
fig.savefig("deck_fig_balance.png", facecolor=NAVY); plt.close()
print("balance fig done")
