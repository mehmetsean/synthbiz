import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

from synthbiz.cli import main
from synthbiz.generate import FIRST_START, LAST_END, SIZES, Params, generate

LOW_MSG = "start_date must be on or after 0002-01-01"
HIGH_MSG = (
    "start_date plus months must end on or before 9998-09-30, "
    "use an earlier start date or fewer months"
)


def test_limit_constants() -> None:
    assert FIRST_START == date(2, 1, 1)
    assert LAST_END == date(9998, 9, 30)


@pytest.mark.parametrize("budget", [False, True])
def test_first_start_passes(budget: bool) -> None:
    ds = generate(
        Params(start_date=date(2, 1, 1), months=2, budget_and_cash_flow=budget)
    )
    dates = [r["posting_date"] for r in ds.tables["journal_lines"]]
    assert len(dates) > 0
    assert min(dates) >= "0002-01-01"


def test_one_day_before_first_start_fails() -> None:
    with pytest.raises(ValueError, match=re.escape(LOW_MSG)):
        generate(Params(start_date=date(1, 12, 31), months=1))


@pytest.mark.parametrize(
    ("start", "months"),
    [(date(9998, 9, 30), 1), (date(9998, 7, 1), 3), (date(9997, 10, 1), 12)],
)
def test_last_end_passes(start: date, months: int) -> None:
    ds = generate(Params(start_date=start, months=months, budget_and_cash_flow=True))
    dates = [r["posting_date"] for r in ds.tables["journal_lines"]]
    assert len(dates) > 0
    assert max(dates) <= "9998-09-30"


@pytest.mark.parametrize(
    ("start", "months"),
    [
        (date(9998, 10, 1), 1),
        (date(9998, 7, 1), 4),
        (date(9999, 12, 31), 1),
        (date.max, 12),
    ],
)
def test_past_last_end_fails(start: date, months: int) -> None:
    with pytest.raises(ValueError, match=re.escape(HIGH_MSG)):
        generate(Params(start_date=start, months=months))


def test_date_min_fails() -> None:
    with pytest.raises(ValueError, match=re.escape(LOW_MSG)):
        generate(Params(start_date=date.min, months=1))


@settings(max_examples=15, deadline=None)
@given(
    seed=st.integers(0, 10_000),
    offset=st.integers(0, 91),
    size=st.sampled_from(sorted(SIZES)),
    background=st.booleans(),
    budget=st.booleans(),
)
def test_any_start_in_last_quarter_passes(
    seed: int, offset: int, size: str, background: bool, budget: bool
) -> None:
    start = LAST_END - timedelta(days=offset)
    params = Params(
        seed=seed,
        months=1,
        size=size,
        anomaly_rate=1.0,
        start_date=start,
        background=background,
        budget_and_cash_flow=budget,
    )
    try:
        generate(params)
    except ValueError as e:
        assert str(e).startswith("no business day between")


@pytest.mark.parametrize(
    ("start", "message"),
    [("9999-12-31", HIGH_MSG), ("9998-10-01", HIGH_MSG), ("0001-12-31", LOW_MSG)],
)
def test_cli_date_limit_is_clean(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    start: str,
    message: str,
) -> None:
    out = tmp_path / "x"
    args = ["generate", "--months", "1", "--start-date", start, "--out", str(out)]
    assert main(args) == 1
    cap = capsys.readouterr()
    assert cap.out + cap.err == f"Error: {message}\n"
    assert not out.exists()


def test_cli_last_valid_start_passes(tmp_path: Path) -> None:
    out = tmp_path / "x"
    args = ["generate", "--months", "1", "--start-date", "9998-09-30"]
    assert main([*args, "--out", str(out)]) == 0
    assert (out / "manifest.json").is_file()
