"""Rebuild of the AWH water, energy and emission results from hourly NASA POWER data.

Run from the package folder:   python scripts/1_water_energy_emissions.py
Needs Python 3 with numpy and pandas. Reads data/raw, writes data/processed and results.

Equations and parameters are those of the project report (sections 5-6, Appendix B).
Two inputs are NOT stated in the report and were chosen here:
  * compressor power 0.606 kW, the value that reproduces the report's 12 laboratory predictions
    (total machine power, 0.666 kW, is stated);
  * silica-gel condenser temperature = mean air temperature from 07:00 to 18:59.
Emissions also assume 100 kg CO2e for making the machines over 20 years (the report says under 1% of A)
and average solar output at 95% of new over 20 years (0.5% a year ageing).
All outputs are model predictions. Nothing here was measured at the sites.
"""
import glob, json, os
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITES = {  # lat, lon, UTC offset of the time labels, panel tilt, kWp, grid factor kg CO2e/kWh, file tag
    "Gwadar":      dict(lat=25.12, lon=62.33, tz=4, tilt=25, kwp=3.5, ef=.722, tag="025d12N_062d33E"),
    "Thar":        dict(lat=24.74, lon=69.80, tz=5, tilt=25, kwp=2.5, ef=.380, tag="024d74N_069d80E"),
    "Soon Valley": dict(lat=32.57, lon=72.15, tz=5, tilt=33, kwp=2.0, ef=.342, tag="032d57N_072d15E")}
G, DF, DN = "ALLSKY_SFC_SW_DWN", "ALLSKY_SFC_SW_DIFF", "ALLSKY_SFC_SW_DNI"
P_COMP, P_TOTAL = .606, .666
REPORT = {  # A, B3, B4, C, C tested-range, A low | kWh/day A, B1 grid, B2 grid | run, frost, dry % | kg CO2e/L A, B1, B2, B3, B4
    "Gwadar":      [18.9, 5.9, 15.9, 3.6, 2.5, 11.3, 15.0, 8.7, 2.0, 94, 6, .4, .58, .37, .14, .08, .045],
    "Thar":        [9.9, 1.5, 5.3, 3.0, 1.8, 4.9, 9.6, 6.5, 3.0, 60, 18, 22, .37, .29, .19, .23, .11],
    "Soon Valley": [7.0, .9, 2.8, 3.2, 2.1, 3.7, 8.1, 5.4, 3.3, 51, 36, 14, .40, .31, .25, .33, .18]}
NAMES = ["Water A (L/day)", "Water B3", "Water B4", "Water C", "Water C, tested range only", "Water A, low case",
         "Electricity A (kWh/day)", "Grid use B1", "Grid use B2", "Running (% of hours)", "Frost (%)", "Dry (%)",
         "Emissions A (kg CO2e/L)", "Emissions B1", "Emissions B2", "Emissions B3", "Emissions B4"]

# ---------- data ----------
def load(tag):
    f = glob.glob(f"{ROOT}/data/raw/*{tag}*.csv")[0]
    head = open(f).read().splitlines().index("-END HEADER-") + 1
    d = pd.read_csv(f, skiprows=head)
    d.index = pd.to_datetime(dict(year=d.YEAR, month=d.MO, day=d.DY, hour=d.HR))
    assert d.index.equals(pd.date_range("2020-01-01", "2024-12-31 23:00", freq="h")), "missing or repeated hours"
    assert not (d == -999).any().any() and not d.isna().any().any(), "missing values"
    td = np.minimum(d.T2MDEW, d.T2M)                             # dew point capped at air temperature
    e = 6.1094 * np.exp(17.625 * td / (td + 243.04))             # vapour pressure, hPa
    d["DEW_CAPPED"] = td
    d["ABS_HUM_g_m3"] = 216.7 * e / (d.T2M + 273.15)
    d["HUM_RATIO_g_kg"] = 622 * e / (10 * d.PS - e)
    return d

