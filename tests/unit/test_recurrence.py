"""Unit tests for the pure recurrence module (Slice 1)."""

from __future__ import annotations

from datetime import date

from home.maintenance import recurrence


def test_horizon_is_end_of_next_calendar_year() -> None:
    """The horizon is December 31 of the next calendar year."""
    assert recurrence.horizon(date(2026, 8, 7)) == date(2027, 12, 31)


def test_monthly_clamps_to_month_end() -> None:
    """A month-end anchor clamps to shorter months (Jan 31 -> Feb 28)."""
    dates = recurrence.occurrence_dates(
        date(2026, 1, 31), recurrence.MONTHLY, None, date(2026, 1, 1), date(2026, 4, 30)
    )
    assert dates == [date(2026, 1, 31), date(2026, 2, 28), date(2026, 3, 31), date(2026, 4, 30)]


def test_annual_leap_day_clamps() -> None:
    """A Feb 29 anchor clamps to Feb 28 in non-leap years."""
    dates = recurrence.occurrence_dates(
        date(2024, 2, 29), recurrence.ANNUAL, None, date(2024, 1, 1), date(2027, 12, 31)
    )
    assert date(2024, 2, 29) in dates
    assert date(2025, 2, 28) in dates
    assert date(2026, 2, 28) in dates


def test_every_n_months() -> None:
    """A quarterly anchor yields four occurrences across the year."""
    dates = recurrence.occurrence_dates(
        date(2026, 3, 15), recurrence.EVERY_N_MONTHS, 3, date(2026, 1, 1), date(2026, 12, 31)
    )
    assert dates == [date(2026, 3, 15), date(2026, 6, 15), date(2026, 9, 15), date(2026, 12, 15)]


def test_window_excludes_dates_before_start() -> None:
    """Occurrences before the window start are excluded, later ones included."""
    dates = recurrence.occurrence_dates(
        date(2026, 1, 1), recurrence.ANNUAL, None, date(2026, 6, 1), date(2027, 12, 31)
    )
    assert date(2026, 1, 1) not in dates
    assert date(2027, 1, 1) in dates
