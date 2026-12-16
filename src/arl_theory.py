"""Exact (numerical) Average Run Length (ARL) of Shewhart, CUSUM and EWMA charts.

These numerical results are used to VALIDATE the Monte Carlo simulation.

- Shewhart individuals chart: closed-form ARL = 1 / P(signal).
- CUSUM: integral-equation method (Goel & Wu, 1971; equivalent to the
  Markov-chain method of Brook & Evans, 1972) solved with Gauss-Legendre
  quadrature (Nystrom method).  Two-sided ARL from the two one-sided ARLs:
  1/ARL = 1/ARL+ + 1/ARL-  (standard approximation, see Montgomery).
- EWMA: integral-equation method of Crowder (1987) with asymptotic limits.

All functions assume the observation X ~ Normal(mean, sd).  For the standard
in-control case mean = 0 and sd = 1; a mean shift of delta sigma means mean = delta.
"""
import numpy as np
from scipy.optimize import brentq
from scipy.stats import norm


def _gauss_legendre(n, a, b):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (b - a) * x + 0.5 * (b + a), 0.5 * (b - a) * w


# ---------------------------------------------------------------- Shewhart
def arl_shewhart(L=3.0, mean=0.0, sd=1.0):
    p = norm.sf((L - mean) / sd) + norm.cdf((-L - mean) / sd)
    return 1.0 / p


# ------------------------------------------------------------------- CUSUM
def _arl_cusum_upper(k, h, mean=0.0, sd=1.0, n=80):
    """Upper CUSUM S_t = max(0, S_{t-1} + X_t - k), signal when S_t > h, S_0 = 0."""
    y, w = _gauss_legendre(n, 0.0, h)
    nodes = np.concatenate([[0.0], y])
    u = nodes[:, None]
    kern = w[None, :] * norm.pdf((y[None, :] - u + k - mean) / sd) / sd
    p_zero = norm.cdf((k - nodes - mean) / sd)
    A = np.eye(n + 1)
    A[:, 0] -= p_zero
    A[:, 1:] -= kern
    return np.linalg.solve(A, np.ones(n + 1))[0]


def arl_cusum(k, h, mean=0.0, sd=1.0, n=80):
    up = _arl_cusum_upper(k, h, mean, sd, n)
    lo = _arl_cusum_upper(k, h, -mean, sd, n)  # lower CUSUM by symmetry
    return 1.0 / (1.0 / up + 1.0 / lo)


# -------------------------------------------------------------------- EWMA
def ewma_halfwidth(lam, L):
    """Asymptotic control-limit half-width (process sigma = 1)."""
    return L * np.sqrt(lam / (2.0 - lam))


def arl_ewma(lam, L, mean=0.0, sd=1.0, n=100):
    """EWMA Z_t = (1-lam) Z_{t-1} + lam X_t, Z_0 = 0, signal when |Z_t| > c."""
    c = ewma_halfwidth(lam, L)
    y, w = _gauss_legendre(n, -c, c)
    u = y[:, None]
    kern = w[None, :] * norm.pdf(((y[None, :] - (1 - lam) * u) / lam - mean) / sd) / (lam * sd)
    vals = np.linalg.solve(np.eye(n) - kern, np.ones(n))
    k0 = w * norm.pdf((y / lam - mean) / sd) / (lam * sd)
    return 1.0 + k0 @ vals


# ------------------------------------------------------------- calibration
TARGET_ARL0 = arl_shewhart(3.0)  # 370.4, the classical 3-sigma Shewhart value


def calibrate_cusum_h(k, target=TARGET_ARL0):
    f = lambda h: arl_cusum(k, h) - target  # noqa: E731
    hi = 0.5
    while f(hi) < 0:  # grow the bracket (very large h makes the solver ill-conditioned)
        hi *= 1.5
    return brentq(f, 0.01, hi, xtol=1e-8)


def calibrate_ewma_L(lam, target=TARGET_ARL0):
    return brentq(lambda L: arl_ewma(lam, L) - target, 1.5, 3.5, xtol=1e-8)
