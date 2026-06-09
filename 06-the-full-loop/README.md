# 06 · The Full Loop

**All five pieces, one task at a time, until the TODO is empty.**

This is the destination. The `loop.py` here is the same file as 04 — the
maker/checker split is the final form of the loop. With skills loaded from
`workspace/SKILLS/`, memory in `workspace/TODO.md`, and the scheduling
example from 05 if you want to leave it running.

## Setup

```bash
make setup-06
```

## Run

```bash
python loop.py --all
```

Walk away. Come back. Look at:

- `workspace/TODO.md` — items moved from `## open` to `## done`.
- `workspace/notes_cli/main.py` — actually changed.
- `workspace/tests/` — pytest still green.

If the loop got stuck on something, it leaves it in `## open` and stops, so
the next run picks up where it left off.

## What this is, in one sentence

You designed a system that turns a markdown checklist into shipped code,
checked by a second agent, persisted across runs. Then you went to lunch.

## What this isn't

A replacement for you. The loop closed the gap between "task identified"
and "task attempted." Whether the attempt is *good* is still on you. Read
the diff. Run the code. Stay the engineer.

→ [Back to top-level README](../README.md)
