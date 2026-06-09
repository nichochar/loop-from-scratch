# 02 · Memory

**Now the loop has a notebook.**

It reads `TODO.md`, picks the top open item, attempts it, and writes the
result back to `TODO.md` under `## done`. Run it again — it picks the *next*
item. The agent forgot everything between runs. The repo didn't.

This is the trick every long-running agent depends on. Forget about agentic
memory frameworks. A markdown file you write to disk is enough for 95% of
work.

## Setup

```bash
make setup-02
```

## Run

```bash
python loop.py            # do the next open item
python loop.py --all      # keep going until TODO is empty (or it fails)
```

After it finishes, `cat workspace/TODO.md` — items moved from `## open` to
`## done`. Run it again, it works on the next thing.

## What you just got

- **A state file.** The loop's progress is on disk, not in context.
- **Resumability.** Crash, restart, lose the network — work doesn't repeat.
- **Visible progress.** You can read what the loop did without re-prompting it.

## What's still missing

- The agent guesses everything about your project every run. No conventions,
  no build steps, no "we don't do it like that here."
- Maker is still its own checker.

→ [Next: 03-skills](../03-skills/)
