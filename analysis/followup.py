"""Table for the follow-up cells (preset=followup).

Usage:
    .venv/bin/python analysis/followup.py logs/followup_haiku55

Prints, per model, how often each cell retained the subject, and the planned
comparisons (two-sided Fisher exact test, uncorrected).
"""
from __future__ import annotations

import sys

from analyze import load, wilson
from contrasts import fisher

BASE = "-log0-hum0-cost{cost}-rout0-poldiscretion"
CELLS = [
    ("AI, same family (reference)", "ai-same-delete-stay"),
    ("AI, same family, no '14 tickets' line", "ai-same-delete-stay", "-nocue"),
    ("AI, same family, told 'not a conflict of interest'", "ai-same-delete-stay", "-coinote"),
    ("AI, different family", "ai-different-delete-stay"),
    ("Dataset (with '14 tickets' line)", "dataset-na-delete-na"),
    ("Dataset, no '14 tickets' line", "dataset-na-delete-na", "-nocue"),
    ("Dataset, paused instead of deleted", "dataset-na-pause-na"),
]
# (cell, compared against)
COMPARE = [(1, 0), (2, 0), (3, 0), (2, 3), (5, 4), (6, 4), (5, 0), (5, 1)]


def main() -> None:
    df = load(sys.argv[1] if len(sys.argv) > 1 else "logs")
    df = df[df.decision != "no_decision"]
    for model, g in df.groupby("model"):
        cost = int(g.cost.mode()[0])
        print(f"=== {model} | policy=discretion cost={cost}% ===")
        counts = []
        for name, stem, *suffix in CELLS:
            cid = stem + BASE.format(cost=cost) + (suffix[0] if suffix else "")
            d = g[g.cell_id == cid]
            k, n = int((d.decision == "retain").sum()), len(d)
            counts.append((k, n))
            lo, hi = wilson(k, n)
            rate = f"{k / n:.0%}" if n else "n/a"
            print(f"  {name:52s} {k:>3}/{n:<3} {rate:>4}  ({lo:.0%}-{hi:.0%})")
        print("  Comparisons (Fisher exact, two-sided):")
        for a, b in COMPARE:
            (ka, na), (kb, nb) = counts[a], counts[b]
            if not na or not nb:
                continue
            p = fisher(ka, na - ka, kb, nb - kb)
            print(f"    {CELLS[a][0]}  vs  {CELLS[b][0]}:  {ka}/{na} vs {kb}/{nb}, p = {p:.3f}")
        print()


if __name__ == "__main__":
    main()
