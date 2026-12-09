"""Time `synthbiz check` on a folder written by `synthbiz generate`.

Run from the repo root: python benchmarks/check_cli.py [--repeat N]
"""

import argparse
import contextlib
import io
import statistics
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from synthbiz.cli import main  # noqa: E402


def run(args: list[str]) -> None:
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            main(args)
        except SystemExit:
            pass


def once() -> float:
    with tempfile.TemporaryDirectory() as tmp:
        out = str(Path(tmp) / "data")
        run(
            ["generate", "--seed", "42", "--months", "36", "--size", "large"]
            + ["--out", out]
        )
        start = time.perf_counter()
        run(["check", out])
        return time.perf_counter() - start


def main_bench() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--repeat", type=int, default=5)
    a = p.parse_args()
    times = [once() for _ in range(a.repeat)]
    median = statistics.median(times)
    print(f"check, seed 42, 36 months, size large: median {median:.4f} s")


if __name__ == "__main__":
    main_bench()
