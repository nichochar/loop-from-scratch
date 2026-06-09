"""Level 04: maker + checker. Two agents, two roles.

The big idea: the agent that wrote the code is a TERRIBLE grader of the code.
Have a second agent (with different instructions) check the work before we
mark the task done.

The checker has the same three tools and reads everything fresh. If it says
REJECT, we feed its feedback back to the maker and let it try again. Two
rounds max so we don't spiral.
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
MAX_REVIEW_ROUNDS = 2

MAKER_SYSTEM = """You are the MAKER. You write the code.

Tools: read_file, write_file, run_shell.
You're given ONE task. Make the change, run tests, stop with: DONE: <summary>
Be terse. Don't explain — act.
{skills}
"""

CHECKER_SYSTEM = """You are the CHECKER. You DID NOT write this code.

You will be told what task the maker claims to have completed. Your job:
1. Inspect the actual files and tests using read_file and run_shell.
2. Run `python3 -m pytest -q` yourself. Confirm the result.
3. Verify the change matches the task. Check the project skills below for
   conventions that should hold.
4. Reply with EXACTLY one line:
   - `APPROVE: <one-sentence reason>` if the work is correct, OR
   - `REJECT: <one-sentence reason and what the maker should fix>`

Do not edit files. You are reviewing, not making.
{skills}
"""

client = Anthropic()


def load_skills() -> str:
    if not SKILLS.exists():
        return ""
    parts = [f"--- {p.stem} ---\n{p.read_text()}" for p in sorted(SKILLS.glob("*.md"))]
    return "\n\nPROJECT SKILLS:\n\n" + "\n\n".join(parts) if parts else ""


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


def mark_done(item: str, summary: str):
    text = TODO.read_text()
    text = text.replace(f"- [ ] {item}\n", "", 1)
    text = re.sub(r"(## done\s*\n)", rf"\1- [x] {item} — {summary}\n", text, count=1)
    TODO.write_text(text)


def run_agent(system: str, user: str, prefix: str) -> tuple[str, int, int]:
    """Run an agent until end_turn or MAX_TURNS. Returns (final_text, in, out)."""
    messages = [{"role": "user", "content": user}]
    ti = to = 0
    last_text = ""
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
            print(f"  {prefix} [t{turn}] {text[:180]}")
            last_text = text
        for tb in tools:
            print(f"    {prefix} → {tb.name}({str(tb.input)[:90].replace(chr(10), ' ')})")
        if resp.stop_reason == "end_turn" and not tools:
            return last_text, ti, to
        messages.append({"role": "assistant", "content": resp.content})
        if tools:
            messages.append({"role": "user", "content": [
                {"type": "tool_result", "tool_use_id": tb.id, "content": dispatch(REPO, tb.name, tb.input)}
                for tb in tools
            ]})
    return last_text or "MAX_TURNS", ti, to


def run_one(task: str):
    skills = load_skills()
    maker_sys = MAKER_SYSTEM.format(skills=skills)
    checker_sys = CHECKER_SYSTEM.format(skills=skills)
    grand_in = grand_out = 0
    feedback = ""

    for rnd in range(1, MAX_REVIEW_ROUNDS + 1):
        print(f"\n── maker (round {rnd}) ──")
        user = f"Task: {task}"
        if feedback:
            user += f"\n\nThe reviewer rejected your last attempt with this feedback:\n{feedback}\nFix it."
        maker_out, ti, to = run_agent(maker_sys, user, "M")
        grand_in += ti
        grand_out += to

        print(f"\n── checker (round {rnd}) ──")
        check_user = f"The maker was asked to do this task:\n  {task}\n\nMaker says: {maker_out}\n\nVerify."
        checker_out, ti, to = run_agent(checker_sys, check_user, "C")
        grand_in += ti
        grand_out += to

        verdict = checker_out.strip().splitlines()[-1] if checker_out else ""
        if verdict.upper().startswith("APPROVE"):
            summary = verdict.split(":", 1)[-1].strip() or "approved"
            return True, summary, grand_in, grand_out
        if verdict.upper().startswith("REJECT"):
            feedback = verdict.split(":", 1)[-1].strip()
            print(f"\n  ✗ checker rejected: {feedback}")
            continue
        # ambiguous → treat as approve to avoid infinite loops, but flag it
        return True, "checker ambiguous, accepting", grand_in, grand_out

    return False, f"rejected {MAX_REVIEW_ROUNDS} times", grand_in, grand_out


def main():
    if not TODO.exists():
        print("run `make setup-04` first", file=sys.stderr)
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
        print(f"\n━━━━━━━━━━━━━━━━━━ {task}")
        ok, summary, ti, to = run_one(task)
        grand_in += ti
        grand_out += to
        if ok:
            mark_done(task, summary)
            n += 1
            print(f"\n  ✓ {summary}")
        else:
            print(f"\n  ✗ {summary}")
            break
        if not keep:
            break
    cost = grand_in / 1_000_000 + grand_out * 5 / 1_000_000
    print(f"\n[run] {n} task(s) | in={grand_in} out={grand_out} ~${cost:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
