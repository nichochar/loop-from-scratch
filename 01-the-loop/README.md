# 01 · The Loop

**The whole repo, in one file: [`loop.py`](./loop.py). 80 lines. Read it.**

A loop is just:

1. Call the model with the conversation so far.
2. If it called a tool, run the tool, append the result, go to 1.
3. If it didn't, stop.
4. Bail out if you hit a turn cap (so a confused loop can't drain your wallet).

That's it. There is no framework. There is no magic.

## Setup

```bash
# from the repo root
make setup-01     # copies notes_cli/ → 01-the-loop/workspace/
export ANTHROPIC_API_KEY=sk-ant-...
```

## Run

```bash
python loop.py "Add a --count flag to the notes_cli list command that prints the total at the end"
```

You'll watch it `read_file`, `write_file`, then `run_shell` to verify tests
pass. It stops on its own. Then look at `workspace/` — your code changed.

## What you just got

- **Iteration** — the model can take many turns, not one.
- **Tools** — three of them: read, write, shell. Enough to do real work.
- **A stop condition** — `end_turn` with no tool calls, or `MAX_TURNS`.
- **A cost guard** — turn cap + token printout. Loops without these are how
  you burn $50 on accident.

## What's still missing

- The loop forgets everything when it ends. Run it again, it starts fresh.
- *You* still picked the task. The loop didn't discover it.
- The model is grading its own homework — "tests pass" is whatever the model
  *claims* tests do.

Next: a state file the loop reads and writes, so it can resume.

→ [Next: 02-memory](../02-memory/)
