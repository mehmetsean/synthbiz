# Duet notes

One line per judgment call made during the December 2026 review.

- 2026-12-09: No CONTRIBUTING.md added. tests/test_license.py checks that the file does not exist, and the README says outside code contributions are not accepted.
- 2026-12-09: LICENSE, SECURITY.md and the CI badge already exist, so they were left as they are.
- 2026-12-09: anomalies.py line 198 (fall back to business_days when no work day is found) can never change the result, since it looks at the same span again. It is the one uncovered line left and was not touched.
- 2026-12-09: The Dependabot branches for codeql-action 4.39.4 and 4.39.5 have no PR and are already covered by main; left alone.
- 2026-12-09: hypothesis, pyyaml and pyarrow were not installed on the review machine, so the tests that need them ran only in CI.
- 2026-12-09: README check. Every command was run in order in an empty folder with `python -m synthbiz` in place of the installed `synthbiz` script (`pip install -e .` was not run; the `synthbiz` entry point in pyproject.toml was read instead). Only the budget example failed: it wrote to `data/`, which the quickstart had already filled, so `generate` stopped. It now writes to `data/budget/`, which stays inside the ignored `data/` folder.
- 2026-12-09: Speed work went to `synthbiz check` reading CSV files, the slowest real path found (0.39 s of check on a 36 month large folder, against 0.29 s for generate). The project generator at 5000 tasks takes about 0.04 s; its slow tests are slow because of the test helpers, not the code.
- 2026-12-09: pyarrow is not installed on the review machine and was not installed, so the parquet reader was not changed and the 3 parquet read tests ran only in CI.
- 2026-12-09: No CHANGELOG line for the speed change, to keep clear of the open PR #36 that also edits CHANGELOG.md.
