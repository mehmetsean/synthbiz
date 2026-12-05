import re
from datetime import date, timedelta
from pathlib import Path

import pytest
from hypothesis import given, settings
from hypothesis import strategies as st

import synthbiz.generate
from synthbiz.cli import main
from synthbiz.dates import next_business_day
from synthbiz.generate import (
    AP_PAY_SHIFT,
    AR_RECEIPT_SHIFT,
    LAST_END,
    SIZES,
    TERMS_DAYS,
    Dataset,
    Params,
    generate,
)
from synthbiz.schema import schema_dict

LOW_MSG = "start_date must be on or after 0002-01-01"
HIGH_MSG = (
    "start_date plus months must end on or before 9998-10-31, "
    "use an earlier start date or fewer months"
)


def _dates(ds: Dataset) -> list[str]:
    schema = schema_dict(with_optional=True)["tables"]
    found: list[str] = []
    for name, rows in ds.tables.items():
        cols = [c["name"] for c in schema[name]["columns"] if c["type"] == "date"]
        found += [r[c] for r in rows for c in cols if r[c]]
    assert len(found) > 0
    return found


def test_last_end_leaves_room_for_due_and_payment_dates() -> None:
    shift = max(AP_PAY_SHIFT[1], AR_RECEIPT_SHIFT[1])
    worst = LAST_END + timedelta(days=max(TERMS_DAYS) + shift)
    assert worst == date(9998, 12, 25)
    assert next_business_day(worst) == date(9998, 12, 28)


def test_first_unsafe_month_fails_without_the_check(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(synthbiz.generate, "_check_dates", lambda s, m: None)
    # text differs by Python version
    with pytest.raises(ValueError, match=r"\b10000\b"):
        generate(Params(start_date=date(9998, 11, 1), months=1))


@pytest.mark.parametrize("budget", [False, True])
def test_first_start_passes(budget: bool) -> None:
    ds = generate(
        Params(start_date=date(2, 1, 1), months=2, budget_and_cash_flow=budget)
    )
    assert min(_dates(ds)) >= "0002-01-01"


def test_one_day_before_first_start_fails() -> None:
    with pytest.raises(ValueError, match=re.escape(LOW_MSG)):
        generate(Params(start_date=date(1, 12, 31), months=1))


@pytest.mark.parametrize(
    ("start", "months"),
    [(date(9998, 10, 30), 1), (date(9998, 8, 1), 3), (date(9997, 11, 1), 12)],
)
def test_last_end_passes(start: date, months: int) -> None:
    params = Params(
        start_date=start, months=months, anomaly_rate=1.0, budget_and_cash_flow=True
    )
    assert max(_dates(generate(params))) <= "9998-12-31"


def test_saturday_last_day_has_no_business_day() -> None:
    msg = "no business day between 9998-10-31 and 9998-10-31"
    with pytest.raises(ValueError, match=re.escape(msg)):
        generate(Params(start_date=date(9998, 10, 31), months=1))


@pytest.mark.parametrize(
    ("start", "months"),
    [
        (date(9998, 11, 1), 1),
        (date(9998, 8, 1), 4),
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
    start=st.dates(date(9998, 8, 1), date(9998, 10, 30)),
    size=st.sampled_from(sorted(SIZES)),
    background=st.booleans(),
    budget=st.booleans(),
)
def test_any_start_in_last_quarter_passes(
    seed: int, start: date, size: str, background: bool, budget: bool
) -> None:
    params = Params(
        seed=seed,
        months=LAST_END.month - start.month + 1,
        size=size,
        anomaly_rate=1.0,
        start_date=start,
        background=background,
        budget_and_cash_flow=budget,
    )
    assert max(_dates(generate(params))) <= "9998-12-31"


@pytest.mark.parametrize(
    ("start", "message"),
    [("9999-12-31", HIGH_MSG), ("9998-11-01", HIGH_MSG), ("0001-12-31", LOW_MSG)],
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
    args = ["generate", "--months", "1", "--start-date", "9998-10-30"]
    assert main([*args, "--out", str(out)]) == 0
    assert (out / "manifest.json").is_file()
