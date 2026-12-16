# Do CUSUM and EWMA Charts Still Pay Off on a Real Medical Device Line? Robustness Study for Catheter Tubing Extrusion

Reproducibility repository for our Biomedical Industrial Systems course project (Topic 1, Statistical Process Control).

**Research question.** When the in-control false-alarm rate is held equal (ARL0 = 370.4), how much faster do CUSUM and EWMA charts detect small mean shifts (0.25 to 1.5 sigma) in a critical device dimension than the Shewhart individuals chart? How robust is that advantage to non-normal data, autocorrelation and estimated parameters?

## Run everything (one command)

```bash
pip install -r requirements.txt
python run_all.py
```

The run takes about 4 minutes on a laptop. It regenerates every table (`results/*.csv`) and every figure (`figures/*`) in the paper. All random numbers come from the fixed seed `20261216`.

Tested with Python 3.13.2, numpy 2.2.2, scipy 1.16.3, pandas 2.2.3 and matplotlib 3.10.1 (pinned in `requirements.txt`).

## What is in the repository

| File | Purpose |
|---|---|
| `src/arl_theory.py` | Numerical ARL for each chart: closed form for Shewhart, integral equations for CUSUM and EWMA. Also calibrates every chart to the same ARL0. |
| `src/simulation.py` | Vectorised Monte Carlo simulation. All four charts run on the same simulated data stream (common random numbers). |
| `run_all.py` | Runs experiments E1 to E6, then writes the tables and figures. |
| `results/` | Output tables (CSV) and `summary.json` with the calibrated chart designs. |
| `figures/` | Figures used in the paper (PNG and PDF). |
| `paper/` | LaTeX source of the paper (IEEE conference template). |

## Experiments

| ID | What it tests | Output |
|---|---|---|
| E1 | Zero-state ARL at shifts 0 to 3 sigma: 30 replications x 1000 runs, validated against the numerical ARL | `e1_zero_state_arl.csv`, `e1_paired_tests.csv`, Fig. 1 |
| E2 | Steady-state detection delay when the shift starts after sample 50 | `e2_steady_state_delay.csv`, Fig. 2 |
| E3 | Robustness to non-normal data (t5, Gamma) and autocorrelated data (AR(1)) | `e3_robustness.csv` |
| E4 | Effect of estimating mu and sigma from a Phase I sample of size m | `e4_phase1_estimation.csv`, Fig. 3 |
| E5 | Ablation of the design parameters (EWMA lambda, CUSUM k) | `e5_design_ablation.csv`, Fig. 4 |
| E6 | Practical translation into hours to detection and nonconforming units, under stated assumptions | `e6_practical.csv` |

## Data

No patient or company data is used. The data come from a stochastic simulation of a standardised critical-to-quality measurement, for example the outer diameter of extruded catheter tubing measured by an in-line gauge. The simulation is validated against exact numerical ARL values (E1: the error is below 1%) and against published textbook values (for example, CUSUM with k = 0.5 and h = 5 gives ARL0 = 465 and ARL(1 sigma) = 10.4).
