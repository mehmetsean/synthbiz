import re
import shutil
import subprocess
import tomllib
from pathlib import Path

import pytest
from benchmarks import bench

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "README.md").read_text("utf-8")
BENCH = (ROOT / "docs" / "benchmark.md").read_text("utf-8")


def opening() -> str:
    head = README.split("Seeded synthetic finance data", 1)[0]
    assert "**Problem.**" in head
    return head


def part(name: str) -> str:
    text = opening().split(f"**{name}.**", 1)[1]
    return text.split("**", 1)[0]


def block() -> str:
    text = README.split("<!-- numbers:start -->", 1)[1]
    return text.split("<!-- numbers:end -->", 1)[0]


def section(title: str) -> dict[str, str]:
    text = block().split(f"\n{title}\n\n", 1)[1].split("\n\n", 1)[0]
    rows = {}
    for line in text.splitlines():
        key, value = line.removeprefix("- ").split(": ", 1)
        rows[key] = value
    assert rows
    return rows


def bench_row(size: str, months: str) -> dict[str, str]:
    results = BENCH.split("\n## Results\n", 1)[1]
    lines = [x for x in results.splitlines() if x.startswith("| ")]
    header = [c.strip() for c in lines[0].strip("|").split("|")]
    for line in lines[1:]:
        cells = [c.strip() for c in line.strip("|").split("|")]
        row = dict(zip(header, cells, strict=True))
        if row["size"] == size and row["months"] == months:
            return row
    raise AssertionError(f"no benchmark row for {size} {months}")


def test_opening_has_three_parts_in_order() -> None:
    text = opening()
    a = text.find("**Problem.**")
    b = text.find("**What was measured.**")
    c = text.find("**Result.**")
    assert text.find("[![ci]") < a < b < c


def test_measured_run_matches_block() -> None:
    first = block().strip().splitlines()[0]
    assert first == "Example: seed 42, 12 months, size small, anomaly rate 0.02."
    assert "(seed 42, 12 months, size small, anomaly rate 0.02)" in part(
        "What was measured"
    )


def test_result_rows_and_tables_match_block() -> None:
    rows = section("Rows per table:")
    tables = [k for k in rows if k != "labels"]
    total = re.search(r"\nTotal rows: (\d+) \(not counting labels\)\n", block())
    assert total is not None
    assert int(total.group(1)) == sum(int(rows[k]) for k in tables)
    assert f"has {total.group(1)} rows in {len(tables)} tables," in part("Result")


def test_result_labels_and_background_match_block() -> None:
    planted = re.search(r"\nPlanted anomalies: (\d+)\n", block())
    assert planted is not None
    assert planted.group(1) == section("Rows per table:")["labels"]
    kinds = section(f"Planted anomalies: {planted.group(1)}")
    assert sum(int(v) for v in kinds.values()) == int(planted.group(1))
    bg = section("Background rows (legitimate, not labeled):")
    count = sum(int(v) for v in bg.values())
    assert count > 0
    text = f"{planted.group(1)} planted and labeled anomalies and {count} legitimate"
    assert text in part("Result")


def test_result_checks_match_block() -> None:
    checks = section("Checks:")
    assert set(checks.values()) == {"PASS"}
    assert f"All {len(checks)} checks in the numbers block pass," in part("Result")


def test_result_timing_matches_benchmark() -> None:
    row = bench_row("large", "36")
    result = part("Result")
    assert "In the timing run recorded in docs/benchmark.md," in result
    assert f"36 months ({row['rows']} rows) the new" in result
    old = row["check s (reference)"]
    new = row["check s (new)"]
    assert f"took {new} s against {old} s for the old code" in result
    assert float(new) < float(old)


def test_result_pass_counts_match_benchmark() -> None:
    row = bench_row("large", "36")
    unlinked = row["unlinked pass"].split("/")
    synth = row["synthbiz pass"].split("/")
    text = (
        f"{unlinked[0]} of {unlinked[1]} rules pass, "
        f"against {synth[0]} of {synth[1]} on synthbiz data"
    )
    assert text in part("Result")
    checks = section("Checks:")
    assert len(checks) == int(synth[1]) + 1
    assert "manifest" in checks
    note = f"(the benchmark runs {synth[1]} rules; the manifest check is not one"
    assert note in part("Result")


