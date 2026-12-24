"""Screening estimate: how much would large-scale AWH dry and warm the local air?

Box model, not a climate model. Site values come from the project report.
Assumptions (change them to test the result):
  AREA   100 km2 town or district block (10 km x 10 km)
  HEIGHT 500 m of well-mixed air
  WIND   3 m/s light breeze blowing across a 10 km side
"""
AREA, WIDTH, HEIGHT, WIND = 100e6, 10e3, 500.0, 3.0   # m2, m, m, m/s
LATENT = 0.68          # kWh released per litre condensed (2,450 kJ/kg)
POWER = 0.666          # kW, machine electricity
COIL_AIR = 150 / 1.17  # m3/h of air reaching the coil (150 kg/h fitted; 1.17 kg/m3)
SITES = {  # absolute humidity g/m3, kWh per litre, litres/day, share of hours running, sun kWh/m2/day
    "Gwadar":      (18.2, 0.79, 18.9, 0.94, 5.70),
    "Thar":        (13.4, 0.97,  9.9, 0.60, 5.42),
    "Soon Valley": (11.3, 1.15,  7.0, 0.51, 5.01)}
SCALES = {  # litres (= kg) of water per day
    "Drinking water, 100,000 people (3 L each)":        100_000 * 3,
    "All household water, 100,000 people (100 L each)": 100_000 * 100,
    "Irrigating the whole 100 km2 at 5 mm/day":         AREA * 5}

for site, (ah, sec, lpd, run, sun) in SITES.items():
    calm = AREA * HEIGHT * ah / 1000                      # kg vapour in still box
    breeze = WIDTH * HEIGHT * WIND * 86400 * ah / 1000    # kg vapour blown through per day
    print(f"\n{site}")
    for name, kg in SCALES.items():
        heat = kg * (sec + LATENT) / AREA                 # kWh/m2/day
        print(f"  {name}: calm {100*kg/calm:.3f}% | breeze {100*kg/breeze:.4f}% | "
              f"heat {heat:.4f} kWh/m2/day ({heat*1000/24:.2f} W/m2; sun {sun})")
    rate = lpd / 24 / run                                 # L/h while running
    print(f"  One machine: heat to room {POWER + LATENT*rate:.2f} kW; "
          f"removes {100*rate/(COIL_AIR*ah/1000):.0f}% of the vapour in the air it treats")

# Cross-check against Abadam & Mulchandani (2026): 1 million gallons/day from 10 km3 at 50% RH -> 47.8%
ah50 = 8.65  # g/m3 at 20 C and 50% RH (temperature assumed)
print(f"\nCross-check: RH falls from 50% to {50*(1-3.785e6/(10e9*ah50/1000)):.1f}% (published: 47.8%)")
