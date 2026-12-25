"""
Illustrative population models for the snow leopard and the Indus river dolphin
(term paper, ENGG 562 / ENV 462). Not calibrated forecasts: every parameter is
an assumption drawn from a stated range. Results are medians and 10th-90th
percentile ranges across 500 Monte Carlo runs.

Reproduces the numbers reported in the paper:
  - Snow leopard scenarios (2075 medians): control 162.4; RCP4.5 no action 134.4;
    RCP4.5 community measures 137.5; RCP8.5 no action 105.6; RCP8.5 community 111.0.
  - Dolphin scenarios (2075 medians): no action 742.5; minimum flows 956.3;
    difference 213.7.
  - Sensitivity tables (one parameter at a time; Monte Carlo rank correlation).

Run:    python3 indus_wildlife_models.py
Needs:  numpy, pandas, scipy, matplotlib
Writes: adaptation_scenarios.csv, sensitivity_ranking.csv,
        dolphin_sensitivity_oat.csv, snow_leopard_rcp_scenarios.png,
        dolphin_scenarios.png (in the folder where it is run)
"""
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

N_RUNS = 500
START, END = 2025, 2075
YEARS = np.arange(START, END + 1)
T = len(YEARS)

# Warming above 1850-1900 in 2025 (assumed observed level).
W_2025 = 1.4
# IPCC AR6 very likely ranges for 2081-2100 (SSP2-4.5 ~ RCP4.5, SSP5-8.5 ~ RCP8.5).
AR6 = {"RCP4.5": (2.1, 3.5), "RCP8.5": (3.3, 5.7)}

# ---------------------------------------------------------------------------
# Snow leopard model
# ---------------------------------------------------------------------------
def draw_snow(rng):
    """Parameter sets in a fixed order so that results are reproducible."""
    return {
        "N0": rng.uniform(155, 167, N_RUNS),
        "K": rng.uniform(150, 210, N_RUNS),
        "r": rng.uniform(0.04, 0.07, N_RUNS),
        "hab": rng.uniform(0.06, 0.10, N_RUNS),
        "prey": rng.uniform(0.05, 0.09, N_RUNS),
        "kb": rng.uniform(0.0025, 0.0075, N_RUNS),
        "kc": rng.uniform(0.02, 0.06, N_RUNS),
    }


def warming_paths(rng):
    """Warming by 2075 above 2025, drawn from AR6 ranges minus the 2025 level."""
    w = {k: rng.uniform(lo, hi, N_RUNS) - W_2025 for k, (lo, hi) in AR6.items()}
    w["none"] = np.zeros(N_RUNS)
    return w


def simulate_snow(w75, p, kc_factor=1.0):
    """Logistic growth toward a carrying capacity that falls as habitat and prey are lost.
    Warming rises in a straight line from 0 (2025) to w75 (2075)."""
    rise = w75[:, None] * (np.arange(T)[None, :] / (END - START))
    hab = np.clip(1 - p["hab"][:, None] * rise, 0, 1)
    prey = np.clip(1 - p["prey"][:, None] * rise, 0, 1)
    K = p["K"][:, None] * hab * prey
    kill = p["kb"][:, None] + p["kc"][:, None] * kc_factor * (1 - prey)
    N = np.zeros((len(w75), T))
    N[:, 0] = p["N0"]
    for t in range(T - 1):
        n = N[:, t]
        growth = p["r"] * n * (1 - n / np.maximum(K[:, t], 1e-6))
        N[:, t + 1] = np.maximum(n + growth - kill[:, t] * n, 0)
    return N


# ---------------------------------------------------------------------------
# Indus river dolphin model
# ---------------------------------------------------------------------------
def draw_dolphin(rng):
    """Continues the same random stream as the snow leopard draws (as in the notebook)."""
    return {
        "r": rng.uniform(0.02, 0.04, N_RUNS),
        "loss": rng.uniform(0.002, 0.006, N_RUNS),
        "qmin": rng.uniform(0.4, 0.6, N_RUNS),
        "strand": rng.uniform(0.05, 0.15, N_RUNS),
    }


def simulate_dolphin(p, n0, loss_factor=1.0, K0=2300.0):
    """Logistic growth toward habitat-limited capacity. Flow falls in a straight line;
    habitat is lost once flow drops below qmin; mortality rises with flow lost."""
    r, loss, qmin, strand = p["r"], p["loss"], p["qmin"], p["strand"]
    N = np.zeros((N_RUNS, T))
    N[:, 0] = n0
    flows = np.zeros((N_RUNS, T))
    for t in range(T):
        flow = np.clip(1 - loss * loss_factor * t, 0, 1)
        flows[:, t] = flow
        suit = np.clip((flow - qmin) / (1 - qmin), 0, 1)
        K = K0 * suit
        if t < T - 1:
            n = N[:, t]
            mort = 0.02 + strand * (1 - flow)
            growth = r * n * (1 - n / np.maximum(K, 1e-6))
            N[:, t + 1] = np.maximum(n + growth - mort * n, 0)
    return N, flows


