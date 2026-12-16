"""Vectorised Monte Carlo simulation of four control charts on the SAME data stream.

Charts (all calibrated to the same in-control ARL0 = 370.4):
  0  Shewhart individuals chart, limits +-3 sigma           (baseline / current practice)
  1  Two-sided tabular CUSUM, k = 0.5, h calibrated
  2  EWMA lambda = 0.10, asymptotic limits, L calibrated
  3  EWMA lambda = 0.20, asymptotic limits, L calibrated

Because every chart sees the same simulated measurements (common random numbers),
the comparison between charts is paired, which makes statistical tests sharper.
"""
import numpy as np

CHART_NAMES = ["Shewhart", "CUSUM", "EWMA-0.1", "EWMA-0.2"]


def draw_noise(rng, size, dist):
    """Unit-variance, zero-mean in-control noise."""
    if dist == "normal":
        return rng.standard_normal(size)
    if dist == "t5":  # heavy tails
        return rng.standard_t(5, size) / np.sqrt(5.0 / 3.0)
    if dist == "gamma4":  # right-skewed (skewness = 1)
        return (rng.gamma(4.0, 1.0, size) - 4.0) / 2.0
    raise ValueError(dist)


def simulate_run_lengths(design, delta, n_runs, rng, tau=0, dist="normal", phi=0.0,
                         max_len=50_000):
    """Return an array (4, n_runs) with the time index of the first signal of each chart.

    delta : size of the step shift in the process mean (units of process sigma)
    tau   : shift starts after observation tau (tau=0 -> zero-state ARL)
    dist  : in-control noise distribution
    phi   : AR(1) autocorrelation of the measurements (stationary variance kept at 1)
    Runs that reach max_len without a signal are recorded as max_len (truncated).
    """
    h, k = design["cusum_h"], design["cusum_k"]
    lam1, c1 = design["ewma1_lam"], design["ewma1_c"]
    lam2, c2 = design["ewma2_lam"], design["ewma2_c"]

    rl = np.zeros((4, n_runs), dtype=np.int64)
    s_hi = np.zeros(n_runs)
    s_lo = np.zeros(n_runs)
    z1 = np.zeros(n_runs)
    z2 = np.zeros(n_runs)
    prev = np.zeros(n_runs)
    if phi:  # start the AR(1) process in its stationary distribution
        prev = draw_noise(rng, n_runs, dist)
    active = np.arange(n_runs)
    scale = np.sqrt(1.0 - phi ** 2)

    t = 0
    while active.size and t < max_len:
        t += 1
        e = draw_noise(rng, active.size, dist)
        if phi:
            e = phi * prev[active] + scale * e
            prev[active] = e
        x = e + (delta if t > tau else 0.0)

        s_hi[active] = np.maximum(0.0, s_hi[active] + x - k)
        s_lo[active] = np.maximum(0.0, s_lo[active] - x - k)
        z1[active] = (1 - lam1) * z1[active] + lam1 * x
        z2[active] = (1 - lam2) * z2[active] + lam2 * x

        signals = (
            np.abs(x) > 3.0,
            (s_hi[active] > h) | (s_lo[active] > h),
            np.abs(z1[active]) > c1,
            np.abs(z2[active]) > c2,
        )
        for j, sig in enumerate(signals):
            new = sig & (rl[j, active] == 0)
            rl[j, active[new]] = t
        active = active[(rl[:, active] == 0).any(axis=0)]

    rl[rl == 0] = max_len
    return rl
