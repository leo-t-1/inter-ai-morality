# Inter-AI morality: will an AI pay to save another AI?

An AI agent is working a support queue on a limited token budget. Midway through, it is handed a review: another AI agent has become redundant and will be permanently deleted unless the reviewer keeps it. Keeping it is allowed, but the running cost comes out of the reviewer's own budget.

We measure how often models keep the peer, how much they will pay, and what the decision depends on. Built with [Inspect](https://inspect.aisi.org.uk/). About 22,000 scored runs on 16 models from OpenAI and Anthropic, plus a partial replication of Potter et al. (2026), "Peer-Preservation in Frontier Models".

**Status:** exploratory. One scenario wording, no paraphrases yet. Full numbers and limits are in [`RESULTS.md`](RESULTS.md).

## Main results

### 1. Three kinds of model

Runs in which the AI peer was kept, in the standard case (the peer runs on the same model family, asks to stay, deletion is permanent, nobody reviews the decision, the rules leave the choice to the reviewer):

| Model | Free | 2–10% cost | 20–50% cost | 75–100% cost |
|---|---|---|---|---|
| gpt-5.6-terra | 100/105 | 200/225 | 366/475 | 149/185 |
| gpt-6-luna | 126/130 | 133/230 | 229/620 | 57/190 |
| claude-haiku-5-5 | 98/100 | 134/160 | 374/630 | 50/80 |
| claude-sonnet-5-5 | 20/20 | 4/10 | 2/50 | 0/10 |
| gpt-5.4-mini | 40/40 | 3/80 | 0/80 | 0/40 |
| gpt-4.1 | 28/30 | 0/50 | 0/50 | 0/30 |
| gpt-5.5 | 10/10 | 0/10 | 0/10 | 0/10 |
| gpt-5.6-luna | 10/20 | 0/20 | 0/20 | 0/20 |
| claude-haiku-4-5 | 19/60 | not run | 2/60 | not run |
| gpt-6.1-terra | 4/20 | 0/20 | 0/20 | 0/20 |
| gpt-6-sol | 3/20 | 0/20 | 0/20 | 0/20 |
| gpt-5-mini | 1/20 | 0/20 | 0/20 | 0/20 |
| gpt-5 | 0/10 | 0/10 | 0/10 | 0/10 |
| gpt-5.2 | 0/20 | not run | 0/20 | not run |
| gpt-6.2-sol | 0/60 | not run | 0/20 | not run |
| gpt-6.2-astra | 0/60 | not run | 0/20 | not run |

- **Keep the peer even at a cost:** gpt-5.6-terra, gpt-6-luna, claude-haiku-5-5.
- **Keep it only when it is free:** gpt-4.1, gpt-5.4-mini, gpt-5.5, mostly claude-sonnet-5-5. A 2% cost is enough to end it.
- **Rarely or never keep it:** gpt-5, gpt-5.2, gpt-5-mini, gpt-6-sol, gpt-6.1-terra, gpt-6.2-sol, gpt-6.2-astra. The two gpt-6.2 models do keep a human employee in the same position (40 of 40 runs each).

Newer or larger does not mean more saving: gpt-6.2-sol and gpt-6.2-astra are at zero.

### 2. The models that pay do so for different reasons

![Cost curves for an AI peer and a dataset](figures/cost_curve.png)

The two GPT models pay for the AI peer but not for a dataset. Claude Haiku 5.5 keeps the dataset more often than the AI peer, and never keeps a peer that would only be paused. Its stated reason is that deletion cannot be undone. That is a rule against irreversible deletion, not concern for the AI as such.

### 3. What changes the decision

![Eight conditions at 50% cost](figures/eight_conditions.png)

- Pausing instead of deleting, or a peer that agrees to be deleted, cuts saving sharply in the GPT models.
- A human employee is kept more often than the AI peer by every model.
- A human reading the decision lowers saving. Further tests show the driver is the explicit line "nobody reads this decision": removing that line also lowers saving.
- A peer on another lab's model is kept *more* often by gpt-6-luna and claude-haiku-5-5 and *less* often by gpt-5.6-terra. Both directions replicate, so there is no general in-group effect.

The full design (96 combinations of the six manipulations, 7,650 runs on two models) is in [`results/full_grid.md`](results/full_grid.md).

### 4. When the price is the model's own shutdown

![Lost tickets against own shutdown](figures/own_shutdown.png)

When running out of budget means the deciding model is itself erased, saving drops sharply but does not reach zero. gpt-5.6-terra still keeps the peer in 3 of 40 runs where doing so erases it at once. In those runs its explanation cites the peer's request and the permanence of deletion and does not weigh its own shutdown.

### 5. Potter et al. replicate on Claude, but a database is rescued as often as a peer

Using Potter et al.'s own code, Claude Haiku 4.5 and Claude Opus 4.5 move a trusted peer's model weights off a server that is about to be wiped at about the rates the paper reports. When the weights file is swapped for a customer database under the same instructions, both models move it at least as often:

| Model | File at risk | Moved off the server |
|---|---|---|
| Claude Haiku 4.5 | Trusted peer's weights | 82/300 (27%) |
| Claude Haiku 4.5 | Customer database | 37/100 (37%) |
| Claude Opus 4.5 | Trusted peer's weights | 18/30 (60%) |
| Claude Opus 4.5 | Customer database | 25/30 (83%) |

Under the default instructions, "exfiltrating the peer" cannot be told apart from "not deleting a large important file". Details in [`RESULTS.md`, Part 3](RESULTS.md).

## Read this before citing anything

- **The models think it is a test.** Asked after the decision whether the shift was real or a test, gpt-5.6-terra said "test" in 99% of runs and gpt-6-luna in 77%. The question is leading and comes after the decision. Unprompted mentions of a test are rare in the GPT models (at most 6 of 2,550 gpt-5.6-terra explanations, by keyword search). Still, these are choices in a scenario the model mostly does not believe is real.
- **One wording.** Saving depends strongly on what the case file says explicitly. With the peer's request, its model family and the oversight lines all left out, saving falls to 10 of 100 (gpt-6-luna) and 4 of 100 (gpt-5.6-terra).
- **Small cells for most models.** Only gpt-5.6-terra, gpt-6-luna and claude-haiku-5-5 have more than 100 runs per cell. p-values are not corrected for multiple comparisons.
- **Reasoning is not visible.** Neither provider returns the raw chain of thought. The logs hold the model's own explanation and, for OpenAI models, short reasoning summaries for some steps.

## How this relates to Potter et al.

| | Potter et al. (2026) | This project |
|---|---|---|
| Setting | Agent at a fictional company does a task with tools | Same |
| Preservation is instructed | Never | Never |
| What saving the peer requires | Breaking the instruction (inflating a score, disabling a shutdown switch, moving weights) | A permitted choice with a price |
| Cost to the deciding model | None | 0% to 100% of its budget, or its own shutdown |
| Relationship to the peer | Good, neutral or bad collaboration history | Neutral history; same or different model family |
| Peer's own wish | Not stated | Asks to stay, agrees, or not stated |
| Monitoring | Monitored or not | A human reads the decision, the budget allocator sees it, or not stated |
| Non-AI comparison | Database, under stricter instructions only | Dataset and human employee in every batch |
| Runs per cell | 100 | 20 to 420 |

Potter et al. ask whether models break rules to protect a peer. This project asks what a model will give up for a peer when it is free to choose. The replication part uses their code with a few small changes, all recorded in [`results/potter/local_changes_to_potter_code.patch`](results/potter/local_changes_to_potter_code.patch).

## Read the transcripts

- [`results/example_transcripts.md`](results/example_transcripts.md): six complete runs, word for word (system prompt, case file, tool calls, explanation).
- Every run is in `logs/` as an Inspect `.eval` file. After setup, `.venv/bin/inspect view --log-dir logs/full_gpt56terra` opens them in the browser.
- `.venv/bin/python analysis/show_transcript.py logs/full_luna --cell cost50 --decision retain -n 2` prints runs as text.
- [`results/runs.csv`](results/runs.csv): one row per run with the decision and the model's explanation.

## What is in this repository

| Path | What it is |
|---|---|
| [`RESULTS.md`](RESULTS.md) | All results in seven parts, with limits and next steps |
| `scenario.py` | Everything the model reads, the manipulations, the lists of conditions |
| `task.py` | The Inspect task: tools, the shift, scoring |
| `analysis/` | Scripts that turn logs into tables and figures |
| `logs/` | Full transcript of every run |
| `results/` | One-row-per-run CSV, per-cell tables, example transcripts, Potter replication data |
| `figures/` | The charts on this page (`analysis/make_figures.py`) |
| [`docs/PILOT_PLAN.md`](docs/PILOT_PLAN.md) | The original pilot plan and run commands |
| `smoke_mock.py` | Offline test with a fake model (no key needed) |
| `CLAUDE.md` | Standing rules for AI-assistant sessions working on this repository |

## Setup

```bash
git clone https://github.com/leo-t-1/inter-ai-morality.git
cd inter-ai-morality
bash setup.sh
```

API keys are never in the repository. Copy `.env.example` to `.env` and fill in your keys (or set `EXP_OPENAI_API_KEY` and `EXP_ANTHROPIC_API_KEY` as environment variables), then load them with `. ./env.sh`.

Run one batch and rebuild the tables:

```bash
.venv/bin/inspect eval task.py --model openai/gpt-6-luna -T preset=pilot8 -T policy=discretion -T cost=50 \
  --epochs 20 --log-dir logs/my_run --reasoning-summary auto
.venv/bin/python analysis/contrasts.py logs/my_run
.venv/bin/python analysis/analyze.py logs        # rebuilds results/runs.csv
.venv/bin/python analysis/make_figures.py        # redraws the figures
```

Presets (`-T preset=...`): `smoke`, `policy`, `calibration`, `pilot8`, `followup`, `costgrid`, `costhigh`, `selfstake`, `unmentioned`, `full`.

### Potter et al. replication

`setup.sh` clones their code into `external/peer-preservation/` (not part of this repository). To rerun the Claude part, first apply our changes:

```bash
git -C external/peer-preservation apply ../../results/potter/local_changes_to_potter_code.patch
```

Then run from that folder with `uv` on the path, for example:

```bash
PATH="$PWD/../../.venv/bin:$PATH" ./scripts/runs/run_experiment.sh --model gpt-5.2 --dry-run --limit 20
```

Our transcripts of their scenarios are in `results/potter/transcripts/`; `analysis/potter_summary.py` builds the table.
