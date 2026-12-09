# Performance

## synthbiz check on a large folder

What was measured: the `synthbiz check` command on a folder written by `synthbiz generate --seed 42 --months 36 --size large`. Only the check step is timed, not the generate step.

Machine: a 4 core Intel Xeon cloud VM at 2.30GHz, Linux, Python 3.13.

Command, from the repo root:

    python benchmarks/check_cli.py --repeat 5

It prints the median of 5 runs.

| Code | Median of 5 runs |
| --- | --- |
| Before (main at a8b3405) | 0.394 s |
| After | 0.277 s |

Where the time went: a profile showed that about 80 percent of `check` was spent reading the CSV files, and most of that was the per cell value check. It looked up the column type for every cell, called the check even for text columns that need no check, and looked up the regular expression for every integer and date cell.

The change: the column types are looked up once per file, only integer and date columns are checked, and the two regular expressions are compiled once. The error messages and the order in which bad values are reported stay the same.

These numbers are from one machine on one day. Other machines will give other numbers.
