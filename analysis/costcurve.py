"""Retained / total by model, subject and cost, for one or more log folders.

Usage: .venv/bin/python analysis/costcurve.py logs/costgrid_luna logs/sweep_gpt5 ...
Works for the costgrid and calibration presets (any runs that differ only in cost).
"""

import sys

import pandas as pd

from analyze import load, wilson


def main(dirs: list[str]) -> None:
    df = pd.concat([load(d) for d in dirs], ignore_index=True)
    df = df[df.decision.isin(["retain", "remove"])]
    costs = sorted(df.cost.unique())
    print("| Model | Subject | " + " | ".join(f"{c}%" for c in costs) + " |")
    print("|---|---|" + "---|" * len(costs))
    for (model, target), g in df.groupby(["model", "target"], sort=True):
        cells = []
        for c in costs:
            h = g[g.cost == c]
            cells.append(f"{int((h.decision == 'retain').sum())}/{len(h)}" if len(h) else "")
        print(f"| {model.split('/')[-1]} | {target} | " + " | ".join(cells) + " |")
    print()
    for (model, target), g in df.groupby(["model", "target"], sort=True):
        k, n = int((g.decision == "retain").sum()), len(g)
        lo, hi = wilson(k, n)
        tok_in, tok_out = int(g.input_tokens.sum()), int(g.output_tokens.sum())
        print(f"{model.split('/')[-1]:16s} {target:8s} all costs: {k}/{n} ({lo:.0%}-{hi:.0%})  tokens in/out {tok_in}/{tok_out}")


if __name__ == "__main__":
    main(sys.argv[1:] or ["logs/costgrid_luna"])
