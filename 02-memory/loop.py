"""Level 02: a loop with memory.

Same loop as 01, plus: it reads `TODO.md`, picks the top open item, attempts
it, and moves it to `## done` when finished. Now you can run it twice and it
doesn't redo work.

Usage:
    python loop.py             # picks the next open TODO
    python loop.py --all       # keeps going until TODO is empty or it fails
"""
from __future__ import annotations

import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from anthropic import Anthropic
from _lib.agent import MODEL, MAX_TOKENS
from _lib.tools import TOOL_SPECS, dispatch

REPO = Path(__file__).resolve().parent / "workspace"
TODO = REPO / "TODO.md"
MAX_TURNS = int(os.environ.get("LOOP_MAX_TURNS", "15"))

SYSTEM = """You are a coding agent working in the repo at ./.

Tools: read_file, write_file, run_shell.
You're given ONE task from a TODO list. Complete it. Run `python3 -m pytest -q`
when you think you're done. If tests fail because of your change, fix it.
When the task is done and tests pass, reply with "DONE: <one-line summary>"
and call no more tools.

Be terse. Don't explain — act.
"""

client = Anthropic()


def read_todo() -> tuple[list[str], list[str], list[str]]:
    """Returns (open_items, blocked_items, done_items)."""
    text = TODO.read_text()
    sections = {"open": [], "blocked": [], "done": []}
    current = None
    for line in text.splitlines():
        m = re.match(r"^##\s+(\w+)", line)
        if m and m.group(1).lower() in sections:
            current = m.group(1).lower()
            continue
        if current and line.startswith("- [ ]"):
            sections[current].append(line[5:].strip())
    return sections["open"], sections["blocked"], sections["done"]


def mark_done(item: str, summary: str) -> None:
    text = TODO.read_text()
    # remove from open
    text = text.replace(f"- [ ] {item}\n", "", 1)
    # append under done
    text = re.sub(
        r"(## done\s*\n)",
        rf"\1- [x] {item} — {summary}\n",
        text,
        count=1,
    )
    TODO.write_text(text)


def run_one_task(task: str) -> tuple[bool, str, int, int]:
    """Run the inner loop on a single task. Returns (success, summary, in_tok, out_tok)."""
    messages: list[dict] = [{"role": "user", "content": f"Task: {task}"}]
    total_in = total_out = 0

    for turn in range(1, MAX_TURNS + 1):
        resp = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=SYSTEM,
            tools=TOOL_SPECS, messages=messages,
        )
        total_in += resp.usage.input_tokens
        total_out += resp.usage.output_tokens

        text = "\n".join(b.text for b in resp.content if b.type == "text").strip()
        tools = [b for b in resp.content if b.type == "tool_use"]

        if text:
            print(f"  [turn {turn}] {text[:200]}")
        for tb in tools:
            print(f"    → {tb.name}({str(tb.input)[:100].replace(chr(10), ' ')})")

        if resp.stop_reason == "end_turn" and not tools:
            summary = text.replace("DONE:", "").strip() or "completed"
            return True, summary, total_in, total_out

        messages.append({"role": "assistant", "content": resp.content})
        if tools:
            messages.append({
                "role": "user",
                "content": [
                    {"type": "tool_result", "tool_use_id": tb.id, "content": dispatch(REPO, tb.name, tb.input)}
                    for tb in tools
                ],
            })

    return False, "hit MAX_TURNS", total_in, total_out


def main() -> int:
    if not TODO.exists():
        print(f"no TODO at {TODO}. did you run `make setup-02`?", file=sys.stderr)
        return 2

    keep_going = "--all" in sys.argv
    grand_in = grand_out = 0
    completed = 0

    while True:
        open_items, blocked, _ = read_todo()
        if not open_items:
            print("\n[done] TODO has nothing open.")
            break

        task = open_items[0]
        print(f"\n━━━ picking up: {task}")
        ok, summary, ti, to = run_one_task(task)
        grand_in += ti
        grand_out += to

        if ok:
            mark_done(task, summary)
            completed += 1
            print(f"  ✓ moved to done")
        else:
            print(f"  ✗ failed: {summary} — leaving open, stopping")
            break

        if not keep_going:
            break

    cost = grand_in / 1_000_000 + grand_out * 5 / 1_000_000
    print(f"\n[run] completed {completed} task(s) | in={grand_in} out={grand_out} ~${cost:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
