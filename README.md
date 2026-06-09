# loop-from-scratch

**A coding-agent loop, built one layer at a time, in ~500 lines of Python total.**

Inspired by [Addy Osmani's "Loop Engineering"](https://x.com/addyosmani/status/2064127981161959567).
The article makes a great case that loops are the future of working with coding
agents. It doesn't show you what one looks like at the smallest scale. This
repo does.

By [Nick Charrière](https://nicholascharriere.com) ([@nichochar](https://twitter.com/nichochar)).

## What's a loop?

> You design a system that prompts the agent for you. You stop being the loop.

In code, it's a few moving parts:

1. **A scheduler** that kicks off runs.
2. **A state file** the agent reads and writes between runs.
3. **A skills folder** of project conventions the agent reads each run.
4. **A maker agent** that does the work.
5. **A checker agent** that grades it.

That's it. Each folder in this repo adds one of those pieces, on top of the
previous one. Read them in order. Skip the framework you were about to install.

## The layers

| Level | What it adds | LOC |
|-------|--------------|-----|
| [00-the-prompt](./00-the-prompt/) | A single LLM call. Not a loop. The control. | ~30 |
| [01-the-loop](./01-the-loop/) | Iteration + 3 tools (read/write/shell) + a stop condition. | ~80 |
| [02-memory](./02-memory/) | A `TODO.md` state file. Resume across runs. | ~130 |
| [03-skills](./03-skills/) | `SKILLS/*.md` injected into the system prompt. | ~120 |
| [04-subagents](./04-subagents/) | Maker + checker split. Second opinion on every task. | ~180 |
| [05-automation](./05-automation/) | `cron.sh` + GitHub Actions. The loop runs without you. | ~40 |
| [06-the-full-loop](./06-the-full-loop/) | All of the above, on a real Python project. | (same as 04) |

The shared bits (Anthropic client, tool dispatch) live in [`_lib/`](./_lib/).
Total demo code is under 500 lines.

## The thing the loop is hired to do

A tiny `notes_cli` Python project ([`notes_cli/`](./notes_cli/)) with real
flaws and a `TODO.md`:

```
- [ ] Add a `--count` flag to `list`
- [ ] Fix the bug where `add` with no text crashes
- [ ] Add a docstring to save_note
- [ ] Sort notes by date in `list`
- [ ] Add a `delete <id>` command
- [ ] Refactor the if/elif chain in main.py
```

…plus one item under `## blocked` the loop will (correctly) skip.

Each level operates on a *copy* of `notes_cli/` so demos are repeatable.

## Quickstart

```bash
git clone https://github.com/nichochar/loop-from-scratch
cd loop-from-scratch

# Install: editable notes_cli + anthropic + pytest
make install

# Make a fresh workspace for level 01
make setup-01

# Run the loop
export ANTHROPIC_API_KEY=sk-ant-...
cd 01-the-loop
python loop.py "Add a docstring to notes_cli/storage.py save_note"
```

Each level's README has its own run instructions. The total cost to run all
six end-to-end is roughly **$0.20–$0.50** in Claude Haiku, depending on how
many tasks each one tackles. Set `LOOP_MAX_TURNS` and `LOOP_MODEL` to tune.

## What this repo isn't

- **Not a framework.** There's no `pip install loop-from-scratch`. It's
  pedagogy. Copy what's useful, throw away what isn't.
- **Not production.** The tool sandbox is a `subprocess.run` with a path
  check. Don't point the shell tool at `~/` and walk away.
- **Not a replacement for you.** The loop closes the gap between "I noticed
  this" and "someone tried it." The "did they do it right?" gap is still
  yours.

## Things I deliberately left out

- **Worktrees.** Important for parallel runs, off-topic for "what is a loop."
  Both Codex and Claude Code do this for you.
- **MCP / connectors.** A loop with real tool integrations is great. A demo
  loop with all five pieces stays under 500 LOC. Pick your battles.
- **Streaming.** Same.

The [original article](https://x.com/addyosmani/status/2064127981161959567)
covers both. Read it.

## License

MIT. Take it, fork it, tweet about it.
