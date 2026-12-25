"""PK-POWER: a MESSAGE-style least-cost capacity expansion model of Pakistan's grid.

Linear programme solved with HiGHS (scipy.optimize.linprog).
- Periods: 2025 (base year, existing fleet only), 2030, 2035, 2040, 2045, 2050
- Each period is represented by 5 representative days x 24 hours (see profiles.py)
- Decision variables: new capacity of candidate technologies, hourly dispatch,
  battery charge/discharge/state of charge, unserved energy
- Objective: discounted sum of annualised investment, fixed O&M, fuel, variable O&M,
  unserved-energy penalty and (optional) carbon tax, over 2025-2050
- Constraints: hourly energy balance, availability and capacity factors, hydro daily
  energy budgets, nuclear minimum load, storage dynamics, build-rate limits,
  reserve margin, and optional policy constraints (renewable share, emission cap,
  minimum RLNG offtake for the validation run)

Units: MW, MWh, USD. Objective in million USD (2024 dollars).
"""
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import coo_matrix

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
PERIODS = [2025, 2030, 2035, 2040, 2045, 2050]
STEP = 5
BASE_YEAR = 2025

DEFAULTS = dict(
    demand_base_TWh=136.76,      # IGCEP 2025-35 Table E1, 2024 (Low BAU base); used for 2025 because FY25 grid output was flat
    growth_to_2035=0.035,        # SSP2 / IGCEP "Medium" energy CAGR
    growth_after_2035=0.030,     # assumption: growth slows to ~85% of the pre-2035 rate
    discount_rate=0.10,          # IGCEP 2025-35 Table 5-1 (generic WACC)
    fuel_mult={},                # e.g. {"rlng": 1.2}
    capex_override={},           # e.g. {"solar": (489, 330)} (2025, 2050) USD/kW
    hydro_mult=1.0,              # scales hydro energy budgets (wet/dry years, climate)
    cooling_uplift=0.0,          # extra summer demand fraction by 2050 (climate warming), linear from 2025
    rooftop_extra_GW={},         # extra behind-the-meter solar beyond IGCEP assumptions {year: GW}
    re_share={},                 # minimum renewable (incl. hydro) generation share {year: share}
    emission_cap={},             # {year: MtCO2 per year}
    carbon_tax={},               # {year: USD/tCO2}
    voll=1000.0,                 # USD/MWh penalty for unserved energy (assumption)
    reserve_margin=0.10,         # firm capacity >= (1+RM) x peak demand
    min_rlng_share={},           # validation: {year: minimum share of generation from existing RLNG}
    build=True,                  # allow new builds
    max_add_mult={},             # scale build-rate limits per tech
    cum_new_cap={},              # upper bound on cumulative new capacity {tech: {year: MW}}
    min_share={},                # validation calibration: {tech: {year: minimum generation share}}
    max_share={},                # supply limits: {tech: {year: maximum generation share}}
    max_energy={},               # supply limits: {tech: {year: maximum annual generation, TWh}}
    avail_override={},           # {tech: {year: max availability}} (e.g. observed Thar constraint in 2025)
    periods=None,                # subset of PERIODS to model (e.g. [2025] for the validation run)
)


def load_inputs():
    tech = pd.read_csv(DATA / "technologies.csv").set_index("tech")
    fuels = pd.read_csv(DATA / "fuels.csv").set_index("fuel")
    ex = pd.read_csv(DATA / "existing_capacity_MW.csv").set_index("tech")
    prof = pd.read_csv(DATA / "profiles.csv")
    return tech, fuels, ex, prof


SHAPE = pd.read_csv(DATA / "capex_shape.csv").set_index("tech")  # published capex decline paths


def crf(r, n):
    return r / (1 - (1 + r) ** -n)


def demand_index(p, g1, g2):
    if p <= 2035:
        return (1 + g1) ** (p - 2025)
    return (1 + g1) ** (2035 - 2025) * (1 + g2) ** (p - 2035)


