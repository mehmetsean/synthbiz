# Shared code proposal

Written 2026-12-09. This is a proposal only. No code was changed.

## What was read

17 repos: bridgeplan, arscore, rfi-analysis-system, synthbiz, cashplan13, schedrisk, pocketcore, finkit-pbip, tuzunko-site, mehmetsean.github.io, caglar-canta, sistem (newest main), and docparse-local, pbi-estate, cloudbaseline, pricewaterfall, stockopt (the open duet/v0.1 branch, since their code is there and not on main yet). Line numbers below are from those trees on 2026-12-09.

How:

- A small script parsed every Python file with `ast` and hashed each function body two ways: as written, and with all names renamed. Functions of 3 lines or more that matched in two or more repos were listed, then read by hand.
- Searches by idea, not by hash, for CSV formula guards, money text, rounding, atomic writes, file hashes, error message text, stdout handling, logging, config loading and date parsing.
- Workflow files were diffed. The `[tool.*]` parts of every pyproject.toml were compared.
- JS, CSS and shell files were compared line by line (non-blank lines, runs of 3 or more).

Most hash matches were tiny test helpers (a 3 line `read` of a CSV, a `test_version_flag`). Those are left out. Everything below was read by hand.

## What repeats where

| Piece | Where | How alike |
|---|---|---|
| CSV or sheet cell guard against formulas | bridgeplan `src/bridgeplan/outputs.py` 24, 104-126; cashplan13 `src/cashplan13/export.py` 81, 98-102; cloudbaseline `src/cloudbaseline/render.py` 31-44; docparse-local `src/docparse_local/output.py` 8-22; pbi-estate `src/pbi_estate/output.py` 13-35; pricewaterfall `src/pricewaterfall/io.py` 231-245; rfi-analysis-system `src/rfikit/report.py` 18-19, 36-57; schedrisk `src/schedrisk/report.py` 34, 110-119; stockopt `src/stockopt/io.py` 36-45, 266-271 | Same idea in 9 repos, different rules. See the list under the table. |
| Pyodide site build helpers | cashplan13 `scripts/build_site.py` 69-212; schedrisk `scripts/build_site.py` 94-325 | 9 functions match exactly or after renaming: `redirect_request`, `read_capped`, `download`, `is_link`, `refuse_link`, `write_cache`, `clear`, `set_modes`, `default_cache`. 189 of 255 lines (cashplan13) match lines in schedrisk's 386. The tests `tests/test_build_site.py` share 221 lines (348 and 651 lines long). |
| Pyodide version pin | cashplan13 `scripts/build_site.py` 20-33; schedrisk `scripts/build_site.py` 21-46; rfi-analysis-system `scripts/build_site.py` 14-27; synthbiz `site/app.js` 3; finkit-pbip `src/finkit/sitelocal.py` 8 | 314.0.8 in the first four, 0.29.5 in finkit-pbip. cashplan13 pins file hashes as sha384 SRI strings, schedrisk pins the same files as sha256 hex, rfi pins a tarball sha256. |
| Text shown in error messages (cut to 80, escape hidden characters) | bridgeplan `src/bridgeplan/safe_text.py` 9-20; cashplan13 `src/cashplan13/show.py` 4-18; schedrisk `src/schedrisk/errors.py` 18-20; finkit-pbip `src/finkit/readfile.py` 14-28 and `src/finkit/compare.py` 47-48; arscore `src/arscore/files.py` 20-24 | Same goal in 5 repos. All cut at 80 characters. Escaping differs: `ascii()`, `\uXXXX` for hidden Unicode classes, `\uXXXX` for anything outside printable ASCII, or `isprintable()`. cashplan13 adds quotes, the others do not. |
| Atomic file write (temp file, then `os.replace`) | arscore `src/arscore/files.py` 103-124, 158-166; rfi-analysis-system `src/rfikit/io.py` 259-278 and `src/rfikit/synth/files.py` 201-213; schedrisk `src/schedrisk/output.py` 92-114; cashplan13 and schedrisk `scripts/build_site.py` (`write_cache`); tuzunko-site `scripts/build.py` 775-790; bridgeplan `src/bridgeplan/cache.py` 76-113; mehmetsean.github.io `scripts/golden_pages.py` 57-61 | Same pattern in 7 repos. File mode, fsync, link checks and error type differ in each. |
| Cents to money text | cloudbaseline `src/cloudbaseline/render.py` 25-28; finkit-pbip `src/finkit/sitefmt.py` 29-38; docparse-local `src/docparse_local/synth.py` 23-26; pricewaterfall `src/pricewaterfall/svg.py` 4-6; schedrisk `src/schedrisk/runfiles.py` 86-87 | 5 repos. Output differs: "USD 1,234.56", "1,234.56", "1234.56". pricewaterfall goes through a float. |
| Rounding to whole cents | cloudbaseline `src/cloudbaseline/core.py` 95-97 (half even); schedrisk `src/schedrisk/values.py` 108-117 and `src/schedrisk/runfiles.py` 83 (half up) | Different rounding rules. |
| sha256 of a file | cloudbaseline `src/cloudbaseline/inputs.py` 56-61; stockopt `src/stockopt/io.py` 28-33; pricewaterfall `src/pricewaterfall/io.py` 36-41; bridgeplan `src/bridgeplan/fetch.py` 319-329; synthbiz `src/synthbiz/io.py` 188-189 | cloudbaseline and stockopt match after renaming. pricewaterfall only differs in chunk size. |
| Print to stdout without crashing on a closed pipe | rfi-analysis-system `src/rfikit/cli.py` 66-82; cashplan13 `src/cashplan13/cli.py` 92-109; synthbiz `src/synthbiz/cli.py` 19-26; schedrisk `src/schedrisk/cli.py` 51-62 | Same goal in 4 repos, 4 different ways. |
| `ValidationError` holding a list of errors | pricewaterfall `src/pricewaterfall/io.py` 30-33; stockopt `src/stockopt/io.py` 22-25 | Same class, joins with "; " in one and a newline in the other. |
| Color contrast helper in tests | tuzunko-site `tests/test_styles.py` 32-44; mehmetsean.github.io `tests/test_tokens.py` 23-32; synthbiz `tests/test_badges.py` 38-46 | Same formula in 3 repos. The sRGB cut point is 0.04045 in tuzunko-site and 0.03928 in the other two. |
| CI for the v0.1 repos | `.github/workflows/ci.yml` in cloudbaseline (1-24), docparse-local (1-33), pbi-estate (1-17), pricewaterfall (1-29), stockopt (1-24) | Same skeleton: checkout v4, setup-python v5, Python 3.12, pip install, pytest -q. Some add ruff, a demo run or a concurrency group. Actions are pinned by tag, not by commit. |
| Lint, type and test steps | `.github/workflows/ci.yml` in bridgeplan (38-42), cashplan13 (38-44), finkit-pbip (29-33), rfi-analysis-system (26-30), schedrisk (37-45), synthbiz (26-30); arscore runs the same through its Makefile (17-28) | `ruff check .`, `ruff format --check .`, `mypy --strict ...`, `pytest`. Install steps differ (constraints file, hashed requirements, uv). |
| CodeQL workflow | `.github/workflows/codeql.yml` 1-30 in bridgeplan, rfi-analysis-system, synthbiz | Identical except lines 27 and 30: three different codeql-action pins (4.39.3, 4.39.4, 4.39.5). |
| Pages deploy | `.github/workflows/pages.yml` in rfi-analysis-system and synthbiz | 43 of 45 and 51 lines match. The build steps differ, the deploy job is the same. |
| Ruff settings | pyproject.toml in arscore, bridgeplan, cashplan13, rfi-analysis-system, schedrisk | Identical `[tool.ruff]` block. tuzunko-site differs only in `src`. finkit-pbip, synthbiz and mehmetsean.github.io use the same rule list with their own per-file ignores. pricewaterfall (line length 140) and stockopt (120) differ. cloudbaseline, docparse-local and pbi-estate have none. |
| Dev tool versions | pyproject.toml dev extras | arscore, schedrisk and tuzunko-site pin ruff 0.17.6 and mypy 2.4.1 exactly. The others use ranges or no version. |
| Site CSS and small JS helpers | `site/style.css` in bridgeplan, cashplan13, rfi-analysis-system, schedrisk, synthbiz; `function el(...)` in `site/app.js` of bridgeplan, cashplan13, schedrisk, synthbiz and `site/common.js` of rfi-analysis-system; `static/tokens.css` in mehmetsean.github.io and tuzunko-site | style.css: 127 to 189 matching lines per pair. `makeTable` exists in 4 repos with 4 different argument lists. tokens.css is the same 39 lines in both sites. |
| synthbiz as a dependency | pyproject.toml of cashplan13 and schedrisk (commit 029eedef) and finkit-pbip (commit 5ce1ee1e); schedrisk `.github/workflows/ci.yml` 38 | Already shared by pinned git commit. Two different commits are in use. |

