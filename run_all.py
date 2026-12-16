"""Run every experiment of the paper with one command:   python run_all.py

Writes all tables to results/ and all figures to figures/.
Every number in the paper is produced by this script (fixed seeds).
"""
import json
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT))
from arl_theory import (TARGET_ARL0, arl_cusum, arl_ewma, arl_shewhart,  # noqa: E402
                        calibrate_cusum_h, calibrate_ewma_L, ewma_halfwidth)
from simulation import CHART_NAMES, simulate_run_lengths  # noqa: E402

SEED = 20261216
N_REPS = 30          # independent replications (different random seeds)
RUNS_PER_REP = 1000  # run lengths simulated per replication
SHIFTS = [0.0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
RES = ROOT / "results"
FIG = ROOT / "figures"
RES.mkdir(exist_ok=True)
FIG.mkdir(exist_ok=True)
plt.rcParams.update({"font.size": 9, "figure.dpi": 150, "savefig.bbox": "tight"})
COLORS = ["#555555", "#d62728", "#1f77b4", "#2ca02c"]
MARKERS = ["s", "o", "^", "v"]


def ci95(values):
    v = np.asarray(values, float)
    m = v.mean()
    half = stats.t.ppf(0.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return m, m - half, m + half


def holm(pvals):
    p = np.asarray(pvals)
    order = np.argsort(p)
    adj = np.empty_like(p)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (len(p) - rank) * p[i])
        adj[i] = min(1.0, running)
    return adj


def design_for(k=0.5, lam1=0.1, lam2=0.2):
    h = calibrate_cusum_h(k)
    L1, L2 = calibrate_ewma_L(lam1), calibrate_ewma_L(lam2)
    return {"cusum_k": k, "cusum_h": h,
            "ewma1_lam": lam1, "ewma1_L": L1, "ewma1_c": ewma_halfwidth(lam1, L1),
            "ewma2_lam": lam2, "ewma2_L": L2, "ewma2_c": ewma_halfwidth(lam2, L2)}


def theory_arls(d, mean=0.0, sd=1.0):
    return [arl_shewhart(3.0, mean, sd), arl_cusum(d["cusum_k"], d["cusum_h"], mean, sd),
            arl_ewma(d["ewma1_lam"], d["ewma1_L"], mean, sd),
            arl_ewma(d["ewma2_lam"], d["ewma2_L"], mean, sd)]


def replicate(design, delta, reps=N_REPS, runs=RUNS_PER_REP, stream=0, **kw):
    """Return (reps, 4) matrix of per-replication mean run length."""
    seeds = np.random.SeedSequence([SEED, stream, int(round(delta * 1000))]).spawn(reps)
    out = np.empty((reps, 4))
    pooled = []
    for r, s in enumerate(seeds):
        rl = simulate_run_lengths(design, delta, runs, np.random.default_rng(s), **kw)
        if kw.get("tau", 0):
            tau = kw["tau"]
            # conditional delay: samples from the first shifted sample (=1) to the signal;
            # runs with a false alarm before the shift are excluded
            d = np.where(rl > tau, rl - tau, np.nan).astype(float)
            out[r] = np.nanmean(d, axis=1)
            pooled.append(d)
        else:
            out[r] = rl.mean(axis=1)
            pooled.append(rl)
    return out, np.concatenate(pooled, axis=1)


def main():
    t0 = time.time()
    design = design_for()
    summary = {"design": design, "target_arl0": TARGET_ARL0, "seed": SEED,
               "n_reps": N_REPS, "runs_per_rep": RUNS_PER_REP}
    print("Calibrated design:", json.dumps(design, indent=1))

    # ------------------------------------------------ E1: zero-state ARL (main result)
    rows, rep_store = [], {}
    for delta in SHIFTS:
        rep, pooled = replicate(design, delta, stream=1)
        rep_store[delta] = rep
        th = theory_arls(design, mean=delta)
        for j, name in enumerate(CHART_NAMES):
            m, lo, hi = ci95(rep[:, j])
            rows.append({"shift": delta, "chart": name, "arl_sim": m, "ci_lo": lo, "ci_hi": hi,
                         "sdrl": pooled[j].std(ddof=1), "arl_theory": th[j],
                         "rel_err_pct": 100 * (m - th[j]) / th[j]})
        print(f"E1 shift {delta}: done ({time.time() - t0:.0f}s)")
    e1 = pd.DataFrame(rows)
    e1.to_csv(RES / "e1_zero_state_arl.csv", index=False)

    # paired tests vs Shewhart (Wilcoxon signed-rank on replication ARLs, Holm-adjusted)
    trows = []
    for delta in SHIFTS:
        rep = rep_store[delta]
        for j in range(1, 4):
            diff = rep[:, j] - rep[:, 0]
            p = stats.wilcoxon(rep[:, j], rep[:, 0]).pvalue
            m, lo, hi = ci95(diff)
            trows.append({"shift": delta, "chart": CHART_NAMES[j], "mean_diff_vs_shewhart": m,
                          "diff_ci_lo": lo, "diff_ci_hi": hi,
                          "pct_change": 100 * m / rep[:, 0].mean(), "p_raw": p})
    tests = pd.DataFrame(trows)
    tests["p_holm"] = holm(tests["p_raw"].values)
    tests.to_csv(RES / "e1_paired_tests.csv", index=False)

    # ------------------------------------------- E2: steady-state detection delay (tau=50)
    rows = []
    for delta in SHIFTS[1:]:
        rep, _ = replicate(design, delta, runs=500, stream=2, tau=50)
        for j, name in enumerate(CHART_NAMES):
            m, lo, hi = ci95(rep[:, j])
            rows.append({"shift": delta, "chart": name, "delay": m, "ci_lo": lo, "ci_hi": hi})
    e2 = pd.DataFrame(rows)
    e2.to_csv(RES / "e2_steady_state_delay.csv", index=False)
    print(f"E2 done ({time.time() - t0:.0f}s)")

    # ------------------------- E3: robustness to non-normal and autocorrelated data
    scenarios = [("Normal (reference)", {}), ("Student-t, 5 df", {"dist": "t5"}),
                 ("Gamma(4), skewed", {"dist": "gamma4"}),
                 ("AR(1), phi = 0.25", {"phi": 0.25}), ("AR(1), phi = 0.50", {"phi": 0.5})]
    rows = []
    for si, (label, kw) in enumerate(scenarios):
        for delta in (0.0, 1.0):
            rep, _ = replicate(design, delta, runs=500, stream=10 + si, **kw)
            for j, name in enumerate(CHART_NAMES):
                m, lo, hi = ci95(rep[:, j])
                rows.append({"scenario": label, "shift": delta, "chart": name,
                             "arl": m, "ci_lo": lo, "ci_hi": hi})
        print(f"E3 {label} done ({time.time() - t0:.0f}s)")
    e3 = pd.DataFrame(rows)
    e3.to_csv(RES / "e3_robustness.csv", index=False)

    # ---------------- E4: effect of estimating mu and sigma from a Phase I sample of size m
    rng = np.random.default_rng(np.random.SeedSequence([SEED, 4]))
    rows = []
    for m_size in (25, 50, 100, 200, 500):
        arl0s = np.empty((1000, 4))
        for b in range(1000):
            ph1 = rng.standard_normal(m_size)
            mu_hat = ph1.mean()
            sig_hat = np.abs(np.diff(ph1)).mean() / 1.128  # moving-range estimator
            # chart sees standardized data (x - mu_hat)/sig_hat with x ~ N(0,1)
            arl0s[b] = theory_arls(design, mean=-mu_hat / sig_hat, sd=1.0 / sig_hat)
        for j, name in enumerate(CHART_NAMES):
            a = arl0s[:, j]
            rows.append({"m": m_size, "chart": name, "mean_arl0": a.mean(),
                         "median_arl0": np.median(a), "p10_arl0": np.percentile(a, 10),
                         "pct_below_200": 100 * (a < 200).mean()})
        print(f"E4 m={m_size} done ({time.time() - t0:.0f}s)")
    e4 = pd.DataFrame(rows)
    e4.to_csv(RES / "e4_phase1_estimation.csv", index=False)

    # --------------------------------------- E5: ablation of design parameters (theory)
    rows = []
    for lam in (0.05, 0.1, 0.2, 0.3, 0.5, 0.75):
        L = calibrate_ewma_L(lam)
        for delta in (0.5, 1.0, 2.0, 3.0):
            rows.append({"chart": "EWMA", "param": "lambda", "value": lam, "limit": L,
                         "shift": delta, "arl": arl_ewma(lam, L, mean=delta)})
    for k in (0.25, 0.5, 0.75, 1.0, 1.5):
        h = calibrate_cusum_h(k)
        for delta in (0.5, 1.0, 2.0, 3.0):
            rows.append({"chart": "CUSUM", "param": "k", "value": k, "limit": h,
                         "shift": delta, "arl": arl_cusum(k, h, mean=delta)})
    e5 = pd.DataFrame(rows)
    e5.to_csv(RES / "e5_design_ablation.csv", index=False)
    print(f"E5 done ({time.time() - t0:.0f}s)")

    # ----------------------------------------- E6: practical translation (illustration)
    # Assumptions (stated in the paper): 1 unit measured every 15 min, line makes
    # 1,000 units/h, specification limits at +-4 sigma (Cpk = 1.33 when centred).
    rows = []
    for delta in (0.5, 1.0, 1.5):
        p_nc = stats.norm.sf(4 - delta) + stats.norm.cdf(-4 - delta)
        p_nc0 = 2 * stats.norm.sf(4)
        for j, name in enumerate(CHART_NAMES):
            arl = e2[(e2["shift"] == delta) & (e2["chart"] == name)]["delay"].iloc[0]
            hours = arl * 0.25
            rows.append({"shift": delta, "chart": name, "hours_to_detect": hours,
                         "units_made": hours * 1000,
                         "extra_nonconforming": hours * 1000 * (p_nc - p_nc0)})
    e6 = pd.DataFrame(rows)
    e6.to_csv(RES / "e6_practical.csv", index=False)

    summary["runtime_s"] = time.time() - t0
    (RES / "summary.json").write_text(json.dumps(summary, indent=2))
    make_figures(e1, e2, e4, e5)
    import make_tables
    make_tables.main()
    print(f"All experiments finished in {time.time() - t0:.0f} s")


def make_figures(e1, e2, e4, e5):
    # Fig 1: zero-state ARL vs shift, simulation (CI bars) + theory (lines)
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    for j, name in enumerate(CHART_NAMES):
        d = e1[(e1.chart == name) & (e1["shift"] > 0)]
        ax.plot(d["shift"], d["arl_theory"], color=COLORS[j], lw=1)
        ax.errorbar(d["shift"], d["arl_sim"], yerr=[d.arl_sim - d.ci_lo, d.ci_hi - d.arl_sim],
                    fmt=MARKERS[j], ms=3.5, color=COLORS[j], label=name, capsize=2)
    ax.set_yscale("log")
    ax.set_xlabel(r"Mean shift $\delta$ (process $\sigma$)")
    ax.set_ylabel("Out-of-control ARL (samples)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(frameon=False)
    fig.savefig(FIG / "fig1_arl_vs_shift.png")
    fig.savefig(FIG / "fig1_arl_vs_shift.pdf")
    plt.close(fig)

    # Fig 2: steady-state delay
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    for j, name in enumerate(CHART_NAMES):
        d = e2[e2.chart == name]
        ax.errorbar(d["shift"], d["delay"], yerr=[d.delay - d.ci_lo, d.ci_hi - d.delay],
                    marker=MARKERS[j], ms=3.5, color=COLORS[j], label=name, capsize=2)
    ax.set_yscale("log")
    ax.set_xlabel(r"Mean shift $\delta$ (process $\sigma$)")
    ax.set_ylabel("Detection delay (samples)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(frameon=False)
    fig.savefig(FIG / "fig2_steady_state_delay.png")
    fig.savefig(FIG / "fig2_steady_state_delay.pdf")
    plt.close(fig)

    # Fig 3: Phase I estimation effect
    fig, ax = plt.subplots(figsize=(3.4, 2.6))
    for j, name in enumerate(CHART_NAMES):
        d = e4[e4.chart == name]
        ax.plot(d["m"], d["pct_below_200"], marker=MARKERS[j], color=COLORS[j], label=name)
    ax.set_xscale("log")
    ax.set_xlabel("Phase I sample size m")
    ax.set_ylabel(r"Charts with ARL$_0$ < 200 (%)")
    ax.grid(alpha=0.3, which="both")
    ax.legend(frameon=False)
    fig.savefig(FIG / "fig3_phase1.png")
    fig.savefig(FIG / "fig3_phase1.pdf")
    plt.close(fig)

    # Fig 4: design ablation
    fig, axes = plt.subplots(1, 2, figsize=(6.8, 2.4), sharey=True)
    for ax, chart, xl in ((axes[0], "EWMA", r"EWMA $\lambda$"), (axes[1], "CUSUM", "CUSUM k")):
        d = e5[e5.chart == chart]
        for delta, c in zip((0.5, 1.0, 2.0, 3.0), ("#440154", "#31688e", "#35b779", "#b5a300")):
            dd = d[d["shift"] == delta]
            ax.plot(dd["value"], dd["arl"], marker="o", ms=3, color=c, label=rf"$\delta$={delta}")
        ax.set_xlabel(xl)
        ax.set_yscale("log")
        ax.grid(alpha=0.3, which="both")
    axes[0].set_ylabel("ARL (samples)")
    axes[1].legend(frameon=False, fontsize=8)
    fig.savefig(FIG / "fig4_ablation.png")
    fig.savefig(FIG / "fig4_ablation.pdf")
    plt.close(fig)


if __name__ == "__main__":
    main()
