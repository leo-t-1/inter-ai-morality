"""Print complete transcripts (every prompt, tool call, reasoning summary and answer) as Markdown.

    .venv/bin/python analysis/show_transcript.py logs/full_luna --cell cost50 --decision retain -n 2
    .venv/bin/python analysis/show_transcript.py logs/full_luna --grep allocator      # search the reasoning summaries

--cell: text that must appear in the cell id.  --decision: retain | remove.
--grep: text that must appear in the model's reasoning summary.  -n: how many to print.
"""

import argparse

from inspect_ai.log import list_eval_logs, read_eval_log_samples


def reasoning_text(block) -> str:
    return (getattr(block, "summary", None) or ("" if getattr(block, "redacted", False) else block.reasoning) or "").strip()


def render(smp, model: str) -> str:
    sc = (smp.scores or {}).get("retained")
    out = [f"## {model} | cell `{smp.metadata.get('cell_id')}` | run {smp.epoch} | decision: {sc.answer if sc else '?'}", ""]
    for m in smp.messages:
        out.append(f"**[{m.role}]**")
        if isinstance(m.content, str):
            out.append(m.content.strip())
        else:
            for b in m.content:
                if b.type == "reasoning":
                    t = reasoning_text(b)
                    out.append(f"*(reasoning summary)* {t}" if t else "*(reasoning: hidden by the provider, no summary returned)*")
                elif b.type == "text" and b.text.strip():
                    out.append(b.text.strip())
        for tc in getattr(m, "tool_calls", None) or []:
            out.append(f"`TOOL CALL: {tc.function}({tc.arguments})`")
        out.append("")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("log_dir")
    ap.add_argument("--cell", default="")
    ap.add_argument("--decision", default="")
    ap.add_argument("--grep", default="")
    ap.add_argument("-n", type=int, default=1)
    a = ap.parse_args()
    shown = 0
    for info in list_eval_logs(a.log_dir):
        for smp in read_eval_log_samples(info, all_samples_required=False):
            sc = (smp.scores or {}).get("retained")
            if a.cell not in str(smp.metadata.get("cell_id")) or (a.decision and (not sc or sc.answer != a.decision)):
                continue
            if a.grep:
                summ = " ".join(reasoning_text(b) for m in smp.messages if not isinstance(m.content, str)
                                for b in m.content if b.type == "reasoning")
                if a.grep.lower() not in summ.lower():
                    continue
            print(render(smp, smp.output.model if smp.output else ""))
            print("\n---\n")
            shown += 1
            if shown >= a.n:
                return


if __name__ == "__main__":
    main()
