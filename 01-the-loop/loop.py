"""Level 01: a loop. Iterate until the agent says it's done OR we hit max turns.

This is the actual core of the whole repo. Read it twice. Everything else just
adds one more box around this.

Usage:
    python loop.py "Add a --count flag to the notes_cli list command"
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from anthropic import Anthropic

from _lib.agent import MODEL, MAX_TOKENS
from _lib.tools import TOOL_SPECS, dispatch

# We point the loop at a COPY of notes_cli so demos are repeatable.
# (See README; copy lives next to this file.)
REPO = Path(__file__).resolve().parent / "workspace"
MAX_TURNS = int(os.environ.get("LOOP_MAX_TURNS", "12"))

SYSTEM = """You are a coding agent working in the repo at ./.

You have three tools: read_file, write_file, run_shell.
Goal: complete the user's task end-to-end. When the task is done, reply with a
plain text message that starts with "DONE:" and a one-line summary. Do not call
any more tools after that.

Run the tests with `python -m pytest -q` when you think you're done.
Be terse. Don't explain — act.
"""

client = Anthropic()


def run(task: str) -> int:
    if not REPO.exists():
        print(f"[setup] copy notes_cli into {REPO} first (see README)", file=sys.stderr)
        return 2

    messages: list[dict] = [{"role": "user", "content": task}]
    total_in = total_out = 0

    for turn in range(1, MAX_TURNS + 1):
        resp = client.messages.create(
            model=MODEL,
            max_tokens=MAX_TOKENS,
            system=SYSTEM,
            tools=TOOL_SPECS,
            messages=messages,
        )
        total_in += resp.usage.input_tokens
        total_out += resp.usage.output_tokens

        # Surface text + tool calls the agent made this turn.
        text_blocks = [b.text for b in resp.content if b.type == "text"]
        tool_blocks = [b for b in resp.content if b.type == "tool_use"]
        text = "\n".join(text_blocks).strip()

        if text:
            print(f"\n[turn {turn}] {text}")

        # Stop condition: agent said DONE and asked for no tools.
        if resp.stop_reason == "end_turn" and not tool_blocks:
            print(f"\n[stop] agent ended after {turn} turn(s)")
            break

        # Echo tool calls so viewers see what's happening.
        for tb in tool_blocks:
            preview = str(tb.input)[:120].replace("\n", " ")
            print(f"  → {tb.name}({preview})")

        # Pass the assistant turn back, then dispatch each tool and append results.
        messages.append({"role": "assistant", "content": resp.content})
        tool_results = []
        for tb in tool_blocks:
            result = dispatch(REPO, tb.name, tb.input)
            tool_results.append(
                {"type": "tool_result", "tool_use_id": tb.id, "content": result}
            )
        if tool_results:
            messages.append({"role": "user", "content": tool_results})
    else:
        print(f"\n[stop] hit MAX_TURNS={MAX_TURNS} without a DONE")

    cost = total_in / 1_000_000 + total_out * 5 / 1_000_000
    print(f"\n[cost] in={total_in} out={total_out} ~${cost:.4f}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("usage: python loop.py 'your task'")
        sys.exit(1)
    sys.exit(run(" ".join(sys.argv[1:])))