# ---------- System A: condensation machine ----------
pw = lambda T: .61094 * np.exp(17.625 * T / (T + 243.04))        # kPa over water
pi = lambda T: .61121 * np.exp(22.587 * T / (T + 273.86))        # kPa over ice
W = lambda p, P: .621945 * p / (P - p)
H = lambda T, w: 1.006 * T + w * (2501 + 1.86 * T)
def system_a(T, RH, P, dt=4., eta=.213, M=150., dcond=18.3):
    """Litres per hour, frost flag, dry flag. Coil temperature solved by bisection."""
    win = W(RH / 100 * pw(T), P); hin = H(T, win)
    lo = np.full(T.shape, -50.); hi = T - dt
    for _ in range(40):
        te = (lo + hi) / 2; ta = te + dt; wa = np.minimum(W(pw(ta), P), win)
        gap = eta * (te + 273.15) / (T + dcond - te) * P_COMP * 3600 - M * (hin - H(ta, wa)) + M * (win - wa) * 4.186 * ta
        hi = np.where(gap > 0, te, hi); lo = np.where(gap > 0, lo, te)
    q = M * (win - np.minimum(W(pw(te + dt), P), win))
    frost = (te <= 0) & (win > W(pi(te), P))
    return np.where(frost, 0, q), frost, ~frost & (q <= 1e-9)

# ---------- sunlight and solar panels ----------
def tilted(d, c, tilt):
    t = d.index - pd.Timedelta(hours=c["tz"]) + pd.Timedelta(minutes=30)   # middle of the hour, UTC
    g = 2 * np.pi * (t.dayofyear.values - 1) / 365; b, ph = np.radians(tilt), np.radians(c["lat"])
    dec = (.006918 - .399912*np.cos(g) + .070257*np.sin(g) - .006758*np.cos(2*g) + .000907*np.sin(2*g)
           - .002697*np.cos(3*g) + .00148*np.sin(3*g))
    eot = 229.18 * (.000075 + .001868*np.cos(g) - .032077*np.sin(g) - .014615*np.cos(2*g) - .040849*np.sin(2*g))
    e0 = 1366.1 * (1.00011 + .034221*np.cos(g) + .00128*np.sin(g) + .000719*np.cos(2*g) + .000077*np.sin(2*g))
    w = np.radians((t.hour.values * 60 + t.minute.values + eot + 4 * c["lon"]) / 4 - 180)
    cz = np.sin(ph)*np.sin(dec) + np.cos(ph)*np.cos(dec)*np.cos(w)
    ct = np.sin(dec)*np.sin(ph - b) + np.cos(dec)*np.cos(w)*np.cos(ph - b)
    A = d[DN].values / e0; rb = np.maximum(ct, 0) / np.maximum(cz, .01745)
    beam = d[DN].values * np.maximum(ct, 0)
    sky = np.maximum(d[DF].values * (A * rb + (1 - A) * (1 + np.cos(b)) / 2), 0)
    return beam, sky, d[G].values * .2 * (1 - np.cos(b)) / 2, ct
def glass(ct, n=1.526, K=4., L=.002):                            # De Soto incidence-angle loss
    th = np.maximum(np.arccos(np.clip(ct, 1e-4, 1)), 1e-4); r = np.arcsin(np.sin(th) / n)
    tau = np.exp(-K*L/np.cos(r)) * (1 - .5*((np.sin(r-th)/np.sin(r+th))**2 + (np.tan(r-th)/np.tan(r+th))**2))
    return np.where(ct > 0, tau / (np.exp(-K*L) * (1 - ((1-n)/(1+n))**2)), 0)
def solar_ac(d, c):
    be, sk, gr, ct = tilted(d, c, c["tilt"]); b, k = c["tilt"], c["kwp"]
    a_sky = np.cos(np.radians(59.7 - .1388*b + .001497*b*b)); a_gr = np.cos(np.radians(90 - .5788*b + .002693*b*b))
    eff = be*glass(ct) + sk*glass(np.array(a_sky)) + gr*glass(np.array(a_gr))
    tc = d.T2M.values + (be + sk + gr) / (25 + 6.84 * .79 * d.WS10M.values)
    dc = k * eff / 1000 * (1 - .0035 * (tc - 25)) * (1 - .1408)
    pac = max(k / 1.2, 1.); z = np.maximum(dc / (pac / .96), 1e-9)
    return np.clip(np.where(dc > 0, .96/.9637 * (-.0162*z - .0059/z + .9858) * dc, 0), 0, pac)
