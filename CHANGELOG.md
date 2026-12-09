# Changelog

All notable changes are listed here. The format follows Keep a Changelog.

## Unreleased

### Fixed

- `check` no longer reads a manifest.json over 1,000,000 bytes into memory, and hashes files in 1 MB blocks instead of reading each whole file. `workforce --force` and `project --force` treat such a manifest.json as another kind.

### Changed

- README opens with the problem, what was measured and the result. tests/test_readme_opening.py ties each number there to the numbers block or docs/benchmark.md.
- The results table in docs/benchmark.md is rerun on the code of 0.4.1. The earlier table was from before background rows were added.

## 0.4.1 - 2026-12-05

### Fixed

- `generate` checks the start date and months before it builds anything. The start date must be 0002-01-01 or later and the last month must end on or before 9998-10-31. A date outside these limits, such as `--start-date 9999-12-31`, used to stop deep inside the build with Python's own year out of range message. It now stops first with a message that names the limit, and exits with 1.

## 0.4.0 - 2026-11-27

### Added

- Project schedules: `synthbiz project` writes project.xml (Microsoft Project XML), ranges.csv, risks.csv and a manifest, from `--seed`, `--tasks` and `--start-date`. The plan has summary tasks, milestones, FS, SS, FF and SF links with lags, one calendar with US federal holidays and costs. A lead is never longer than the predecessor's duration, and a link from a milestone has no lead. A correlation group name is on at least two rows. The file holds no resources or assignments. Synthetic data. The file has not been opened in Microsoft Project. See docs/adr/0019-project-schedules.md.
- `names.phase_name` and `names.task_name`.

### Changed

- `workforce --force` shares the manifest guard with `project --force`.
- manifest.json and README.txt in generated folders name version 0.4.0. The golden hashes in tests/test_io.py (journal_lines.csv and bank_transactions.csv) and tests/test_workforce.py (the four workforce tables) did not change.

### Fixed

- With `--force`, `generate` and `workforce` refuse a known output name that is not a regular file or a link before they change anything.
- An empty `--out` value and an empty `check` folder are refused. scripts/make_badges.py refuses an empty output folder.
- A deeply nested manifest.json or coverage file gives a clean refusal.
- Text files written by synthbiz use LF line ends.
- The messages that `generate`, `workforce`, `project` and `check` print show control characters, and characters that the output encoding cannot show, as escapes. A path outside ASCII no longer ends in a traceback on an ASCII output. Argument errors and `--help` text come from Python's argparse, and this change does not apply to them.
- If standard output is closed or cannot be written, these four commands print nothing more and keep their exit code.

## 0.3.0 - 2026-11-24

### Added

- Workforce tables for shift scheduling: `synthbiz workforce` writes staff.csv, shifts.csv, demand.csv and availability.csv with a manifest, from `--seed`, `--staff` and `--days`. See docs/adr/0017-workforce-tables-separate-from-finance.md.
- `names.person_names`.
- Option `--budget-and-cash-flow` (`Params.budget_and_cash_flow`): a `budget_lines` table with planted variances listed in labels.csv, new chart rows with roles for fixed assets, depreciation, a loan and owner contributions, and entries for equipment purchases, depreciation, loan draw and repayment and an owner contribution, with same day bank lines. A new check rule `budget_ties_to_journal` runs when the table is present. Off by default, so existing output is unchanged. See docs/adr/0018-budget-and-cash-flow-option.md.

## 0.2.0 - 2026-11-17

### Added

- Background rows: legitimate unlabeled activity of eight kinds (weekend and holiday system batches, recurring system entries, close window accruals, a quarter end weekend close, a round rent accrual, a round retainer invoice, weekly fixed freight invoices and rare posters). On by default, `--no-background` and `Params(background=False)` turn it off. See docs/adr/0016-unlabeled-background-rows.md.
- New labeled anomaly type typo_duplicate_payment, after near_duplicate_payment in the rotation. There are ten types now.
- manifest.json has `parameters.background`, `background_counts` and `approval_limit_cents`.
- `Dataset.background` and `Builder.mark_background`.
- scripts/make_badges.py writes coverage.svg and tests.svg from pytest output, using only the standard library. The Pages build runs the tests and publishes both files under badges/. The README shows them. No outside badge service is used.
- Tests for the badge script, including contrast ratios and a property test that random coverage values from 0 to 100 and test counts give a valid SVG.
- The Pages build also runs on pull requests, without deploying.
- A browser test of the Generate button, and a CI job that runs it in Chromium. It is not part of the required ci check.
- synthbiz.schema.money_columns(table) returns the money columns of a table.
- A new optional extra, browser, installs Playwright for that test. Runtime dependencies are still empty.
- A test that the zip download keeps raw cents.