CSV guard rules today:

- Leading characters caught: all 9 catch `= + - @`. cashplan13, rfi-analysis-system and schedrisk also catch the full-width forms. bridgeplan, cloudbaseline, docparse-local, pbi-estate, pricewaterfall, rfi-analysis-system and stockopt also catch tab and carriage return.
- Leading spaces: bridgeplan, rfi-analysis-system and schedrisk look past them. The others only look at the first character.
- Numbers: cloudbaseline and pbi-estate turn every value into text first, so a negative number gets an apostrophe. pricewaterfall leaves whole numbers like "-5" alone. bridgeplan keeps numbers as numbers.
- schedrisk guards each part of a semicolon list. cashplan13 drops non-printable characters first. stockopt can also undo the guard when it reads its own files back.

## Worth sharing

1. **CSV cell guard.** It is a safety rule, it is in 9 repos, and the gaps differ by repo (full-width signs, leading spaces, tab). One tested function with the union of the rules would close the gaps everywhere. The catch: it changes output bytes in some repos, so each move needs its expected files and golden hashes updated in the same PR.
2. **Pyodide build helpers.** The largest exact copy found (cashplan13 and schedrisk). One copy of the download, cache and pin code, and one pin table for Pyodide 314.0.8 in one hash format, would keep four repos on the same version. These are build scripts, so they would be used at build time only, not inside the browser.
3. **CI for the v0.1 repos.** One reusable workflow (inputs: Python version, install extra, run ruff or not, demo command) would replace five near-same files and move them to commit-pinned actions like the older repos.
4. **CodeQL workflow.** Three identical files that only drift in the pin. A reusable workflow keeps one pin.