@pytest.mark.parametrize("size", bench.SIZES)
@pytest.mark.parametrize("months", bench.MONTHS)
def test_benchmark_table_counts_rebuild(size: str, months: int) -> None:
    row = bench_row(size, str(months))
    fresh = bench.pass_counts(size, months)
    assert row["rows"] == str(fresh["rows"])
    assert row["synthbiz pass"] == (
        f"{fresh['synthbiz_pass']}/{fresh['synthbiz_rules']}"
    )
    assert row["unlinked pass"] == (
        f"{fresh['unlinked_pass']}/{fresh['unlinked_rules']}"
    )


def test_measured_names_files_that_exist() -> None:
    text = part("What was measured")
    for name in ("examples/seed42-3m", "benchmarks/bench.py"):
        assert name in text
        assert (ROOT / name).exists(), name
    assert "byte for byte" in text
    test = (ROOT / "tests" / "test_examples.py").read_text("utf-8")
    assert "read_bytes() == (EXAMPLE / name).read_bytes()" in test
    assert "matches the committed files byte for byte." in part("Result")
    assert "unlinked baseline in docs/benchmark.md" in part("Problem")
    assert "2. Unlinked rows." in BENCH
    assert "examples/seed42-3m again (seed 42, 3 months, size small, " in text
    assert '"--anomaly-rate", "0.04"' in test
    assert '["generate", "--seed", "42", "--months", "3", "--size", "small"]' in test
    assert "on one machine." in text
    assert "--repeat 7` on one machine, with" in BENCH


def test_performance_section_matches_benchmark() -> None:
    row = bench_row("large", "36")
    perf = README.split("\n## Performance\n", 1)[1].split("\n## ", 1)[0]
    new = row["check s (new)"]
    old = row["check s (reference)"]
    assert f"check took {new} s against {old} s for the old code." in perf
    assert "one machine, and timings vary" in perf


def test_benchmark_prose_matches_its_table() -> None:
    row = bench_row("large", "36")
    new = row["check s (new)"]
    old = row["check s (reference)"]
    assert f"new check took {new} s against {old} s for the reference" in BENCH


def test_benchmark_names_a_released_version() -> None:
    match = re.search(r"code of release (\d+\.\d+\.\d+) \(commit ([0-9a-f]{7})", BENCH)
    assert match is not None
    version, commit = match.groups()
    log = (ROOT / "CHANGELOG.md").read_text("utf-8")
    assert re.search(rf"\n## {re.escape(version)} - \d{{4}}-\d{{2}}-\d{{2}}\n", log)
    assert f"'v{version}^{{commit}}'" in BENCH
    meta = tomllib.loads((ROOT / "pyproject.toml").read_text("utf-8"))
    assert meta["project"]["version"] == version
    git = shutil.which("git")
    if git is None:
        pytest.skip("git not found")
    out = subprocess.run(
        [git, "-C", str(ROOT), "rev-parse", "--short", f"v{version}^{{commit}}"],
        capture_output=True,
        text=True,
        check=False,
    )
    if out.returncode != 0:
        pytest.skip(f"tag v{version} not in this clone")
    assert out.stdout.strip() == commit


def test_adr_0011_matches_benchmark() -> None:
    adr = ROOT / "docs" / "adr" / "0011-single-pass-month-end-balances.md"
    text = adr.read_text("utf-8")
    short = bench_row("large", "12")
    long = bench_row("large", "36")
    a = short["check s (reference)"]
    b = long["check s (reference)"]
    times = round(float(b) / float(a))
    rows = round(int(long["rows"]) / int(short["rows"]), 1)
    line = (
        f"size large took {a} s at 12 months and {b} s at 36 months, "
        f"about {times} times longer for {rows} times the rows."
    )
    assert line in text
