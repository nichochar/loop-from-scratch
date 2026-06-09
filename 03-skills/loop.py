"""Level 03: a loop that reads project skills.

Same as 02, but the system prompt now injects the contents of `SKILLS/*.md`
from the workspace. The agent stops guessing your conventions because you
wrote them down.

Skills are just markdown files. There is no special format you have to learn.
Each one is a "here's how we do <thing> in this project" note.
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
SKILLS = REPO / "SKILLS"
MAX_TURNS = int(os.environ.get("LOOP_MAX_TURNS", "15"))


def load_skills() -> str:
    if not SKILLS.exists():
        return ""
    parts = []
    for p in sorted(SKILLS.glob("*.md")):
        parts.append(f"--- skill: {p.stem} ---\n{p.read_text()}")
    return "\n\n".join(parts)


def system_prompt() -> str:
    base = """You are a coding agent working in the repo at ./.

Tools: read_file, write_file, run_shell.
You're given ONE task from a TODO list. Complete it, run tests, and stop.
When done, reply with exactly: DONE: <one-line summary>
Be terse. Don't explain — act.
"""
    skills = load_skills()
    if skills:
        base += "\n\nPROJECT SKILLS (read these — they describe how this repo works):\n\n" + skills
    return base


client = Anthropic()


def read_todo():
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
    return sections["open"]


def mark_done(item: str, summary: str) -> None:
    text = TODO.read_text()
    text = text.replace(f"- [ ] {item}\n", "", 1)
    text = re.sub(r"(## done\s*\n)", rf"\1- [x] {item} — {summary}\n", text, count=1)
    TODO.write_text(text)


def run_one(task: str):
    system = system_prompt()
    messages = [{"role": "user", "content": f"Task: {task}"}]
    ti = to = 0
    for turn in range(1, MAX_TURNS + 1):
        resp = client.messages.create(
            model=MODEL, max_tokens=MAX_TOKENS, system=system,
            tools=TOOL_SPECS, messages=messages,
        )
        ti += resp.usage.input_tokens
        to += resp.usage.output_tokens
        text = "\n".join(b.text for b in resp.content if b.type == "text").strip()
        tools = [b for b in resp.content if b.type == "tool_use"]
        if text:
            print(f"  [turn {turn}] {text[:200]}")
        for tb in tools:
            print(f"    → {tb.name}({str(tb.input)[:100].replace(chr(10), ' ')})")
        if resp.stop_reason == "end_turn" and not tools:
            summary = text.split("DONE:", 1)[-1].splitlines()[0].strip() or "completed"
            return True, summary, ti, to
        messages.append({"role": "assistant", "content": resp.content})
        if tools:
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": tb.id, "content": dispatch(REPO, tb.name, tb.input)}
                for tb in tools
            ]})
    return False, "MAX_TURNS", ti, to


def main():
    if not TODO.exists():
        print("run `make setup-03` first", file=sys.stderr)
        return 2
    keep = "--all" in sys.argv
    grand_in = grand_out = 0
    n = 0
    while True:
        open_items = read_todo()
        if not open_items:
            print("\n[done] nothing open")
            break
        task = open_items[0]
        print(f"\n━━━ {task}")
        ok, summary, ti, to = run_one(task)
        grand_in += ti
        grand_out += to
        if ok:
            mark_done(task, summary)
            n += 1
            print(f"  ✓ {summary}")
        else:
            print(f"  ✗ {summary}")
            break
        if not keep:
            break
    cost = grand_in / 1_000_000 + grand_out * 5 / 1_000_000
    print(f"\n[run] {n} task(s) | in={grand_in} out={grand_out} ~${cost:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