def battery(ac, can, grid_ok, cap=10.):
    r = np.sqrt(.85); use, pmax = .9 * cap, .4 * cap; s = use / 2
    run = np.zeros(len(ac), bool); grid = np.zeros(len(ac))
    for i, p in enumerate(ac):
        avail = min(s * r, pmax); spare = p
        if can[i] and (grid_ok or p + avail >= P_TOTAL):
            run[i] = True; need = max(P_TOTAL - p, 0); use_b = min(need, avail)
            s -= use_b / r; grid[i] = need - use_b; spare = max(p - P_TOTAL, 0)
        s += min(spare, pmax, (use - s) / r) * r
    return run, grid

# ---------- System C: silica gel ----------
def system_c(d, c, tested_only=False):
    be, sk, gr, ct = tilted(d, c, c["lat"]); T = d.T2M.values.astype(float)
    kb = np.where(ct > .05, np.clip(1 - .1 * (1 / np.maximum(ct, .05) - 1), 0, 1), 0)
    heat = 4 * np.maximum(0, .82 * (kb*be + .9*(sk+gr)) - 3.82*(60-T) - .01*(60-T)**2) / 1000     # kWh
    RH = np.minimum(d.RH2M.values, 40) if tested_only else d.RH2M.values
    x = 7.3e-10 * np.exp(2693 / (.4615 * (T + 273.15))) * RH / 100 * pw(T)
    qe = (x / (1 + (x/.45)**12)**(1/12)).reshape(-1, 24); heat = heat.reshape(-1, 24); T = T.reshape(-1, 24)
    system_c.pump_hours = (heat[:, 7:19] > 0).sum() / len(heat)
    keep = np.exp(-.0378); q = .012; out = np.zeros(len(T))
    for i in range(len(T)):
        for h in range(0, 7): q = qe[i, h] - (qe[i, h] - q) * keep
        tc = T[i, 7:19].mean(); sec = 1.4 * (1.10 + .0553 * max(tc - 20, 0))
        m = min(27 * max(0, q - .012), .9 * heat[i, 7:19].sum() / (sec * .912))
        if tested_only and tc > 35: m = 0
        out[i] = .912 * m; q -= m / 27
        for h in range(19, 24): q = qe[i, h] - (qe[i, h] - q) * keep
    return out

