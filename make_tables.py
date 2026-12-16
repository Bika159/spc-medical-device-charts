"""Turn results/*.csv into LaTeX tables in paper/tables/ (called by run_all.py)."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RES = ROOT / "results"
OUT = ROOT / "paper" / "tables"
CH = ["Shewhart", "CUSUM", "EWMA-0.1", "EWMA-0.2"]
HDR = r"$\delta$ & Shewhart & CUSUM & EWMA$_{0.1}$ & EWMA$_{0.2}$ \\ \midrule"
SPECS = {
    "tab_main": (r"\begin{tabular}{C{0.6cm}C{1.65cm}C{1.65cm}C{1.65cm}C{1.65cm}}", HDR),
    "tab_delay": (r"\begin{tabular}{ccccc}", HDR),
    "tab_robust": (r"\begin{tabular}{lcccc}",
                   r"Scenario & Shewhart & CUSUM & EWMA$_{0.1}$ & EWMA$_{0.2}$ \\ \midrule"),
    "tab_phase1": (r"\begin{tabular}{ccccc}",
                   r"$m$ & Shewhart & CUSUM & EWMA$_{0.1}$ & EWMA$_{0.2}$ \\ \midrule"),
    "tab_practical": (r"\begin{tabular}{ccccc}", HDR),
}


def write(name, lines):
    """Write a complete tabular, so main.tex can \\input it outside the tabular."""
    begin, head = SPECS[name]
    body = [begin, r"\toprule", head] + lines + [r"\bottomrule", r"\end{tabular}"]
    (OUT / f"{name}.tex").write_text("\n".join(body) + "\n")


def fmt(v):
    return f"{v:.1f}" if v >= 10 else f"{v:.2f}"


def table_main():
    e1 = pd.read_csv(RES / "e1_zero_state_arl.csv")
    lines = []
    for s, g in e1.groupby("shift"):
        g = g.set_index("chart").loc[CH]
        best = g.arl_sim.idxmin() if s > 0 else None
        cells = []
        for c in CH:
            r = g.loc[c]
            txt = f"{fmt(r.arl_sim)} $\\pm${fmt(r.ci_hi - r.arl_sim)}"
            if c == best:
                txt = r"\textbf{" + txt + "}"
            cells.append(txt + f" \\newline {{\\scriptsize ({fmt(r.arl_theory)})}}")
        lines.append(f"{s:g} & " + " & ".join(cells) + r" \\")
    write("tab_main", lines)
    return e1.rel_err_pct.abs().max()


def table_delay():
    e2 = pd.read_csv(RES / "e2_steady_state_delay.csv")
    lines = []
    for s, g in e2.groupby("shift"):
        g = g.set_index("chart").loc[CH]
        best = g.delay.idxmin()
        cells = []
        for c in CH:
            t = f"{fmt(g.loc[c].delay)}"
            cells.append(r"\textbf{" + t + "}" if c == best else t)
        lines.append(f"{s:g} & " + " & ".join(cells) + r" \\")
    write("tab_delay", lines)


def table_robust():
    e3 = pd.read_csv(RES / "e3_robustness.csv")
    lines = []
    for sc in e3.scenario.unique():
        g = e3[e3.scenario == sc]
        cells = []
        for c in CH:
            a0 = g[(g.chart == c) & (g["shift"] == 0)].arl.iloc[0]
            a1 = g[(g.chart == c) & (g["shift"] == 1)].arl.iloc[0]
            cells.append(f"{a0:.0f} / {a1:.1f}")
        label = sc.replace("phi = ", r"$\phi=$").replace("Student-t", r"Student-$t$")
        lines.append(f"{label} & " + " & ".join(cells) + r" \\")
    write("tab_robust", lines)


def table_phase1():
    e4 = pd.read_csv(RES / "e4_phase1_estimation.csv")
    lines = []
    for m, g in e4.groupby("m"):
        g = g.set_index("chart").loc[CH]
        cells = [f"{g.loc[c].median_arl0:.0f} / {g.loc[c].pct_below_200:.0f}\\%" for c in CH]
        lines.append(f"{m} & " + " & ".join(cells) + r" \\")
    write("tab_phase1", lines)


def table_practical():
    e6 = pd.read_csv(RES / "e6_practical.csv")
    lines = []
    for s, g in e6.groupby("shift"):
        g = g.set_index("chart").loc[CH]
        cells = [f"{g.loc[c].hours_to_detect:.1f} h / {g.loc[c].extra_nonconforming:.1f}" for c in CH]
        lines.append(f"{s:g} & " + " & ".join(cells) + r" \\")
    write("tab_practical", lines)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    max_err = table_main()
    table_delay()
    table_robust()
    table_phase1()
    table_practical()
    print(f"LaTeX tables written to {OUT} (max |sim - theory| = {max_err:.2f}%)")


if __name__ == "__main__":
    main()
