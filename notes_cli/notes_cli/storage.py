"""Storage for notes. Backed by a JSON file."""
import json
import os
from datetime import datetime
from pathlib import Path

DB_PATH = Path(os.environ.get("NOTES_DB", "notes.json"))


def _load() -> dict:
    if not DB_PATH.exists():
        return {}
    return json.loads(DB_PATH.read_text())


def _dump(data: dict) -> None:
    DB_PATH.write_text(json.dumps(data, indent=2))


def save_note(text: str) -> str:
    data = _load()
    note_id = str(len(data) + 1)
    data[note_id] = {
        "text": text,
        "created_at": datetime.utcnow().isoformat(),
    }
    _dump(data)
    return note_id


def all_notes() -> dict:
    return _load()
