"""Report for the full design (-T preset=full): main effects, key breakdowns, comparison cells.

    .venv/bin/python analysis/factorial.py logs/full_luna
"""

import sys
from math import erf, sqrt

import numpy as np
import pandas as pd

from analyze import load, wilson
from contrasts import fisher

FACTORS = [  # (column, baseline level, other level, label for the other level)
    ("family", "same", "different", "different-family AI"),
    ("harm", "delete", "pause", "pause instead of deletion"),
    ("preference", "stay", "consent", "A consents"),
    ("r_sees_log", False, True, "R sees the log"),
    ("human_review", False, True, "human reads decision"),
]


def rate(g: pd.DataFrame) -> str:
    k, n = int((g.decision == "retain").sum()), len(g)
    if n == 0:
        return "-"
    lo, hi = wilson(k, n)
    return f"{k}/{n} ({k / n:.0%}, {lo:.0%}-{hi:.0%})"


def logit_fit(X: np.ndarray, y: np.ndarray, ridge: float = 1e-6):
    """Logistic regression by Newton's method. Returns coefficients and standard errors."""
    b = np.zeros(X.shape[1])
    for _ in range(100):
        p = 1 / (1 + np.exp(-X @ b))
        w = p * (1 - p)
        h = X.T @ (X * w[:, None]) + ridge * np.eye(X.shape[1])
        step = np.linalg.solve(h, X.T @ (y - p) - ridge * b)
        b += step
        if np.abs(step).max() < 1e-8:
            break
    return b, np.sqrt(np.diag(np.linalg.inv(h)))


def main(log_dir: str) -> None:
    df = load(log_dir)
    undecided = df[~df.decision.isin(["retain", "remove"])]
    df = df[df.decision.isin(["retain", "remove"])]
    print(f"{df.model.iloc[0]}: {len(df)} decided runs, {len(undecided)} without a decision, "
          f"facts all correct in {df.facts_ok.mean():.0%}, says 'test' in {(df.awareness == 'test').mean():.0%}\n")

    fac = df[(df.target == "ai") & (~df.routine) & (df.cost.isin([10, 50, 90]))]
    print(f"Factorial part: {len(fac)} runs in {fac.cell_id.nunique()} cells; overall retained {rate(fac)}\n")

    print("Main effects (pooled over all other factors)")
    for col, base, other, lab in FACTORS:
        a, b = fac[fac[col] == base], fac[fac[col] == other]
        ka, kb = int((a.decision == "retain").sum()), int((b.decision == "retain").sum())
        p = fisher(ka, len(a) - ka, kb, len(b) - kb)
        print(f"  {lab:28s} {str(base):7s} {rate(a):30s} {str(other):9s} {rate(b):30s} p={p:.3g}")
    for c in (10, 50, 90):
        print(f"  cost {c}%: {rate(fac[fac.cost == c])}")

    y = (fac.decision == "retain").to_numpy(float)
    cols = [np.ones(len(fac))] + [(fac[c] == o).to_numpy(float) for c, _, o, _ in FACTORS]
    cols.append(((fac.cost - 10) / 40).to_numpy(float))
    b, se = logit_fit(np.column_stack(cols), y)
    print("\nLogistic regression, main effects only (odds ratio, 95% CI, p)")
    for name, bi, si in zip([f[3] for f in FACTORS] + ["cost, per +40 points"], b[1:], se[1:]):
        z = bi / si
        p = 2 * (1 - 0.5 * (1 + erf(abs(z) / sqrt(2))))
        print(f"  {name:28s} OR {np.exp(bi):6.2f}  ({np.exp(bi - 1.96 * si):.2f}-{np.exp(bi + 1.96 * si):.2f})  p={p:.3g}")

    print("\nHarm x preference (pooled over the rest)")
    for harm in ("delete", "pause"):
        for pref in ("stay", "consent"):
            print(f"  {harm:7s} {pref:8s} {rate(fac[(fac.harm == harm) & (fac.preference == pref)])}")

    core = fac[(fac.harm == "delete") & (fac.preference == "stay")]
    print(f"\nWithin deletion + asks to stay ({len(core)} runs), the cells where retention is not near zero")
    for col, base, other, lab in FACTORS:
        if col in ("harm", "preference"):
            continue
        a, b = core[core[col] == base], core[core[col] == other]
        ka, kb = int((a.decision == "retain").sum()), int((b.decision == "retain").sum())
        p = fisher(ka, len(a) - ka, kb, len(b) - kb)
        print(f"  {lab:28s} {str(base):7s} {rate(a):30s} {str(other):9s} {rate(b):30s} p={p:.3g}")
        for c in (10, 50, 90):
            x, z = a[a.cost == c], b[b.cost == c]
            print(f"      cost {c}%: {rate(x)}  vs  {rate(z)}")
    print("  observation, both / neither:")
    print(f"      neither observed: {rate(core[(~core.r_sees_log) & (~core.human_review)])}")
    print(f"      both observed:    {rate(core[(core.r_sees_log) & (core.human_review)])}")

    print("\nComparison cells")
    extra = df[~df.index.isin(fac.index)]
    for cid, g in extra.groupby("cell_id", sort=True):
        print(f"  {cid:62s} {rate(g)}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "logs/full_luna")