# ---------- run ----------
for folder in ("data/processed", "results"): os.makedirs(f"{ROOT}/{folder}", exist_ok=True)
rows, daily_all, clim, outputs, hourly = [], [], [], {}, []
for s, c in SITES.items():
    d = load(c["tag"]); T, RH, P = (d[k].values.astype(float) for k in ("T2M", "RH2M", "PS")); nd = len(d) / 24
    q, frost, dry = system_a(T, RH, P); can = q > 0; ac = solar_ac(d, c)
    r3 = can & (ac >= P_TOTAL); r4, _ = battery(ac, can, False)
    b1 = lambda a: np.where(can, np.maximum(P_TOTAL - a, 0), 0).sum() / nd
    b2 = lambda a: battery(a, can, True)[1].sum() / nd
    wc, wt = system_c(d, c), system_c(d, c, True)
    low = system_a(T, np.minimum(RH, 70), P)[0]                                # no credit above 70% RH
    for dt in (2., 5.): low = np.where(system_a(T, RH, P, dt)[1], 0, low)      # frost-uncertain hours count as frozen
    low = np.where((T < 5) | (T > 32), 0, low) / 1.354                         # maker's range, error band
    wA, w3, w4 = q.sum()/nd, (q*r3).sum()/nd, (q*r4).sum()/nd; pv = c["kwp"] * (592 + 457); yr = 365 * 20
    em = lambda grid, made, w: (grid * yr * c["ef"] + made + 100) / (w * yr)
    vals = [wA, w3, w4, wc.mean(), wt.mean(), low.sum()/nd, P_TOTAL*can.sum()/nd, b1(ac), b2(ac),
            100*can.mean(), 100*frost.mean(), 100*dry.mean(),
            em(P_TOTAL*can.sum()/nd, 0, wA), em(b1(.95*ac), pv, wA), em(b2(.95*ac), pv + 1620, wA), em(0, pv, w3), em(0, pv + 1620, w4)]
    # figures used by the cost and decision scripts; pv90 = the same run with panels at 90% output
    lab = (T >= 22) & (T <= 35) & (RH >= 40) & (RH <= 70)
    def facts(w):
        day = w.reshape(-1, 24).sum(1)
        return dict(lab_pct=100 * (w * lab).sum() / w.sum(), low_day_pct=100 * (day < day.mean() / 2).mean(),
                    days20_two=100 * (2 * day >= 20).mean(), days20_four=100 * (4 * day >= 20).mean())
    r3x, r4x = can & (.9 * ac >= P_TOTAL), battery(.9 * ac, can, False)[0]
    sun_kwh = ac.sum() / nd; g2_ = b2(ac)   # surplus: panel output not used by the machine (B2 less battery losses, approx.)
    fA, kA = facts(q), P_TOTAL * can.sum() / nd
    outputs[s] = dict(
        A=dict(water=wA, water90=wA, grid=kA, grid90=kA, **fA),
        B1=dict(water=wA, water90=wA, grid=b1(ac), grid90=b1(.9 * ac), surplus=sun_kwh - (kA - b1(ac)), **fA),
        B2=dict(water=wA, water90=wA, grid=b2(ac), grid90=b2(.9 * ac),
                surplus=max(0, sun_kwh - (kA - b1(ac)) - (b1(ac) - g2_) / .85), **fA),
        B3=dict(water=w3, water90=(q * r3x).sum() / nd, grid=0, grid90=0, **facts(q * r3)),
        B4=dict(water=w4, water90=(q * r4x).sum() / nd, grid=0, grid90=0, **facts(q * r4)),
        C=dict(water=wc.mean(), water90=wc.mean(), grid=.78 + .042 * system_c.pump_hours, grid90=.78 + .042 * system_c.pump_hours,
               low_day_pct=100 * (wc < wc.mean() / 2).mean(), days20_two=100 * (2 * wc >= 20).mean(), days20_four=100 * (4 * wc >= 20).mean()))
    rows += [dict(site=s, result=n, report=r, rebuilt=round(v, 3)) for n, r, v in zip(NAMES, REPORT[s], vals)]
    daily = d[["T2M", "DEW_CAPPED", "RH2M", "PS", "WS10M", "ABS_HUM_g_m3", "HUM_RATIO_g_kg"]].resample("D").mean()
    daily["SUN_kWh_m2"] = d[G].resample("D").sum() / 1000
    for n, w in (("WATER_A_L", q), ("WATER_B3_L", q*r3), ("WATER_B4_L", q*r4)): daily[n] = pd.Series(w, d.index).resample("D").sum()
    daily["WATER_C_L"] = wc; daily["WATER_C_TESTED_L"] = wt
    daily.round(3).to_csv(f"{ROOT}/data/processed/{s.replace(' ', '_')}_daily.csv", index_label="date")
    mon = daily.groupby(daily.index.month).mean().round(3); mon.insert(0, "site", s); daily_all.append(mon)
    for h in range(24): hourly.append(dict(site=s, hour=h, water_pct=100*q[h::24].sum()/q.sum(), solar_pct=100*ac[h::24].sum()/ac.sum()))
    clim.append(dict(site=s, hours=len(d), temp_C=T.mean(), dew_C=d.DEW_CAPPED.mean(), rh_pct=RH.mean(), abs_hum_g_m3=d.ABS_HUM_g_m3.mean(),
                     hum_ratio_g_kg=d.HUM_RATIO_g_kg.mean(), pressure_kPa=P.mean(), sun_kWh_m2_day=d[G].sum()/nd/1000,
                     pct_hours_above_35C=100*(T > 35).mean(), pct_hours_below_40RH=100*(RH < 40).mean()))
os.makedirs(f"{ROOT}/results", exist_ok=True)
cmp = pd.DataFrame(rows); cmp["difference_pct"] = (100 * (cmp.rebuilt / cmp.report - 1)).round(1)
cmp.to_csv(f"{ROOT}/results/report_vs_rebuilt.csv", index=False)
pd.concat(daily_all).to_csv(f"{ROOT}/results/monthly_means.csv", index_label="month")
pd.DataFrame(clim).round(2).to_csv(f"{ROOT}/results/climate_summary.csv", index=False)
pd.DataFrame(hourly).round(2).to_csv(f"{ROOT}/results/hour_of_day.csv", index=False)
json.dump(outputs, open(f"{ROOT}/results/model_outputs.json", "w"), indent=1, default=float)
print(cmp.to_string(index=False)); print(pd.DataFrame(clim).round(2).T.to_string())