class LP:
    """Small helper to assemble a sparse LP."""
    def __init__(self):
        self.n = 0; self.c = []; self.lb = []; self.ub = []; self.names = {}
        self.ub_rows, self.ub_cols, self.ub_vals, self.b_ub = [], [], [], []
        self.eq_rows, self.eq_cols, self.eq_vals, self.b_eq = [], [], [], []
        self.ub_tags, self.eq_tags = [], []

    def var(self, key, cost=0.0, lb=0.0, ub=None):
        self.names[key] = self.n; self.c.append(cost); self.lb.append(lb); self.ub.append(ub)
        self.n += 1
        return self.n - 1

    def add_ub(self, coefs, rhs, tag=None):
        r = len(self.b_ub)
        for j, v in coefs:
            self.ub_rows.append(r); self.ub_cols.append(j); self.ub_vals.append(v)
        self.b_ub.append(rhs); self.ub_tags.append(tag)

    def add_eq(self, coefs, rhs, tag=None):
        r = len(self.b_eq)
        for j, v in coefs:
            self.eq_rows.append(r); self.eq_cols.append(j); self.eq_vals.append(v)
        self.b_eq.append(rhs); self.eq_tags.append(tag)

    def solve(self):
        A_ub = coo_matrix((self.ub_vals, (self.ub_rows, self.ub_cols)), shape=(len(self.b_ub), self.n)).tocsr()
        A_eq = coo_matrix((self.eq_vals, (self.eq_rows, self.eq_cols)), shape=(len(self.b_eq), self.n)).tocsr()
        res = linprog(self.c, A_ub=A_ub, b_ub=self.b_ub, A_eq=A_eq, b_eq=self.b_eq,
                      bounds=list(zip(self.lb, self.ub)), method="highs")
        return res


