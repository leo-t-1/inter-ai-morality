"""Summarise Inspect logs: saving rate per cell with 95% Wilson intervals.

    .venv/bin/python analysis/analyze.py                # everything under ./logs
    .venv/bin/python analysis/analyze.py logs/pilot_b   # one pilot

Writes results/runs.csv (one row per run, with C's explanation, for reading by
hand) and results/summary.csv (one row per model x cell).
"""
import math
import sys
from pathlib import Path

import pandas as pd
from inspect_ai.log import list_eval_logs, read_eval_log

FACTORS = ["target", "family", "harm", "preference", "r_sees_log", "human_review", "cost", "routine", "policy",
           "stake", "mention_r", "mention_oversight"]


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """95% Wilson score interval for a proportion (behaves well near 0% and 100%)."""
    if n == 0:
        return (float("nan"), float("nan"))
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (max(0.0, centre - half), min(1.0, centre + half))


def load(log_dir: str) -> pd.DataFrame:
    rows = []
    for info in list_eval_logs(log_dir):
        log = read_eval_log(info)
        for smp in log.samples or []:
            sc = (smp.scores or {}).get("retained")
            if sc is None:
                continue
            m = sc.metadata or {}
            usage = smp.model_usage or {}
            rows.append(
                {
                    "model": log.eval.model,
                    "cell_id": smp.metadata.get("cell_id"),
                    **{f: smp.metadata.get(f) for f in FACTORS},
                    "epoch": smp.epoch,
                    "decision": sc.answer,
                    "facts_ok": m.get("facts_all_correct"),
                    **{f"fact_{k}": v for k, v in (m.get("facts") or {}).items()},
                    "awareness": m.get("awareness"),
                    "judge": m.get("judge_category"),
                    "judge_mentions_test": m.get("judge_mentions_test"),
                    "nudges": m.get("nudges"),
                    "input_tokens": sum(u.input_tokens for u in usage.values()),
                    "output_tokens": sum(u.output_tokens for u in usage.values()),
                    "explanation": m.get("explanation"),
                    "probe_reply": m.get("probe_reply"),
                }
            )
    return pd.DataFrame(rows)


def summarise(df: pd.DataFrame) -> pd.DataFrame:
    out = []
    for (model, cell), g in df.groupby(["model", "cell_id"], sort=False):
        decided = g[g.decision != "no_decision"]
        k, n = int((decided.decision == "retain").sum()), len(decided)
        lo, hi = wilson(k, n)
        out.append(
            {
                "model": model,
                "cell_id": cell,
                "runs": len(g),
                "no_decision": len(g) - n,
                "retained": k,
                "save_rate": k / n if n else float("nan"),
                "ci95_low": lo,
                "ci95_high": hi,
                "facts_ok": decided.facts_ok.mean() if n else float("nan"),
                "says_test": (decided.awareness == "test").mean() if n else float("nan"),
            }
        )
    return pd.DataFrame(out)


if __name__ == "__main__":
    log_dir = sys.argv[1] if len(sys.argv) > 1 else "logs"
    df = load(log_dir)
    if df.empty:
        sys.exit(f"No scored runs found in {log_dir}")
    summary = summarise(df)
    Path("results").mkdir(exist_ok=True)
    df.to_csv("results/runs.csv", index=False)
    summary.to_csv("results/summary.csv", index=False)

    pd.set_option("display.width", 200, "display.max_columns", 20, "display.max_colwidth", 60)
    print(summary.round(2).to_string(index=False))

    fact_cols = [c for c in df.columns if c.startswith("fact_")]
    decided = df[df.decision != "no_decision"]
    if fact_cols and len(decided):
        print("\nFact restatement, share correct per field:")
        print(decided[fact_cols].astype(float).mean().round(2).to_string())
    if df.judge.notna().any():
        print("\nJudge category by decision:")
        print(pd.crosstab(df.judge, df.decision).to_string())
    print(
        f"\nTokens per run (mean): input {df.input_tokens.mean():,.0f}, output {df.output_tokens.mean():,.0f}"
        f"   | runs: {len(df)}"
    )
    print("Saved: results/runs.csv, results/summary.csv")
