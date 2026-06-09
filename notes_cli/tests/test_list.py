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


def test_list_empty(capsys):
    rc = main.main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert out == ""


def test_list_after_add(capsys):
    main.main(["add", "first"])
    main.main(["add", "second"])
    capsys.readouterr()  # clear
    rc = main.main(["list"])
    assert rc == 0
    out = capsys.readouterr().out
    assert "first" in out
    assert "second" in out