### Changed

- The dates rule allows a previous-period line posted on or before the 3rd business day of its month (the close window). ADR 15.
- out_of_period_entry is never planted inside the close window.
- Default output changes because background rows are on and the new type is in the rotation. The example in examples/seed42-3m, the README numbers and the golden checksums are regenerated. With `--no-background`, the journal and bank files match 0.1.2 byte for byte only when at most two anomalies are planted. tests/test_io.py checks golden checksums for seed 42 with 3 months, with and without background.
- Demo previews show money columns as US dollars, for example $12,345.67, right-aligned. The zip download keeps raw cents.
- Demo preview tables show a hint when a table is wider than its box. Long text cells wrap. Cells longer than 60 characters, such as anomaly details, are hidden behind a toggle that works with the keyboard (tests/test_browser.py).
- The demo page links to the source code once, in the header.

## 0.1.2 - 2026-11-17

### Changed

- Integer columns accept only an optional minus sign and 1 to 18 ASCII digits. Forms such as " 5", "1_000" and "+5" are reported as not a valid integer.
- generate refuses a run longer than 1200 months.
- check and the readers accept only YYYY-MM-DD dates. Other forms such as 20240131 are reported as not a valid date.
- check no longer rescans every row for each month end. Balances are summed by month end in one pass. generate uses the same code, and its output files are unchanged. A test compares them byte for byte.
- LICENSE now says that commercial use needs a paid license and how to buy one.
- Demo page redesign: design tokens, light and dark themes, a responsive form and a header with the source link.

### Fixed

- A Parquet file whose metadata declares more than 3,000,000 rows is refused before it is read. A CSV file is stopped once it passes 3,000,000 rows. A folder with more than 5,000,000 rows in total is stopped too.
- check stops with a one-line error for a date span above 1200 months or for more than 200,000 reconciling items, instead of building the full list.

### Added

- benchmarks/bench.py and docs/benchmark.md: timings of check against the old code, and of generate against a simple random-row generator. The script asserts that the new check gives the same results as the old code, and CI runs that assertion.
- Tests that compare the new check with the old code on random and altered data.
- Demo summary row with total rows, tables, planted anomalies and checks passed.
- Demo bar chart of planted anomalies by type, with the same numbers in a text table.
- Demo check results show [PASS] and [FAIL] marks, so they do not rely on color alone.

## 0.1.1 - 2026-11-17

### Changed

- License changed to all rights reserved.
- CONTRIBUTING.md removed. Outside code contributions are not accepted.
- README.txt in every generated folder now carries the copyright and license notice.

### Fixed

- `synthbiz check` no longer crashes on a bad table file or labels.csv. For wrong or reordered columns, a wrong field count, a blank row, a value that is not an integer or a date, a file that is not UTF-8 or not valid CSV, a Parquet file with bad values, or an unreadable CSV or Parquet file, it prints one line naming the file and the problem, and exits with 1. A UTF-8 BOM is accepted.
- `synthbiz check` now prints "SKIP labels" when labels.csv is missing, and the last line says how many checks were skipped. Without labels.csv the dates check reports planted out-of-period entries as FAIL, because it cannot tell them from real errors. Remove manifest.json too, or the manifest check fails.
- The spec no longer says all Pyodide files have an integrity hash. Only the pyodide.js script tag does, as docs/adr/0009 says.
- The Pages workflow file did not parse, so the demo page never deployed. A test now loads every workflow file.

### Added

- The CodeQL workflow can be started by hand.
- THIRD_PARTY_NOTICES.md lists the third-party parts and their licenses.
- docs/adr/0010 records the license change. Release 0.1.0 keeps the license it was released with.

## 0.1.0 - 2026-11-17

First release.

### Added

- `synthbiz generate` writes ten linked finance tables for one fictional small manufacturer, with a seed, months, size and anomaly rate.
- Labeled anomalies in labels.csv: duplicate and near-duplicate payments, split invoices, round amounts, weekend and holiday postings, unusual user, missing approval and out-of-period entries.
- `synthbiz check` runs balanced_entries, ap_ar_subledger_ties, bank_ties_to_gl_cash, links, dates and manifest checks.
- CSV output, with Parquet as an optional extra.
- schema.json, data_dictionary.md, README.txt and manifest.json in every output folder.
- Same seed and version give byte-identical files.
- A browser demo in `site/` that runs with Pyodide, and `synthbiz.demo` as its Python entry point.
- A committed sample in `examples/seed42-3m`.
- `scripts/reproduce_readme.py` to rebuild the README numbers.
- Architecture decision records in `docs/adr/`.
