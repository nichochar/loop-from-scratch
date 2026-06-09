# TODO

The loop reads this file. It picks the top open item, attempts it, and moves
completed items to `## done`. Items in `## blocked` need a human and are skipped.

## open

- [ ] Add a `--count` flag to `list` that prints the number of notes at the end
- [ ] Fix the bug where `add` with no text crashes / saves an empty note (see tests/test_add.py::test_add_empty_input)
- [ ] Add a docstring to `notes_cli/storage.py::save_note`
- [ ] Sort notes by `created_at` in the `list` command (currently insertion order)
- [ ] Add a `delete <id>` command
- [ ] Refactor the `cmd ==` chain in `main.py` into a dispatch dict

## blocked

- [ ] Migrate storage from JSON to SQLite — needs human decision on schema + migration plan

## done
