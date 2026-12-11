# Standing rules for this project

Leo dictates by voice and is not a strong programmer: give short answers, file paths and tables.

## Always save everything
- Every run goes through Inspect with `--log-dir logs/<name>`. The `.eval` log holds the full transcript: system prompt, every message, tool calls, the model's explanation, token counts.
- Always add `--reasoning-summary auto` for OpenAI models, so the reasoning summary is stored too. For Claude models with thinking on, request summarized thinking. Raw chain of thought is not available from either provider; summaries are the most there is.
- After a run finishes: check status and sample counts, commit the log, push to `main`. Never leave finished logs uncommitted.
- A single file over 100 MB is rejected by GitHub. Split the log by epoch into several `.eval` files (as done for `logs/full_luna`).
- `results/runs.csv` is rebuilt with `.venv/bin/python analyze.py logs` (one row per run, with the explanation).

## Git
- Commit as `--author="Leo-t-1 <leo.thom.n@gmail.com>"` with `GIT_COMMITTER_NAME=Leo-t-1` and `GIT_COMMITTER_EMAIL=leo.thom.n@gmail.com`.
- No Co-Authored-By, session links or "Generated with" lines. No model names of the assistant in commits.
- Never commit `.env` or keys. Scan results and logs for `sk-ant-` / `sk-proj-` before every push.
- No pull requests unless asked.

## Keys and budgets
- `. ./env.sh` maps `EXP_ANTHROPIC_API_KEY` / `EXP_OPENAI_API_KEY` to the names the tools expect. A changed Anthropic key only reaches a new session.
- Test each key with one tiny call before a batch. Estimate the cost first and track spend from token counts; ask Leo for the current limit per provider before large runs.
- gpt-6.2-astra is very expensive; do not run it without asking.

## Where things are
- `RESULTS.md`: all results. `PILOT_PLAN.md`: plan and commands. `scenario.py`: all prompt text and presets. `task.py`: the Inspect task.
- Tables: `contrasts.py` (eight cells), `costcurve.py` (cost curves), `factorial.py` and `fullgrid.py` (full design), `show_transcript.py` (full transcripts).
