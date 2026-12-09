# Duet notes

One line per judgment call made during the December 2026 review.

- 2026-12-09: README check. Every command was run in order in an empty folder with `python -m synthbiz` in place of the installed `synthbiz` script (`pip install -e .` was not run; the `synthbiz` entry point in pyproject.toml was read instead). Only the budget example failed: it wrote to `data/`, which the quickstart had already filled, so `generate` stopped. It now writes to `data/budget/`, which stays inside the ignored `data/` folder.
