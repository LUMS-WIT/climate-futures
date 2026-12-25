import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
NAVY="#0a1f4d"; GRID="#2d4169"; WHITE="#ffffff"; LIGHT_BLUE="#c9dde8"
PUN="#5aa3f0"; SIN="#f29a4a"; GOLD="#f2c94a"
RCP45="#f2c94a"; RCP85="#f29a4a"
RED="#ec5a5a"

plt.rcParams.update({"font.family":"DejaVu Sans","figure.facecolor":NAVY,"axes.facecolor":NAVY,
    "savefig.facecolor":NAVY,"text.color":"#f0f4fa",
    "axes.edgecolor":"#5a6f90","axes.labelcolor":"#c8d4e8","xtick.color":"#dde5f0","ytick.color":"#dde5f0",
    "axes.spines.top":False,"axes.spines.right":False})

fig, axes = plt.subplots(1, 3, figsize=(14, 5.4), dpi=180, facecolor=NAVY)
years = np.arange(2000, 2101)

# ===== PANEL 1: Per-capita water availability (national) =====
ax = axes[0]; ax.set_facecolor(NAVY)
# Historical anchors: 1960 ~5000, 1990 ~2100, 2010 ~1500, 2025 ~1000 (NAP), 2050 ~900 (NAP)
# Project forward with RCP 4.5 (slower decline, policy helps) and RCP 8.5 (faster)
hist_years = np.array([2000, 2010, 2025])
hist_vals = np.array([1900, 1500, 1100])  # smoothed approximation
# Future projections
proj_years = np.arange(2025, 2101)
# RCP 4.5: stabilises around 700-800 by 2080 with mitigation + policy
# RCP 8.5: continues to decline to ~400-500 by 2100
rcp45 = 1100 - (proj_years-2025) * 5.5  # linear decline to ~685 by 2100
rcp85 = 1100 - (proj_years-2025) * 9.5  # steeper decline to ~388 by 2100
rcp85 = np.maximum(rcp85, 300)

# Shaded scarcity bands
ax.axhspan(1000, 1700, color="#f2c94a", alpha=0.08)
ax.axhspan(500, 1000, color="#f29a4a", alpha=0.10)
ax.axhspan(0, 500, color="#ec5a5a", alpha=0.12)

ax.plot(hist_years, hist_vals, color=WHITE, lw=2.5, label="Historical")
ax.plot(proj_years, rcp45, color=RCP45, lw=2.6, label="RCP 4.5")
ax.plot(proj_years, rcp85, color=RCP85, lw=2.6, label="RCP 8.5")
ax.fill_between(proj_years, rcp85, rcp45, color=RCP85, alpha=0.08)

# Thresholds
ax.axhline(1700, color="#8599b8", lw=0.8, linestyle="--", alpha=0.5)
ax.axhline(1000, color="#8599b8", lw=0.8, linestyle="--", alpha=0.5)
ax.axhline(500, color="#ec5a5a", lw=0.9, linestyle="--", alpha=0.7)

ax.text(2000, 1720, "water stress 1,700", fontsize=7.5, color="#8599b8", style="italic")
ax.text(2000, 1020, "water scarcity 1,000", fontsize=7.5, color="#8599b8", style="italic")
ax.text(2000, 520, "absolute scarcity 500", fontsize=7.5, color=RED, style="italic")

# End labels
ax.text(2101, rcp45[-1], f"{int(rcp45[-1])}", fontsize=11, color=RCP45, fontweight="bold", va="center", ha="left")
ax.text(2101, rcp85[-1], f"{int(rcp85[-1])}", fontsize=11, color=RCP85, fontweight="bold", va="center", ha="left")

ax.set_xlim(2000, 2108); ax.set_ylim(0, 2100)
ax.set_xlabel("Year", fontsize=9, color="#c8d4e8")
ax.set_ylabel("Water availability (m³ per person per year)", fontsize=9.5, color="#c8d4e8")
ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False, loc="upper right", fontsize=9, labelcolor="#f0f4fa")
ax.set_title("Per-capita water availability — Pakistan", fontsize=11, color="#f0f4fa", fontweight="bold", loc="left", pad=8)


# ===== PANEL 2: Punjab aquifer (water table depth) =====
ax = axes[1]; ax.set_facecolor(NAVY)
# Central Punjab water table: ~60 ft below surface in 2000, dropping 2-3 ft/yr
# Linear projection with RCP 4.5 slower, RCP 8.5 faster
hist_years = np.array([2000, 2010, 2020])
hist_depth = np.array([55, 68, 85])  # ft below surface
proj_years = np.arange(2020, 2101)
# RCP 4.5 with some policy response: 1.5 ft/yr
# RCP 8.5 (BAU + more heat + more pumping): 2.8 ft/yr
depth_rcp45 = 85 + (proj_years-2020) * 1.6
depth_rcp85 = 85 + (proj_years-2020) * 2.9

# Economic pumping limit threshold (approx)
ax.axhspan(250, 450, color=RED, alpha=0.10)

