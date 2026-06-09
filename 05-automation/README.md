# 05 · Automation

**The loop runs without you.**

The loop logic is identical to 04. What's new is two files that invoke it on
a schedule:

- [`cron.sh`](./cron.sh) — drop into crontab on your laptop.
- [`.github-workflows-example.yml`](./.github-workflows-example.yml) — same
  thing, but on GitHub Actions, with PR creation so the work shows up in
  your review queue instead of on your branch.

## The whole level is two files

That's the point. There is no new `loop.py` in this folder. Level 04's loop
is the loop. This folder is *just* the schedule.

Read them both — `cron.sh` and `.github-workflows-example.yml`. Each is
shorter than this README.

## Why this is the boring-on-purpose level

Once your loop exists, "schedule it" is *just cron*. There is no AI-specific
infra for this. People sometimes make this part sound mysterious — it isn't.
It's the same `0 9 * * *` you've used for backups for 20 years.

## What you just got

- **A heartbeat.** The loop will find work whether you opened your laptop
  or not.
- **A way to see findings without sitting at the terminal** (PRs, logs).

## What's still missing

- Nothing structural. The next folder is just all five pieces together on a
  real task.

→ [Next: 06-the-full-loop](../06-the-full-loop/)
