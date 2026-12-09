# synthbiz in two minutes

## What it is

synthbiz is a Python command line tool that writes synthetic finance data for one made-up small manufacturer: a chart of accounts, journal lines, AP and AR invoices, payments, receipts, bank lines and reconciling items. The tables link to each other and tie out, and a set of known problems (anomalies) is planted and listed in labels.csv. Two more commands write synthetic workforce tables and synthetic project schedules (Microsoft Project XML).

## Why it matters

People who test finance pipelines, reconciliations or anomaly tools need ledger data that balances, links across tables and has known problem rows. Real books cannot be shared, and random rows from a quick script do not tie out. synthbiz gives the same bytes for the same seed, so a test can depend on it.

## What is in it

- `synthbiz generate`: the finance tables, CSV or Parquet, with planted and labeled anomalies and unlabeled normal background rows.
- `synthbiz check`: tie-out rules (balanced entries, subledger to control accounts, bank to GL cash, links, dates, budget, manifest hashes) with input limits for folders from other people.
- `synthbiz workforce` and `synthbiz project`: staff and shift tables, and a project plan with ranges and risks.
- A browser demo in site/ that runs the same code with Pyodide.
- docs/spec.md, 19 ADRs in docs/adr/ and a timing benchmark in docs/benchmark.md.

## How to run it

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -e .
    synthbiz generate --seed 42 --months 12 --size small --anomaly-rate 0.02 --out data/
    synthbiz check data/

Tests: `pip install -e ".[dev]"`, then `pytest`.

## What was checked

- CI runs ruff, mypy in strict mode, pytest and `scripts/reproduce_readme.py --check` on Python 3.11, 3.12, 3.13 and 3.14. The last run on main (Python 3.12 job) passed 671 tests with 13 skipped, at 99 percent line coverage (the gate is 90).
- A test rebuilds the committed 3 month sample in examples/seed42-3m and compares every file byte for byte.
- `scripts/reproduce_readme.py --check` rebuilds every number in the README block and fails if one changed.
- CodeQL runs on main and on pull requests.

## Limits

- All data is synthetic. Names are built from word lists, so a match with a real business or person is by chance.
- The project files have not been opened in Microsoft Project.
- The timing numbers in docs/benchmark.md come from one run on one machine.
- One fictional company type (a small manufacturer); no other industries.
