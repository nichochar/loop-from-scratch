"""Tiny shared Anthropic client. Kept dumb on purpose.

Every level imports `call(system, user)` and gets back a string. That's it.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass

try:
    from anthropic import Anthropic
except ImportError:
    print("missing dep: pip install anthropic", file=sys.stderr)
    raise

# Haiku is plenty for these demos. Override via env if you want.
MODEL = os.environ.get("LOOP_MODEL", "claude-haiku-4-5")
MAX_TOKENS = int(os.environ.get("LOOP_MAX_TOKENS", "2000"))

_client = Anthropic()  # reads ANTHROPIC_API_KEY


@dataclass
class Reply:
    text: str
    input_tokens: int
    output_tokens: int

    @property
    def usd(self) -> float:
        # rough Haiku 4.5 pricing as of 2026: $1/MTok in, $5/MTok out
        return self.input_tokens / 1_000_000 + self.output_tokens * 5 / 1_000_000


def call(system: str, user: str) -> Reply:
    """One-shot LLM call. Returns text + token usage. No retries, no streaming."""
    resp = _client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    text = "".join(b.text for b in resp.content if b.type == "text")
    return Reply(
        text=text,
        input_tokens=resp.usage.input_tokens,
        output_tokens=resp.usage.output_tokens,
    )
