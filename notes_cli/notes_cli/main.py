"""Tiny notes CLI. Intentionally rough — the loop will improve it."""
import sys
from . import storage


def main(argv=None):
    argv = argv if argv is not None else sys.argv[1:]
    if not argv:
        print("usage: notes <add|list> [args]")
        return 1

    cmd = argv[0]

    if cmd == "add":
        text = " ".join(argv[1:])
        note_id = storage.save_note(text)
        print(f"saved note {note_id}")
        return 0
    elif cmd == "list":
        notes = storage.all_notes()
        for note_id, note in notes.items():
            print(f"{note_id}: {note['text']}")
        return 0
    else:
        print(f"unknown command: {cmd}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
