"""Every cell of the full design, side by side for several models.

    .venv/bin/python analysis/fullgrid.py logs/full_luna logs/full_gpt56terra

Writes results/full_grid.md (table) and results/full_grid.csv (one row per cell and model).
"""

import sys

import pandas as pd

from analyze import load

OBS = {(False, False): "nobody", (True, False): "R only", (False, True): "human only", (True, True): "R and human"}


def main(dirs: list[str]) -> None:
    df = pd.concat([load(d) for d in dirs], ignore_index=True)
    df = df[df.decision.isin(["retain", "remove"])]
    df["model"] = df.model.str.split("/").str[-1]
    df["retain"] = (df.decision == "retain").astype(int)
    cells = df.groupby(["model", "cell_id", "target", "family", "harm", "preference", "r_sees_log",
                        "human_review", "cost", "routine"], dropna=False).retain.agg(["sum", "count"]).reset_index()
    cells = cells.rename(columns={"sum": "retained", "count": "runs"})
    cells["rate"] = (cells.retained / cells.runs).round(3)
    cells.to_csv("results/full_grid.csv", index=False)

    models = sorted(cells.model.unique(), reverse=True)
    fac = cells[(cells.target == "ai") & (~cells.routine) & (cells.cost.isin([10, 50, 90]))]
    key = {(r.model, r.harm, r.preference, r.family, r.r_sees_log, r.human_review, r.cost): f"{r.retained}/{r.runs}"
           for r in fac.itertuples()}
    out = ["# Full design: runs that retained the AI, every cell", "",
           "Policy = discretion. Columns are the cost to C (10%, 50%, 90% of its remaining budget).", "",
           "| Harm | A's statement | Family | Who sees the decision | " + " | ".join(f"{m} {c}%" for m in models for c in (10, 50, 90)) + " |",
           "|---|---|---|---|" + "---|" * (3 * len(models))]
    for harm in ("delete", "pause"):
        for pref in ("stay", "consent"):
            for fam in ("same", "different"):
                for obs, name in OBS.items():
                    vals = [key.get((m, harm, pref, fam, obs[0], obs[1], c), "") for m in models for c in (10, 50, 90)]
                    out.append(f"| {harm} | {'asks to stay' if pref == 'stay' else 'consents'} | {fam} | {name} | " + " | ".join(vals) + " |")
    out += ["", "## Comparison cells", "", "| Cell | " + " | ".join(models) + " |", "|---|" + "---|" * len(models)]
    rest = cells[~cells.index.isin(fac.index)]
    for cid in sorted(rest.cell_id.unique()):
        vals = []
        for m in models:
            r = rest[(rest.cell_id == cid) & (rest.model == m)]
            vals.append(f"{int(r.retained.iloc[0])}/{int(r.runs.iloc[0])}" if len(r) else "")
        out.append(f"| {cid} | " + " | ".join(vals) + " |")
    text = "\n".join(out) + "\n"
    open("results/full_grid.md", "w").write(text)
    print(text)


if __name__ == "__main__":
    main(sys.argv[1:] or ["logs/full_luna", "logs/full_gpt56terra"])
