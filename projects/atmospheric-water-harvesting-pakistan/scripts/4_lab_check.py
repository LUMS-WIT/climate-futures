"""Compare the rebuilt System A model with the 12 published laboratory points printed in the report's Table C.1.
The 30 C and 35 C points were held back from fitting; the 22 C points were used for fitting.
Measured values: Correia et al. (2023), Trotec TTK 140 S. Nothing here was measured by us.
Run from the package folder:  python scripts/4_lab_check.py"""
import os
import numpy as np
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "1_water_energy_emissions.py")).read()
P_COMP = .606
exec(src[src.index("pw = lambda"):src.index("# ---------- sunlight")])   # reuse the same model code
lab = np.array([(35,40,.41,.25),(35,50,.60,.49),(35,60,.86,.73),(35,70,1.01,.95),(30,40,.28,.24),(30,50,.50,.45),
                (30,60,.75,.65),(30,70,.91,.85),(22,40,.14,.20),(22,50,.30,.36),(22,60,.43,.51),(22,70,.58,.67)])
q = system_a(lab[:, 0], lab[:, 1], np.full(12, 101.325))[0]
print("temp C, RH %, measured L/h, report model, rebuilt model")
for a, b in zip(lab, q): print(f"{a[0]:.0f}, {a[1]:.0f}, {a[2]:.2f}, {a[3]:.2f}, {b:.3f}")
print(f"largest gap to report model {abs(q-lab[:,3]).max():.4f} L/h; error against measurements: RMSE {np.sqrt(((q-lab[:,2])**2).mean()):.3f} L/h")
