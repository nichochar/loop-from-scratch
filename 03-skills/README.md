# 03 · Skills

**Stop re-explaining your project every session.**

Same loop as 02, but the workspace now has a `SKILLS/` folder full of
markdown files. The loop reads them into the system prompt at the start of
every task. The agent stops guessing your conventions.

A skill is just a markdown file. That's the whole spec. No frontmatter is
required for this demo. Both Claude Code and Codex use a slightly fancier
version of the same idea (`SKILL.md` with a description). The point is the
same: project knowledge lives **outside** the conversation.

## Setup

```bash
make setup-03
```

`make setup-03` also drops two example skills into `workspace/SKILLS/`:

- `testing.md` — "always run pytest after a change"
- `style.md` — "this project uses small functions and avoids classes"

## Run

```bash
python loop.py            # next open TODO, with skills in scope
python loop.py --all
```

Compare the agent's behavior to level 02. With skills loaded, it goes
straight to the right test command and matches your style.

## What you just got

- **Project context, written down.** Agent doesn't re-derive it every run.
- **A way to encode "the one rule that bit us last time"** so it never bites
  again.

## What's still missing

- One agent writes the code AND grades it. That's a problem.

→ [Next: 04-subagents](../04-subagents/)
