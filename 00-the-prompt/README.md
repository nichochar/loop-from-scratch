# 00 · The Prompt

**You are here because everyone says "loops" — let's start with what people mean by "not a loop" first.**

A single prompt. One call. One reply. You type, the model answers, done.

This is what 99% of people do with LLMs today. It's also why nothing ships
without you babysitting it.

## Run it

```bash
export ANTHROPIC_API_KEY=sk-ant-...
python prompt.py "Add a --count flag to the notes_cli list command"
```

You'll get a markdown reply with code in it. Useful! But the model didn't
touch your repo, didn't run your tests, didn't even know what the project
looks like. You're the loop.

## What's missing

- No iteration. One turn and out.
- No memory. Next run forgets everything.
- No checking. Whatever the model says is "done", is done.
- No discovery. *You* picked the task.

Every folder after this one adds back one of these pieces.

→ [Next: 01-the-loop](../01-the-loop/)