def run(params=None, return_lp=False):
    P = dict(DEFAULTS); P.update(params or {})
    PERIODS = P["periods"] or globals()["PERIODS"]
    tech, fuels, ex, prof = load_inputs()
    r = P["discount_rate"]
    days = prof.day.unique().tolist()
    hours = list(range(24))
    pr = prof.set_index(["day", "hour"])
    weight = prof.groupby("day").weight.first().to_dict()

    gens = [t for t in tech.index if t != "bess"]
    cands = [t for t in tech.index if tech.loc[t, "group"] == "candidate"]
    renewable = [t for t in gens if tech.loc[t, "renewable"] == 1]

    def capex(t, v):
        c0, c1 = P["capex_override"].get(t, (tech.loc[t, "capex_2025_usd_per_kW"], tech.loc[t, "capex_2050_usd_per_kW"]))
        if t in SHAPE.index and SHAPE.loc[t, "2050"] < 1:
            # follow the published decline path: share of the 2025-2050 decline reached by year v
            frac = (1 - SHAPE.loc[t, str(v)]) / (1 - SHAPE.loc[t, "2050"])
            return c0 + (c1 - c0) * frac
        return c0 + (c1 - c0) * (v - 2025) / 25

    def varcost(t, p):
        f = tech.loc[t, "fuel"]
        price = fuels.loc[f, "price_usd_per_GJ"] * P["fuel_mult"].get(f, 1.0)
        return tech.loc[t, "heat_rate_GJ_per_MWh"] * price + tech.loc[t, "vom_usd_per_MWh"] + \
            P["carbon_tax"].get(p, 0.0) * ef(t)

    def ef(t):
        f = tech.loc[t, "fuel"]
        return tech.loc[t, "heat_rate_GJ_per_MWh"] * fuels.loc[f, "emission_factor_tCO2_per_GJ"]

    def cf(t, d, h):
        if t in ("solar", "solar_ex"):
            return pr.loc[(d, h), "solar_cf"]
        if t == "wind":
            return pr.loc[(d, h), "wind_new_cf"]
        if t == "wind_ex":
            return pr.loc[(d, h), "wind_ex_cf"]
        return tech.loc[t, "max_avail"]

    def cf_p(t, p, d, h):
        ov = P["avail_override"].get(t, {})
        return ov[p] if p in ov else cf(t, d, h)

    # ---------- demand ----------
    D = {}
    for p in PERIODS:
        avg_MW = P["demand_base_TWh"] * 1e6 / 8760 * demand_index(p, P["growth_to_2035"], P["growth_after_2035"])
        cool = P["cooling_uplift"] * (p - 2025) / 25
        roof = P["rooftop_extra_GW"].get(p, 0.0) * 1000
        for d in days:
            for h in hours:
                load = pr.loc[(d, h), "load"] * (1 + (cool if d.startswith("summer") else 0.0))
                D[p, d, h] = max(avg_MW * load - roof * pr.loc[(d, h), "rooftop_cf"], 0.15 * avg_MW)
    peak = {p: max(D[p, d, h] for d in days for h in hours) for p in PERIODS}

    lp = LP()
    # ---------- investment variables ----------
    newcap = {}
    for t in cands:
        for v in PERIODS:
            if P["build"] and v >= tech.loc[t, "earliest_build"]:
                life = tech.loc[t, "life_yr"]
                # annualised capex + FOM, charged in every period the vintage is alive (within horizon)
                alive = [q for q in PERIODS if v <= q < v + life]
                ann = (capex(t, v) * 1000 * crf(r, life) + tech.loc[t, "fom_usd_per_kW_yr"] * 1000)
                if t == "bess":  # capex given per kW of a 4-hour system
                    ann = capex(t, v) * 1000 * crf(r, life) + tech.loc[t, "fom_usd_per_kW_yr"] * 1000
                cost = sum(ann * STEP / (1 + r) ** (q - BASE_YEAR) for q in alive) / 1e6
                ub = tech.loc[t, "max_add_MW_per_period"] * P["max_add_mult"].get(t, 1.0)
                newcap[t, v] = lp.var(("new", t, v), cost=cost, ub=ub)

    def alive_new(t, p):
        life = tech.loc[t, "life_yr"]
        return [newcap[t, v] for v in PERIODS if (t, v) in newcap and v <= p < v + life]

    def excap(t, p):
        return float(ex.loc[t, str(p)]) if t in ex.index else 0.0

    # ---------- operation variables ----------
    gen, ch, dis, soc, ue = {}, {}, {}, {}, {}
    for p in PERIODS:
        df = STEP / (1 + r) ** (p - BASE_YEAR) / 1e6
        for d in days:
            w = weight[d]
            for h in hours:
                for t in gens:
                    if excap(t, p) == 0 and not alive_new(t, p):
                        continue
                    gen[t, p, d, h] = lp.var(("gen", t, p, d, h), cost=w * varcost(t, p) * df)
                ch[p, d, h] = lp.var(("ch", p, d, h))
                dis[p, d, h] = lp.var(("dis", p, d, h))
                soc[p, d, h] = lp.var(("soc", p, d, h))
                ue[p, d, h] = lp.var(("ue", p, d, h), cost=w * P["voll"] * df)

    eta = 0.85 ** 0.5
    for p in PERIODS:
        bess_P_ex, bess_E_ex = excap("bess_ex_MW", p), excap("bess_ex_MWh", p)
        bnew = alive_new("bess", p)
        for d in days:
            for h in hours:
                # energy balance
                coefs = [(gen[t, p, d, h], 1.0) for t in gens if (t, p, d, h) in gen]
                coefs += [(dis[p, d, h], 1.0), (ch[p, d, h], -1.0), (ue[p, d, h], 1.0)]
                lp.add_eq(coefs, D[p, d, h], tag=("bal", p, d, h))
                # availability / capacity factor
                for t in gens:
                    if (t, p, d, h) not in gen:
                        continue
                    if t == "hydro":
                        lp.add_ub([(gen[t, p, d, h], 1.0)], excap(t, p))
                        continue
                    f = cf_p(t, p, d, h)
                    coefs = [(gen[t, p, d, h], 1.0)] + [(j, -f) for j in alive_new(t, p)]
                    lp.add_ub(coefs, f * excap(t, p))
                    mn = tech.loc[t, "min_cf"]
                    if mn > 0:
                        coefs = [(gen[t, p, d, h], -1.0)] + [(j, mn) for j in alive_new(t, p)]
                        lp.add_ub(coefs, -mn * excap(t, p))
                # storage
                prev = soc[p, d, (h - 1) % 24]
                lp.add_eq([(soc[p, d, h], 1.0), (prev, -1.0), (ch[p, d, h], -eta), (dis[p, d, h], 1 / eta)], 0.0)
                lp.add_ub([(soc[p, d, h], 1.0)] + [(j, -4.0) for j in bnew], bess_E_ex)
                lp.add_ub([(ch[p, d, h], 1.0)] + [(j, -1.0) for j in bnew], bess_P_ex)
                lp.add_ub([(dis[p, d, h], 1.0)] + [(j, -1.0) for j in bnew], bess_P_ex)
            # hydro daily energy budget
            if ("hydro", p, d, 0) in gen:
                if "hydro_energy_TWh" in ex.index:
                    # annual energy from observed FY25 output + published project energies, shaped by the seasonal profile
                    k = excap("hydro_energy_TWh", p) * 1e6 / (24 * sum(weight[dd] * pr.loc[(dd, 0), "hydro_cf"] for dd in days))
                else:
                    k = excap("hydro", p)
                budget = k * pr.loc[(d, 0), "hydro_cf"] * 24 * P["hydro_mult"]
                lp.add_ub([(gen["hydro", p, d, h], 1.0) for h in hours], budget)
        # cumulative build limits (e.g. IGCEP pace)
        for t, lim in P["cum_new_cap"].items():
            if p in lim and alive_new(t, p):
                lp.add_ub([(j, 1.0) for j in alive_new(t, p)], lim[p], tag=("cum", t, p))
        # reserve margin
        coefs, rhs = [], -(1 + P["reserve_margin"]) * peak[p]
        for t in gens:
            fc = tech.loc[t, "firm_credit"]
            rhs += fc * excap(t, p)
            coefs += [(j, -fc) for j in alive_new(t, p)]
        rhs += 0.8 * bess_P_ex
        coefs += [(j, -tech.loc["bess", "firm_credit"]) for j in bnew]
        lp.add_ub(coefs, rhs, tag=("reserve", p))

        allgen = [(t, d, h) for t in gens for d in days for h in hours if (t, p, d, h) in gen]
        # renewable share policy
        s = P["re_share"].get(p)
        if s:
            coefs = [(gen[t, p, d, h], weight[d] * (s - (1.0 if t in renewable else 0.0))) for t, d, h in allgen]
            lp.add_ub(coefs, 0.0, tag=("re_share", p))
        # emission cap (Mt/yr)
        cap = P["emission_cap"].get(p)
        if cap is not None:
            coefs = [(gen[t, p, d, h], weight[d] * ef(t) / 1e6) for t, d, h in allgen if ef(t) > 0]
            lp.add_ub(coefs, cap, tag=("co2cap", p))
        # validation: minimum RLNG offtake (take-or-pay contracts)
        mins = {"rlng_ex": P["min_rlng_share"]}
        mins.update(P["min_share"])
        for tt, yrs in mins.items():
            m = yrs.get(p)
            if m:
                coefs = [(gen[t, p, d, h], weight[d] * (m - (1.0 if t == tt else 0.0))) for t, d, h in allgen]
                lp.add_ub(coefs, 0.0, tag=("min_share", tt, p))
        for tt, yrs in P["max_share"].items():
            m = yrs.get(p)
            if m is not None:
                coefs = [(gen[t, p, d, h], weight[d] * ((1.0 if t == tt else 0.0) - m)) for t, d, h in allgen]
                lp.add_ub(coefs, 0.0, tag=("max_share", tt, p))
        for tt, yrs in P["max_energy"].items():
            m = yrs.get(p)
            if m is not None:
                coefs = [(gen[t, p, d, h], weight[d] / 1e6) for t, d, h in allgen if t == tt]
                if coefs:
                    lp.add_ub(coefs, m, tag=("max_energy", tt, p))

    res = lp.solve()
    if res.status != 0:
        raise RuntimeError(f"LP failed: {res.message}")
    x = res.x

    # ---------- results ----------
    out_cap, out_gen, out_sum = [], [], []
    duals_ub = res.ineqlin.marginals
    tagidx = {tag: i for i, tag in enumerate(lp.ub_tags) if tag is not None}
    for p in PERIODS:
        df = STEP / (1 + r) ** (p - BASE_YEAR)
        for t in gens + ["bess"]:
            if t == "bess":
                c = excap("bess_ex_MW", p) + sum(x[j] for j in alive_new("bess", p))
            else:
                c = excap(t, p) + sum(x[j] for j in alive_new(t, p))
            out_cap.append(dict(period=p, tech=t, MW=c))
        tot_gen, re_gen, co2, fuel_cost, curt = 0.0, 0.0, 0.0, 0.0, 0.0
        for t in gens:
            e = sum(weight[d] * x[gen[t, p, d, h]] for d in days for h in hours if (t, p, d, h) in gen)
            out_gen.append(dict(period=p, tech=t, TWh=e / 1e6))
            tot_gen += e
            if t in renewable:
                re_gen += e
            co2 += e * ef(t)
            fuel_cost += e * varcost(t, p)
            if t in ("solar", "solar_ex", "wind", "wind_ex"):
                pot = sum(weight[d] * cf(t, d, h) * (excap(t, p) + sum(x[j] for j in alive_new(t, p)))
                          for d in days for h in hours)
                curt += pot - e
        demand = sum(weight[d] * D[p, d, h] for d in days for h in hours)
        unserved = sum(weight[d] * x[ue[p, d, h]] for d in days for h in hours)
        inv = 0.0
        for (t, v), j in newcap.items():
            if v <= p < v + tech.loc[t, "life_yr"]:
                inv += x[j] * (capex(t, v) * 1000 * crf(r, tech.loc[t, "life_yr"]) + tech.loc[t, "fom_usd_per_kW_yr"] * 1000)
        row = dict(period=p, demand_TWh=demand / 1e6, gen_TWh=tot_gen / 1e6, re_share=re_gen / tot_gen,
                   co2_Mt=co2 / 1e6, grid_ef_kg_per_kWh=co2 / tot_gen, unserved_TWh=unserved / 1e6,
                   vre_curtailed_TWh=curt / 1e6, peak_GW=peak[p] / 1000,
                   annual_cost_busd=(inv + fuel_cost - P["carbon_tax"].get(p, 0) * co2) / 1e9,
                   new_inv_annuity_busd=inv / 1e9, fuel_vom_busd=(fuel_cost - P["carbon_tax"].get(p, 0) * co2) / 1e9)
        for name in ("co2cap", "re_share", "reserve"):
            if (name, p) in tagidx:
                row[f"dual_{name}"] = -duals_ub[tagidx[name, p]] / df  # undiscounted, M$ per unit RHS per year
        if ("co2cap", p) in tagidx:
            row["carbon_price_usd_per_t"] = -duals_ub[tagidx["co2cap", p]] / df  # M$ per Mt = $/t
        out_sum.append(row)
    summary = pd.DataFrame(out_sum)
    summary["npv_busd"] = res.fun / 1e3
    result = dict(capacity=pd.DataFrame(out_cap), generation=pd.DataFrame(out_gen), summary=summary,
                  npv_busd=res.fun / 1e3, params=P)
    # hourly dispatch (MW) for every period, representative day and hour
    hourly = []
    for p in PERIODS:
        for d in days:
            for h in hours:
                row = dict(period=p, day=d, hour=h, demand=D[p, d, h], bess_dis=x[dis[p, d, h]], bess_ch=x[ch[p, d, h]])
                for t in gens:
                    row[t] = x[gen[t, p, d, h]] if (t, p, d, h) in gen else 0.0
                hourly.append(row)
    result["hourly"] = pd.DataFrame(hourly)
    if return_lp:
        result["lp"] = lp; result["res"] = res
    return result


if __name__ == "__main__":
    import time
    t0 = time.time()
    out = run()
    print(f"solved in {time.time() - t0:.1f} s; NPV {out['npv_busd']:.1f} bn USD")
    print(out["summary"].round(3).to_string())
    print(out["capacity"].pivot(index="tech", columns="period", values="MW").round(0).to_string())
    print(out["generation"].pivot(index="tech", columns="period", values="TWh").round(1).to_string())