def summary(arr):
    p10, p50, p90 = np.percentile(arr, [10, 50, 90])
    return p50, p10, p90


# ---------------------------------------------------------------------------
# Main: reproduce the paper's numbers and write outputs
# ---------------------------------------------------------------------------
def main():
    # Snow leopard draws: one generator, fixed order (parameters, then warming).
    rng = np.random.default_rng(42)
    P = draw_snow(rng)
    W = warming_paths(rng)

    # Scenarios
    rows = []
    snow_runs = {}
    for scen, key, kcf in [("No warming (control)", "none", 1.0),
                           ("No action", "RCP4.5", 1.0),
                           ("Community measures", "RCP4.5", 0.5),
                           ("No action", "RCP8.5", 1.0),
                           ("Community measures", "RCP8.5", 0.5)]:
        N = simulate_snow(W[key], P, kcf)
        snow_runs[(scen, key)] = N
        med, p10, p90 = summary(N[:, -1])
        rows.append({"species": "Snow leopard", "scenario": scen,
                     "climate_input": key, "pop_2025_median": round(float(np.median(P["N0"])), 1),
                     "pop_2075_median": round(float(med), 1),
                     "pop_2075_p10": round(float(p10), 1), "pop_2075_p90": round(float(p90), 1),
                     "share_runs_below_half_2025": round(float(np.mean(N[:, -1] < 0.5 * P["N0"])), 3)})

    # Dolphin: no action and minimum flows (flow loss halved), same parameter sets.
    D = draw_dolphin(rng)
    d_no, F_no = simulate_dolphin(D, 2100.0, 1.0)
    d_min, F_min = simulate_dolphin(D, 2100.0, 0.5)
    for scen, N in [("No action", d_no), ("Minimum flows", d_min)]:
        med, p10, p90 = summary(N[:, -1])
        rows.append({"species": "Indus dolphin", "scenario": scen,
                     "climate_input": "flow trend (not RCP-linked)", "pop_2025_median": 2100.0,
                     "pop_2075_median": round(float(med), 1),
                     "pop_2075_p10": round(float(p10), 1), "pop_2075_p90": round(float(p90), 1),
                     "share_runs_below_half_2025": round(float(np.mean(N[:, -1] < 1050)), 3)})
    diff = np.median(d_min[:, -1]) - np.median(d_no[:, -1])
    print(f"Dolphin difference of 2075 medians (minimum flows minus no action): {diff:.1f}")

    scen_df = pd.DataFrame(rows)
    scen_df.to_csv("adaptation_scenarios.csv", index=False)
    print(scen_df.to_string(index=False))

    # Snow leopard one-at-a-time sensitivity (others at median; RCP4.5 warming median).
    med = {k: float(np.median(v)) for k, v in P.items()}
    w_med = float(np.median(W["RCP4.5"]))

    def pop2075(over):
        p = {k: np.array([over.get(k, med[k])]) for k in med}
        w = np.array([over.get("W", w_med)])
        return float(simulate_snow(w, p)[0, -1])

    ranges = [("N0 (2025 count)", "N0", 155, 167), ("K (carrying capacity)", "K", 150, 210),
              ("r (growth rate)", "r", 0.04, 0.07), ("hab (habitat loss per degree)", "hab", 0.06, 0.10),
              ("prey (prey loss per degree)", "prey", 0.05, 0.09),
              ("kb (base killing rate)", "kb", 0.0025, 0.0075),
              ("kc (conflict killing rate)", "kc", 0.02, 0.06),
              ("warming by 2075 (RCP4.5 range)", "W", AR6["RCP4.5"][0] - W_2025,
               AR6["RCP4.5"][1] - W_2025)]
    srows = []
    for label, key, lo, hi in ranges:
        a, b = pop2075({key: lo}), pop2075({key: hi})
        srows.append({"parameter": label, "low_value": lo, "high_value": hi,
                      "pop_2075_at_low": round(a, 1), "pop_2075_at_high": round(b, 1),
                      "swing": round(abs(b - a), 1)})
    sens = pd.DataFrame(srows).sort_values("swing", ascending=False).reset_index(drop=True)
    sens.insert(0, "rank", np.arange(1, len(sens) + 1))
    sens.to_csv("sensitivity_ranking.csv", index=False)

    # Dolphin one-at-a-time swing, others at range midpoints, N0 included.
    mid = {"r": 0.03, "loss": 0.004, "qmin": 0.5, "strand": 0.10, "N0": 2100.0}
    rng_ = {"r": (0.02, 0.04), "loss": (0.002, 0.006), "qmin": (0.4, 0.6),
            "strand": (0.05, 0.15), "N0": (2000.0, 2100.0)}

    def run_oat(k, value):
        v = dict(mid)
        v[k] = value
        p = {key: np.full(N_RUNS, v[key]) for key in ("r", "loss", "qmin", "strand")}
        N, _ = simulate_dolphin(p, v["N0"], 1.0)
        return float(np.median(N[:, -1]))

    oat = []
    for k, (lo, hi) in rng_.items():
        a, b = run_oat(k, lo), run_oat(k, hi)
        oat.append({"parameter": k, "low": lo, "high": hi, "pop_low": round(a, 1),
                    "pop_high": round(b, 1), "swing": round(abs(b - a), 1)})
    oat = sorted(oat, key=lambda x: -x["swing"])
    pd.DataFrame(oat).to_csv("dolphin_sensitivity_oat.csv", index=False)
    print("Dolphin one-at-a-time swing:")
    for o in oat:
        print(f"  {o['parameter']:6s} low {o['low']:<8g} high {o['high']:<8g} "
              f"pop_low {o['pop_low']:7.1f} pop_high {o['pop_high']:7.1f} swing {o['swing']:6.1f}")

    print("Spearman rho with 2075 population, no action (Monte Carlo):")
    for k in ["r", "loss", "qmin", "strand"]:
        rho, pv = spearmanr(D[k], d_no[:, -1])
        print(f"  {k:6s} rho {rho:+.2f}  p {pv:.3g}")

    # Figures (plain matplotlib; the paper's versions were drawn with the figure-style helpers)
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.0))
    for F, c, ls, lab in [(F_no, "#B5532F", "-", "No action"), (F_min, "#2A6F97", "--", "Minimum flows")]:
        a.plot(YEARS, np.percentile(F * 100, 50, axis=0), color=c, ls=ls, label=lab)
        a.fill_between(YEARS, np.percentile(F * 100, 10, axis=0), np.percentile(F * 100, 90, axis=0),
                       color=c, alpha=0.15)
    a.set_ylabel("River flow (% of current)"); a.set_xlabel("Year"); a.set_ylim(0, 105); a.legend(frameon=False)
    for N, c, ls, lab in [(d_no, "#B5532F", "-", "No action"), (d_min, "#2A6F97", "--", "Minimum flows")]:
        b.plot(YEARS, np.percentile(N, 50, axis=0), color=c, ls=ls, label=lab)
        b.fill_between(YEARS, np.percentile(N, 10, axis=0), np.percentile(N, 90, axis=0), color=c, alpha=0.15)
    b.axhline(1050, color="black", ls=":", lw=1)
    b.set_ylabel("Indus dolphins in Pakistan"); b.set_xlabel("Year"); b.legend(frameon=False)
    fig.tight_layout(); fig.savefig("dolphin_scenarios.png", dpi=300); plt.close(fig)

    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 3.4))
    for key, c in [("RCP4.5", "#1F3B2D"), ("RCP8.5", "#B5532F")]:
        path = W[key][:, None] * (YEARS - START)[None, :] / (END - START)
        a.plot(YEARS, np.percentile(path, 50, axis=0), color=c, label=key)
        a.fill_between(YEARS, np.percentile(path, 10, axis=0), np.percentile(path, 90, axis=0), color=c, alpha=0.2)
    a.set_ylabel("Warming above 2025 (°C)"); a.set_xlabel("Year"); a.legend(frameon=False)
    for (scen, key), c, ls in [(("No action", "RCP4.5"), "#1F3B2D", "-"),
                               (("Community measures", "RCP4.5"), "#2A6F97", "--"),
                               (("No action", "RCP8.5"), "#B5532F", "-")]:
        N = snow_runs[(scen, key)]
        b.plot(YEARS, np.percentile(N, 50, axis=0), color=c, ls=ls, label=f"{scen}, {key}")
        b.fill_between(YEARS, np.percentile(N, 10, axis=0), np.percentile(N, 90, axis=0), color=c, alpha=0.12)
    b.set_ylabel("Snow leopards in Pakistan"); b.set_xlabel("Year")
    b.legend(frameon=False, fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.2))
    fig.tight_layout(); fig.savefig("snow_leopard_rcp_scenarios.png", dpi=300); plt.close(fig)


if __name__ == "__main__":
    main()
