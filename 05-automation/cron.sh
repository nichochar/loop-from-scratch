#!/usr/bin/env bash
# Run the loop on a schedule. Drop into crontab(5):
#   0 9 * * *  /path/to/loop-from-scratch/05-automation/cron.sh >> ~/loop.log 2>&1
set -euo pipefail

# Run from the repo root. Points at the level-04 loop because the logic is
# identical — automation is about WHEN it runs, not what it does.
cd "$(dirname "$0")/.."

# Pull latest first — if the loop opens PRs / commits, you don't want it
# diverging from main.
git pull --rebase || true

# Run one task per cron tick. Use --all if you want it to drain the TODO.
python3 04-subagents/loop.py
