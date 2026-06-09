"""Tests for the `add` command.

NOTE: test_add_empty_input fails on purpose. The loop is expected to fix it.
"""
import os
import tempfile
from pathlib import Path

import pytest

from notes_cli import main, storage


@pytest.fixture(autouse=True)
def tmp_db(monkeypatch):
    with tempfile.TemporaryDirectory() as d:
        db = Path(d) / "notes.json"
        monkeypatch.setattr(storage, "DB_PATH", db)
        yield db


def test_add_simple():
    rc = main.main(["add", "buy milk"])
    assert rc == 0
    notes = storage.all_notes()
    assert any(n["text"] == "buy milk" for n in notes.values())


def test_add_empty_input():
    """Currently fails: `notes add` (no text) should error gracefully, not save an empty note."""
    rc = main.main(["add"])
    assert rc != 0  # should reject empty input
