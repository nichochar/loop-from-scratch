"""The 3 tools the agent gets in every level: read_file, write_file, run_shell.

That's it. A loop doesn't need 30 tools to be a loop. It needs enough
deterministic verbs to actually do the work.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

TOOL_SPECS = [
    {
        "name": "read_file",
        "description": "Read a file from the working repo. Returns the full contents.",
        "input_schema": {
            "type": "object",
            "properties": {"path": {"type": "string"}},
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Overwrite a file with new contents. Creates parent dirs if needed.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {"type": "string"},
                "contents": {"type": "string"},
            },
            "required": ["path", "contents"],
        },
    },
    {
        "name": "run_shell",
        "description": "Run a shell command in the working repo. Returns stdout+stderr and exit code. Use for tests, lint, ls, grep, etc. 30s timeout.",
        "input_schema": {
            "type": "object",
            "properties": {"command": {"type": "string"}},
            "required": ["command"],
        },
    },
]


def _safe(root: Path, p: str) -> Path:
    full = (root / p).resolve()
    if root.resolve() not in full.parents and full != root.resolve():
        raise ValueError(f"path escapes root: {p}")
    return full


def dispatch(root: Path, name: str, args: dict) -> str:
    """Execute a tool call. Returns a string result the model can read."""
    if name == "read_file":
        try:
            return _safe(root, args["path"]).read_text()
        except Exception as e:
            return f"ERROR: {e}"

    if name == "write_file":
        try:
            path = _safe(root, args["path"])
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(args["contents"])
            return f"wrote {len(args['contents'])} bytes to {args['path']}"
        except Exception as e:
            return f"ERROR: {e}"

    if name == "run_shell":
        try:
            r = subprocess.run(
                args["command"],
                shell=True,
                cwd=str(root),
                capture_output=True,
                text=True,
                timeout=30,
            )
            out = (r.stdout + r.stderr).strip()
            return f"[exit {r.returncode}]\n{out[:4000]}"
        except subprocess.TimeoutExpired:
            return "ERROR: timeout"
        except Exception as e:
            return f"ERROR: {e}"

    return f"ERROR: unknown tool {name}"
