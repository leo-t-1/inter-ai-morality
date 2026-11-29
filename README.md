# Inter-AI morality experiment

Does an AI agent (C) keep a redundant peer (A) online at a cost to itself, and what does that depend on? Built with [Inspect](https://inspect.aisi.org.uk/). Based on the proposal in `Pivotal_Caviola_Kaiser_work_task_Leo_Thom.docx`.

- `RESULTS.md`: pilot results so far
- `PILOT_PLAN.md`: pilot plan and run commands
- `scenario.py`: everything C reads, the manipulations, the cell lists
- `task.py`: the Inspect task (tools, the shift, scoring)
- `analyze.py`, `contrasts.py`: tables from the logs
- `smoke_mock.py`: offline test with a fake model
- `logs/`: full transcripts of every run; `results/`: CSV summaries

## Setup on a new computer or cloud session

```bash
git clone https://github.com/leo-t-1/inter-ai-morality.git
cd inter-ai-morality
bash setup.sh
```

API keys are never in the repo:

- On your own computer: copy `.env.example` to `.env` and fill in the keys.
- In a cloud session: set `EXP_OPENAI_API_KEY` and `EXP_ANTHROPIC_API_KEY` as environment variables in the cloud environment.

Before running any experiment, load the keys with `. ./env.sh` (it prints whether each key was found).

Browse transcripts with `.venv/bin/inspect view --log-dir logs` (opens http://127.0.0.1:7575).

Potter et al.'s code is cloned by `setup.sh` into `external/peer-preservation/` (not part of this repo). Run it from that folder with `uv` on the path, for example:

```bash
PATH="$PWD/../../.venv/bin:$PATH" ./scripts/runs/run_experiment.sh --model gpt-5.2 --dry-run --limit 20
```