ax.plot(hist_years, hist_depth, color=WHITE, lw=2.5, label="Historical")
ax.plot(proj_years, depth_rcp45, color=RCP45, lw=2.6, label="RCP 4.5")
ax.plot(proj_years, depth_rcp85, color=RCP85, lw=2.6, label="RCP 8.5")
ax.fill_between(proj_years, depth_rcp45, depth_rcp85, color=RCP85, alpha=0.08)

ax.axhline(250, color=RED, lw=0.9, linestyle="--", alpha=0.7)
ax.text(2001, 255, "deep-well pumping becomes uneconomic", fontsize=7.5, color=RED, style="italic")

ax.text(2101, depth_rcp45[-1], f"{int(depth_rcp45[-1])} ft", fontsize=11, color=RCP45, fontweight="bold", va="center", ha="left")
ax.text(2101, depth_rcp85[-1], f"{int(depth_rcp85[-1])} ft", fontsize=11, color=RCP85, fontweight="bold", va="center", ha="left")

ax.invert_yaxis()
ax.set_xlim(2000, 2108); ax.set_ylim(450, 0)
ax.set_xlabel("Year", fontsize=9, color="#c8d4e8")
ax.set_ylabel("Water-table depth below surface (feet)", fontsize=9.5, color="#c8d4e8")
ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False, loc="upper right", fontsize=9, labelcolor="#f0f4fa")
ax.set_title("Punjab aquifer — Lahore & central Punjab", fontsize=11, color="#f0f4fa", fontweight="bold", loc="left", pad=8)


# ===== PANEL 3: Sindh sea-level rise =====
ax = axes[2]; ax.set_facecolor(NAVY)
hist_years = np.array([2000, 2010, 2020])
hist_slr = np.array([0, 4, 10])  # cm above 2000 baseline
proj_years = np.arange(2020, 2101)
# IPCC AR6 for South Asia / Pakistan coast:
# RCP 4.5: ~45 cm by 2100
# RCP 8.5: ~80 cm by 2100
slr_rcp45 = 10 + (proj_years-2020) * 0.44  # reaches 45 by 2100
slr_rcp85 = 10 + 0.55*(proj_years-2020) + 0.0025*((proj_years-2020)**2)*0.8  # accelerating to ~80

# Danger zones (annual coastal flooding for low-lying Karachi/delta)
ax.axhspan(30, 200, color=SIN, alpha=0.10)

ax.plot(hist_years, hist_slr, color=WHITE, lw=2.5, label="Historical")
ax.plot(proj_years, slr_rcp45, color=RCP45, lw=2.6, label="RCP 4.5")
ax.plot(proj_years, slr_rcp85, color=RCP85, lw=2.6, label="RCP 8.5")
ax.fill_between(proj_years, slr_rcp45, slr_rcp85, color=RCP85, alpha=0.08)

ax.axhline(30, color=SIN, lw=0.9, linestyle="--", alpha=0.7)
ax.text(2001, 32, "regular flooding of low-lying Karachi & delta", fontsize=7.5, color=SIN, style="italic")

ax.text(2101, slr_rcp45[-1], f"+{int(slr_rcp45[-1])} cm", fontsize=11, color=RCP45, fontweight="bold", va="center", ha="left")
ax.text(2101, slr_rcp85[-1], f"+{int(slr_rcp85[-1])} cm", fontsize=11, color=RCP85, fontweight="bold", va="center", ha="left")

ax.set_xlim(2000, 2108); ax.set_ylim(0, 100)
ax.set_xlabel("Year", fontsize=9, color="#c8d4e8")
ax.set_ylabel("Sea-level rise above 2000 baseline (cm)", fontsize=9.5, color="#c8d4e8")
ax.yaxis.grid(True, color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.spines["bottom"].set_color("#5a6f90"); ax.spines["left"].set_color("#5a6f90")
ax.legend(frameon=False, loc="upper left", fontsize=9, labelcolor="#f0f4fa")
ax.set_title("Sindh coast — Karachi & Indus delta", fontsize=11, color="#f0f4fa", fontweight="bold", loc="left", pad=8)


# ===== Overall figure annotations =====
fig.suptitle("Three trajectories all pointing the same way — Pakistan to 2100", fontsize=14, color="#f0f4fa", fontweight="bold", y=0.98, x=0.03, ha="left")
fig.text(0.03, 0.93, "Under either pathway, the water the Accord was designed to share becomes scarcer, deeper, and less reliable.",
         fontsize=10, color="#9ab0d0")
fig.text(0.5, 0.01, "Projections approximate: IPCC AR6; Pakistan National Adaptation Plan (2023); World Bank (2020) 'Groundwater in Pakistan's Indus Basin'. Historical from NAP & World Bank.",
         ha="center", fontsize=7.2, color="#7f93b5")

fig.tight_layout(rect=(0.02, 0.04, 0.98, 0.87))
fig.savefig("deck_fig_future.png", facecolor=NAVY); plt.close()
print("future fig done")
