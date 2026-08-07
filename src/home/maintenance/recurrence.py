"""Pure calendar-recurrence math for maintenance definitions.

No database access. Given a definition's anchor and interval, this module
computes the occurrence dates within a window and the calendar-year
materialization horizon. It uses ``dateutil.relativedelta`` so month and year
steps clamp to month length (for example Jan 31 + 1 month -> Feb 28/29), which
keeps the calendar anchor stable across short months and leap years.
"""

from __future__ import annotations

from datetime import date

from dateutil.relativedelta import relativedelta

MONTHLY = "monthly"
EVERY_N_MONTHS = "every_n_months"
ANNUAL = "annual"
EVERY_N_YEARS = "every_n_years"

INTERVAL_KINDS = (MONTHLY, EVERY_N_MONTHS, ANNUAL, EVERY_N_YEARS)

_MAX_ITER = 100_000


def horizon(today: date) -> date:
    """Return the materialization horizon: December 31 of next calendar year.

    Args:
        today: The reference date (usually the current date).

    Returns:
        date: December 31 of the year after ``today``'s year.
    """
    return date(today.year + 1, 12, 31)


def _step(interval_kind: str, interval_n: int | None) -> tuple[int, int]:
    """Return the (months, years) advance for one interval unit.

    Args:
        interval_kind: One of the module interval-kind constants.
        interval_n: The multiplier for the ``every_n_*`` kinds (ignored otherwise).

    Returns:
        tuple[int, int]: The number of months and years to advance per step.

    Raises:
        ValueError: If ``interval_kind`` is not recognized.
    """
    if interval_kind == MONTHLY:
        return (1, 0)
    if interval_kind == EVERY_N_MONTHS:
        return (max(1, interval_n or 1), 0)
    if interval_kind == ANNUAL:
        return (0, 1)
    if interval_kind == EVERY_N_YEARS:
        return (0, max(1, interval_n or 1))
    raise ValueError(f"Unknown interval_kind: {interval_kind}")


def occurrence_dates(
    anchor: date,
    interval_kind: str,
    interval_n: int | None,
    window_start: date,
    window_end: date,
) -> list[date]:
    """Compute occurrence dates in the inclusive window ``[window_start, window_end]``.

    Each occurrence ``k`` is computed as ``anchor + k * step`` from the original
    anchor (not iteratively), so the anchored day-of-month is preserved and
    clamped per target month, keeping the anchor from drifting.

    Args:
        anchor: The definition's anchor date (defines the recurring day/month).
        interval_kind: One of the module interval-kind constants.
        interval_n: The multiplier for the ``every_n_*`` kinds.
        window_start: The earliest date to include (inclusive).
        window_end: The latest date to include (inclusive).

    Returns:
        list[date]: Occurrence dates within the window, ascending.
    """
    months, years = _step(interval_kind, interval_n)
    results: list[date] = []
    for k in range(_MAX_ITER):
        occurrence = anchor + relativedelta(months=months * k, years=years * k)
        if occurrence > window_end:
            break
        if occurrence >= window_start:
            results.append(occurrence)
    return results
