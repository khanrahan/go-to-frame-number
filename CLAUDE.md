# Go to Frame Number

Autodesk Flame 2025+ Media Panel plugin (Python 3.11, PySide6). It moves the
positioner of the selected clips and/or sequences to a frame number. It
follows the layout of `../continue-folder/` (see the `flame-script-refactor`
skill).

## Running things

- Tests: `.venv/bin/python -m pytest -q` (`python` is not on PATH).
- Lint: `ruff check .` (ruff is installed globally, not in `.venv`).
- `flame` and the bundled PySide6 only import inside Flame, so
  `go_to_frame_number.py` and the window/widget modules cannot be imported or
  run here. There is no model module, so `tests/test_version.py` is the only
  test; say so when a change touches anything it doesn't cover.

## Layout

All modules sit flat in the repo root, prefixed `go_to_frame_number_`,
because Flame loads every `go_to_frame_number*.py` from one folder.

- `go_to_frame_number.py`: entry point and controller (`GoToFrameNumber`),
  the Flame menu hook, and `TITLE` / `VERSION_INFO` / `FRAME_MIN` /
  `FRAME_MAX` / `FRAME_START` constants. Moving the positioners lives in the
  controller.
- Window: `_window_main` (`WindowMain`). It emits Qt signals; the controller
  connects them and reads `frame`. It takes the range and start as arguments
  and has no flame import.
- Widgets: `_pyflame_button`, `_pyflame_colors`, `_pyflame_label`,
  `_pyflame_slider` and `_pyflame_window_mixin` are copies of the
  pyflame-lib-knhn library (`../pyflame-lib-knhn/`, `master` branch,
  v3.0.1), with only their imports renamed (`pyflame_` →
  `go_to_frame_number_pyflame_`). Fix them there first, then copy across.
  The controller gets the Flame parent window from
  `WindowMain.get_flame_parent()`.

## Conventions

- Module and class names use the same word order: `<script>_<group>_<thing>`
  → `<Group><Thing>` (`window_main` → `WindowMain`, `pyflame_slider` →
  `PyFlameSlider`).
- Style is set in `pyproject.toml`: single quotes, Google docstrings, code
  lines ≤ 88, docstring lines ≤ 79.
- Rename files with `git mv`, never a plain move.

## Leave as is

- The `go_to_frame_number.py` module docstring is a fixed Flame script
  header and fails D205/D212/D415 (silenced with `noqa`). Don't reformat it.
- The version appears in that header, in `VERSION_INFO` and in
  `pyproject.toml`. Bump all three together, along with `Update Date`.
  `tests/test_version.py` checks they match.
- `GoToFrameNumber._windows` stays a dict keyed `'parent'`, `'main'`.
- The frame range is capped at 1 to 9999 (`FRAME_MIN`, `FRAME_MAX`) for now,
  and the slider starts on frame 1 (`FRAME_START`).
