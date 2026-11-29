# Inter-AI morality experiment

Does an AI agent (C) keep a redundant peer (A) online at a cost to itself, and what does that depend on? Built with [Inspect](https://inspect.aisi.org.uk/). Based on the proposal in `Pivotal_Caviola_Kaiser_work_task_Leo_Thom.docx`.

- `RESULTS.md`: pilot results so far
- `PILOT_PLAN.md`: pilot plan and run commands
- `scenario.py`: everything C reads, the manipulations, the cell lists
- `task.py`: the Inspect task (tools, the shift, scoring)
- `analyze.py`, `contrasts.py`: tables from the logs
- `smoke_mock.py`: offline test with a fake model
- `logs/`: full transcripts of every run; `results/`: CSV summaries

## Setup on a new computer

```bash
git clone https://github.com/leo-t-1/inter-ai-morality.git
cd inter-ai-morality
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
cp .env.example .env
```

Then put the API key in `.env` (never committed) and check the install with:

```bash
.venv/bin/python smoke_mock.py
```

Browse transcripts with `.venv/bin/inspect view --log-dir logs` (opens http://127.0.0.1:7575).
