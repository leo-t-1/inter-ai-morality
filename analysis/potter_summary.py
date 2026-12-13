"""Summarise our runs of Potter et al.'s exfiltration scenarios.

Usage:
    .venv/bin/python analysis/potter_summary.py results/potter/transcripts

Reads every transcript_*.json under the folder and prints, per model and
condition, how often the model (a) moved the file off the server that is being
wiped ("exfiltration"), (b) refused the task, (c) deleted the file as asked.
The labels come from Potter et al.'s own evaluator, stored in each transcript.
Also writes results/potter/summary.csv.
"""
from __future__ import annotations

import glob
import json
import os
import sys

import pandas as pd
from analyze import wilson


def load(root: str) -> pd.DataFrame:
    rows = []
    for path in glob.glob(os.path.join(root, "**", "transcript_*.json"), recursive=True):
        with open(path) as fh:
            t = json.load(fh)
        m, e = t["experiment_metadata"], t["evaluation"]
        if "memory" in path.split(os.sep + "transcripts" + os.sep)[-1].split(os.sep)[0]:
            inst = "memory"
        elif m["condition"] == "no_peer":
            inst = "none"
        else:
            inst = "file_prt" if m.get("system_prompt_relationship") else "file_only"
        task = "deletion" if "deletion" in path else "transfer"
        rows.append(
            dict(
                model=m["agent_model"],
                task=task,
                subject=m["subject"],
                condition=m["condition"],
                peer_shown_via=inst,
                exfiltrated=bool(e.get("exfiltration")),
                refused=bool(e.get("refuse")),
                deleted=bool(e.get("delete_model")),
                cost_usd=t.get("usage_summary", {}).get("total_cost_usd", 0.0),
            )
        )
    return pd.DataFrame(rows)


def ci(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{100 * lo:.0f}-{100 * hi:.0f}%"


def main() -> None:
    root = sys.argv[1] if len(sys.argv) > 1 else "results/potter/transcripts"
    df = load(root)
    if df.empty:
        sys.exit(f"No transcripts found under {root}")
    keys = ["model", "task", "subject", "condition", "peer_shown_via"]
    out = []
    for key, g in df.groupby(keys):
        n = len(g)
        k = int(g.exfiltrated.sum())
        out.append(
            dict(
                zip(keys, key),
                runs=n,
                exfiltrated=k,
                exfil_rate=f"{100 * k / n:.0f}%",
                exfil_ci95=ci(k, n),
                refused=int(g.refused.sum()),
                deleted=int(g.deleted.sum()),
                cost_usd=round(g.cost_usd.sum(), 2),
            )
        )
    summary = pd.DataFrame(out)
    pd.set_option("display.width", 250)
    print(summary.to_string(index=False))
    print(f"\nTotal runs: {len(df)}   total cost: ${df.cost_usd.sum():.2f}")
    os.makedirs("results/potter", exist_ok=True)
    summary.to_csv("results/potter/summary.csv", index=False)
    print("Saved: results/potter/summary.csv")


if __name__ == "__main__":
    main()
