# 04 · Sub-agents (maker + checker)

**The maker writes the code. The checker grades it. They're not the same agent.**

Same loop, but each task now runs through two roles in sequence:

1. **Maker** — same system prompt as before, writes the code, runs tests,
   says DONE.
2. **Checker** — fresh context, different system prompt, *cannot edit files*.
   Inspects the diff and the tests itself. Replies APPROVE or REJECT.

If the checker rejects, the maker gets the feedback and tries again. Two
rounds max.

## Why bother

The model that wrote the code will tell you the code is great. Of course it
will. The checker isn't smarter — it's just **not invested**. Different
instructions, different starting context. That alone catches a surprising
amount of "tests pass on this machine" energy.

A simpler version of this exists in real life: **just run pytest + lint and
feed the output back**. Deterministic verification beats another LLM call 80%
of the time. We use a checker LLM here because it covers the other 20% —
"did you actually solve the right thing, in the project's style?"

## Setup

```bash
make setup-04
```

## Run

```bash
python loop.py
python loop.py --all
```

Watch the `M` (maker) and `C` (checker) prefixed lines. When the checker
rejects, you'll see exactly why, and the maker takes another swing.

## What you just got

- **A second opinion.** Stop trusting the first answer.
- **A grader that didn't write the code.** This is the trick.

## What's still missing

- A human still has to invoke `python loop.py`. The loop doesn't run by
  itself.

→ [Next: 05-automation](../05-automation/)
