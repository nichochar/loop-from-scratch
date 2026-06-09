# Skill: style

- Small functions, plain data. Avoid classes unless they earn their keep.
- Type hints on public functions.
- Docstrings are one short paragraph, not a thesis. Example:

  ```python
  def save_note(text: str) -> str:
      """Persist a note and return its id."""
  ```

- No new dependencies without a real reason.
- When you add a CLI flag, add a short usage line in the help text.