## Maybe later

- **Atomic write.** The core (temp file in the same folder, write, `os.replace`, remove on error) is the same, but each repo wraps it in its own error type and message, and those messages are checked by tests. Share only the core, and only after the steps above work.
- **Error message text (`shown`).** Same goal, but each repo's tests check exact error text, including the quotes. Sharing it would change messages in 5 repos for little gain.
- **Lint, type and test steps.** The commands are the same, but the install step is different on purpose (hashed requirements in schedrisk, constraints in bridgeplan and cashplan13, uv in finkit-pbip). A reusable workflow would need an input for each. Not worth it yet.

## Not worth sharing

- **Money text and rounding.** 3 to 10 lines each, the output format differs on purpose per report, and the rounding rule differs on purpose (half even in cloudbaseline, half up in schedrisk). One note: schedrisk `runfiles.py` 86-87 gives wrong text for negative cents, but `values.py` 115-116 only lets 0 or more through.
- **sha256 of a file.** About 6 lines. Python 3.11 has `hashlib.file_digest`, and every repo here asks for 3.11 or newer except pbi-estate (3.10). Using that is simpler than a shared helper.
- **Stdout on a closed pipe, `ValidationError`, the contrast helper, date parsing.** Small, and each one fits its own CLI or test.
- **Ruff settings.** Ruff's `extend` setting reads a local file, so it cannot pull settings from another repo. Keep copying the block. Aligning the exact ruff and mypy versions in the dev extras is a cheaper win.
- **Site CSS and JS.** Each demo page has its own layout and the `makeTable` helpers take different arguments. tokens.css being the same in the two personal sites looks deliberate (one look for both).
- **CLI scaffolding, logging, config loading.** No real repeat. Each CLI is its own argparse setup. Only arscore uses `logging`. No repo loads a config file the same way.

No repeats were found with pocketcore (Rust), caglar-canta (Godot) or sistem (notes and setup files, no Python).

## Suggested home

- **Python helpers:** a small new public repo, for example `tuzunko-common`, holding a package with the CSV guard first and the Pyodide build helpers second. Repos install it by pinned git commit, the same way cashplan13, schedrisk and finkit-pbip install synthbiz today. Public, so private repos can install it in CI without a token.
- **Reusable workflows:** `.github/workflows/` in that same public repo. A workflow in a public repo can be called from any repo.
- If a new repo is not wanted, the next best place is synthbiz, since it is public and already installed by pinned commit. The downside is that it mixes data generation with general helpers.

This proposal sits in synthbiz for that reason: it is the one repo the others already depend on. pocketcore was not picked because it is a Rust emulator, not a Python library.

## Step order

1. Mehmet decides on the home. Creating a new repo is his step.
2. Reusable CI workflow, then move the five v0.1 repos onto it once their v0.1 PRs are merged. No output changes, lowest risk.
3. Reusable CodeQL workflow for bridgeplan, rfi-analysis-system and synthbiz.
4. CSV guard: one function with tests that cover every case each repo tests today. Move one repo per PR, update expected files in the same PR, and note any output change in the CHANGELOG where the repo has one. Wait for bridgeplan's open PR `duet/fix-csv-invisible-lead`, which touches the same code.
5. Pyodide build helpers: cashplan13 and schedrisk first, rfi-analysis-system after, with one pin table.
6. Look again at atomic write after steps 4 and 5. Leave the rest as it is.

Each step is one small PR per repo, with CI green before the next repo moves.
