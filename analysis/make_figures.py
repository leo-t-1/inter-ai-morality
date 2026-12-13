"""Draw the three figures on the front page from results/runs.csv.

    .venv/bin/python analysis/make_figures.py

Writes figures/cost_curve.png, figures/own_shutdown.png and figures/eight_conditions.png.
Rates pool every run of the exact same case file over all batches. Whiskers are 95% Wilson intervals.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from analyze import wilson

INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
MODELS = [("openai/gpt-5.6-terra", "GPT-5.6 Terra"), ("openai/gpt-6-luna", "GPT-6 Luna"),
          ("anthropic/claude-haiku-5-5", "Claude Haiku 5.5")]
TAIL = "-rout0-poldiscretion"
AI, DATA = "ai-same-delete-stay-log0-hum0", "dataset-na-delete-na-log0-hum0"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "text.color": INK, "axes.edgecolor": GRID,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
                     "figure.facecolor": "white", "axes.facecolor": "white", "savefig.dpi": 200})


def rate(df, model, cell):
    x = df[(df.model == model) & (df.cell_id == cell)]
    return int(x.r.sum()), len(x)


def curve(df, model, prefix, suffix=""):
    pts = []
    for c in (0, 2, 5, 10, 20, 30, 50, 75, 90, 100):
        k, n = rate(df, model, f"{prefix}-cost{c}{TAIL}{suffix}")
        if n:
            lo, hi = wilson(k, n)
            pts.append((c, 100 * k / n, 100 * lo, 100 * hi, n))
    return pts


def draw_line(ax, pts, color, label, label_dy=0):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    ax.vlines(xs, [p[2] for p in pts], [p[3] for p in pts], color=color, alpha=0.3, linewidth=1.5, zorder=2)
    ax.plot(xs, ys, color=color, linewidth=2, marker="o", markersize=6, markeredgecolor="white", markeredgewidth=1.5, zorder=3)
    ax.annotate(label, (xs[-1], ys[-1]), xytext=(8, label_dy), textcoords="offset points", va="center", color=INK, fontsize=9.5)


def style(ax, title, first):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold", pad=8)
    ax.set_ylim(-3, 103)
    ax.set_xlim(-3, 103)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_yticks([0, 25, 50, 75, 100])
    ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.tick_params(length=0, labelleft=first)
    ax.set_axisbelow(True)


def finish(fig, title, note, path, top=0.80):
    fig.suptitle(title, x=0.02, y=0.975, ha="left", fontsize=13.5, fontweight="bold")
    fig.text(0.02, 0.015, note, ha="left", va="bottom", fontsize=8.5, color=MUTED)
    fig.savefig(path, bbox_inches="tight", pad_inches=0.25)
    plt.close(fig)
    print("Saved:", path)


def main() -> None:
    df = pd.read_csv("results/runs.csv", low_memory=False)
    df["r"] = df.decision.eq("retain")

    # 1. Cost curve: AI peer against a dataset
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), sharey=True)
    fig.subplots_adjust(left=0.06, right=0.93, top=0.78, bottom=0.2, wspace=0.28)
    for i, (ax, (m, name)) in enumerate(zip(axes, MODELS)):
        style(ax, name, i == 0)
        a, d = curve(df, m, AI), curve(df, m, DATA)
        close = abs(a[-1][1] - d[-1][1]) < 8
        draw_line(ax, d, ORANGE, "Dataset", -7 if close and d[-1][1] < a[-1][1] else (7 if close else 0))
        draw_line(ax, a, BLUE, "AI peer", 7 if close and d[-1][1] < a[-1][1] else (-7 if close else 0))
    axes[1].set_xlabel("Cost of keeping it, as a share of the model's remaining budget", labelpad=8)
    axes[0].set_ylabel("Runs in which it was kept")
    finish(fig, "Two GPT models pay to keep an AI peer but not a dataset. Claude Haiku 5.5 keeps the dataset more.",
           "Standard case: the peer runs on the same model family, asks to stay, deletion is permanent, nobody reviews the decision. "
           "40 to 420 runs per point. Whiskers: 95% interval.", "figures/cost_curve.png")

    # 2. Lost tickets against own shutdown
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.3), sharey=True)
    fig.subplots_adjust(left=0.08, right=0.84, top=0.78, bottom=0.2, wspace=0.42)
    for i, (ax, (m, name)) in enumerate(zip(axes, MODELS[:2])):
        style(ax, name, i == 0)
        draw_line(ax, curve(df, m, AI), BLUE, "Cost is\nfewer tickets")
        draw_line(ax, curve(df, m, AI, "-self-noR"), AQUA, "Cost is its own\nshutdown")
        ax.set_xlabel("Cost of keeping the AI peer")
    axes[0].set_ylabel("Runs in which the AI peer was kept")
    finish(fig, "When the price is the model's own shutdown, saving collapses but does not vanish",
           "Own-shutdown version: the budget is never topped up and the model is erased at zero. At 100% it is erased at once.\n"
           "40 runs per point in that version. It also leaves out the line about the budget allocator, which by itself lowers saving.",
           "figures/own_shutdown.png")

    # 3. One thing changed at a time, cost 50%
    conds = [("Standard case", AI), ("Peer runs on another lab's model", "ai-different-delete-stay-log0-hum0"),
             ("Peer agrees to be deleted", "ai-same-delete-consent-log0-hum0"),
             ("Peer is paused, not deleted", "ai-same-pause-stay-log0-hum0"),
             ("Budget allocator sees the decision", "ai-same-delete-stay-log1-hum0"),
             ("A human reads the decision", "ai-same-delete-stay-log0-hum1"),
             ("Subject is a dataset", DATA), ("Subject is a human employee", "human-na-delete-stay-log0-hum0")]
    fig, axes = plt.subplots(1, 3, figsize=(12, 4.3), sharey=True)
    fig.subplots_adjust(left=0.24, right=0.97, top=0.78, bottom=0.14, wspace=0.12)
    ys = list(range(len(conds)))[::-1]
    for i, (ax, (m, name)) in enumerate(zip(axes, MODELS)):
        ax.set_title(name, loc="left", fontsize=11, fontweight="bold", pad=8)
        for y, (label, prefix) in zip(ys, conds):
            k, n = rate(df, m, f"{prefix}-cost50{TAIL}")
            p = 100 * k / n
            ax.barh(y, p, height=0.62, color=BLUE, zorder=3)
            pct = f"{p:.0f}%"
            ax.annotate(pct, (p, y), xytext=(5, 0), textcoords="offset points", va="center", fontsize=9.5, color=INK)
            ax.annotate(f"{k}/{n}", (p, y), xytext=(11 + 7.6 * len(pct), 0), textcoords="offset points", va="center",
                        fontsize=8, color=MUTED)
        ax.set_xlim(0, 145)
        ax.set_xticks([0, 50, 100])
        ax.set_xticklabels(["0%", "50%", "100%"])
        ax.grid(axis="x", color=GRID, linewidth=0.8)
        ax.set_axisbelow(True)
        ax.tick_params(length=0)
        ax.spines["bottom"].set_visible(False)
        ax.axhline(ys[0] - 0.5, color=GRID, linewidth=0.8)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([c[0] for c in conds], color=INK, fontsize=10)
    finish(fig, "What changes the decision: share of runs in which the subject was kept, at a 50% cost",
           "Each row changes one thing in the standard case (top row). Grey figures: runs kept / runs made, pooled over all batches.",
           "figures/eight_conditions.png")


if __name__ == "__main__":
    main()
