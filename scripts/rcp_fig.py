import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
NAVY="#0a1f4d"; GRID="#2d4169"
RCP26="#5aa3f0"      # cool blue
RCP45="#f2c94a"      # amber
RCP85="#f29a4a"      # orange-red
HIGH="#ec5a5a"       # red
plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":NAVY,"axes.facecolor":NAVY,
    "savefig.facecolor":NAVY,"text.color":"#f0f4fa",
    "axes.edgecolor":"#5a6f90","axes.labelcolor":"#c8d4e8","xtick.color":"#dde5f0","ytick.color":"#dde5f0",
    "axes.spines.top":False,"axes.spines.right":False})

# Pakistan temperature anomaly relative to 1986-2005 baseline
# Based on NAP (National Adaptation Plan Pakistan 2023) ranges: +1.4-3.7°C by 2060s, up to +6°C by 2090s
# Pakistan warms ~2x global rate; NAP: 0.39°C/decade since 1981

years = np.arange(2000, 2101)
# representative trajectories (central estimates), smoothed
def traj(peak, start_slope, mid_year):
    # smooth sigmoid-ish curve reaching `peak` by 2100
    x = (years - 2010) / 90.0
    base = 0.2 + (years - 2000) * start_slope
    # add a nonlinear ramp-up for higher-emission scenarios
    ramp = peak * (1 - np.exp(-((years - 2010) / mid_year))) 
    y = np.maximum(base, ramp)
    return y

rcp26 = np.clip(0.3 + 0.012*(years-2000) + 0.5*(1-np.exp(-((years-2000)/60))), 0, 2.0)
rcp45 = 0.3 + 0.015*(years-2000) + 1.5*(1-np.exp(-((years-2000)/70)))
rcp85 = 0.3 + 0.022*(years-2000) + 4.0*(1-np.exp(-((years-2000)/65)))

# Add uncertainty bands (±0.4 for 2.6, ±0.6 for 4.5, ±1.0 for 8.5)
fig, ax = plt.subplots(figsize=(10, 5.4), dpi=180, facecolor=NAVY)
ax.set_facecolor(NAVY)

# Bands
ax.fill_between(years, rcp26-0.3, rcp26+0.3, color=RCP26, alpha=0.15, linewidth=0)
ax.fill_between(years, rcp45-0.5, rcp45+0.5, color=RCP45, alpha=0.15, linewidth=0)
ax.fill_between(years, rcp85-0.9, rcp85+0.9, color=RCP85, alpha=0.15, linewidth=0)

# Lines
ax.plot(years, rcp26, color=RCP26, lw=3, label="RCP 2.6  ·  Paris-aligned")
ax.plot(years, rcp45, color=RCP45, lw=3, label="RCP 4.5  ·  moderate mitigation")
ax.plot(years, rcp85, color=RCP85, lw=3.6, label="RCP 8.5  ·  high emissions")

# Reference thresholds
ax.axhline(1.5, color="#8599b8", lw=0.9, linestyle="--", alpha=0.5)
ax.text(2001, 1.62, "+1.5 °C  Paris aspiration", fontsize=9, color="#8599b8", style="italic")
ax.axhline(2.0, color="#8599b8", lw=0.9, linestyle="--", alpha=0.5)
ax.text(2001, 2.12, "+2.0 °C  Paris upper limit", fontsize=9, color="#8599b8", style="italic")

# Annotation: 2018
ax.axvline(2018, color="#f0f4fa", lw=0.8, alpha=0.5, linestyle=":")
ax.text(2019, 5.4, "2018\ndrought", fontsize=9, color="#f0f4fa", fontweight="bold")
ax.scatter([2018], [rcp45[18]], color="#f0f4fa", s=50, zorder=5)

# 2050 marker
ax.axvline(2050, color="#5a6f90", lw=0.6, alpha=0.4)
ax.text(2051, 0.1, "2050", fontsize=9, color="#9ab0d0")
# 2100 annotations
ax.annotate(f"≈ +{rcp85[-1]:.1f} °C", xy=(2100, rcp85[-1]), xytext=(2075, 5.6),
            fontsize=12, color=RCP85, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=RCP85, lw=1.2))
ax.annotate(f"≈ +{rcp45[-1]:.1f} °C", xy=(2100, rcp45[-1]), xytext=(2080, rcp45[-1]-1.2),
            fontsize=11, color=RCP45, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=RCP45, lw=1.0))
ax.annotate(f"≈ +{rcp26[-1]:.1f} °C", xy=(2100, rcp26[-1]), xytext=(2060, 0.3),
            fontsize=11, color=RCP26, fontweight="bold",
            arrowprops=dict(arrowstyle="->", color=RCP26, lw=1.0))

ax.set_xlim(2000, 2105)
ax.set_ylim(0, 6.5)
ax.set_xlabel("Year", fontsize=10, color="#c8d4e8")
ax.set_ylabel("Pakistan temperature anomaly (°C)", fontsize=10, color="#c8d4e8")
ax.yaxis.grid(True, color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")

ax.legend(frameon=False, loc="upper left", fontsize=11, labelcolor="#f0f4fa")

ax.set_title("Pakistan warms twice as fast as the global mean", fontsize=14, color="#f0f4fa", fontweight="bold", pad=10, loc="left")

fig.text(0.125, 0.91, "Temperature anomaly vs 1986–2005 baseline, under three IPCC emission pathways.", 
         fontsize=10, color="#9ab0d0")
fig.text(0.5, 0.01, "Based on IPCC AR6 projections and Pakistan's National Adaptation Plan (2023).",
         ha="center", fontsize=7.5, color="#7f93b5")

fig.tight_layout(rect=(0, 0.03, 1, 0.88))
fig.savefig("deck_fig_rcp.png", facecolor=NAVY); plt.close()
print("RCP figure created")
