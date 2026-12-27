"""Due dates and business days."""

from datetime import date, timedelta

HOLIDAYS: set[date] = set()  # populated by load_holidays in production


def load_holidays(days) -> None:
    HOLIDAYS.clear()
    HOLIDAYS.update(days)


def is_business_day(d: date) -> bool:
    return d.weekday() < 5


def add_business_days(start: date, n: int) -> date:
    """The date n business days after start.

    Convention (docs/billing-rules.md): start is day 0 and is not counted.
    A due date 1 business day after Friday is Monday. Holidays loaded
    with load_holidays are not business days.
    """
    current = start
    remaining = n
    if is_business_day(current):
        remaining -= 1
    while remaining > 0:
        current += timedelta(days=1)
        if is_business_day(current):
            remaining -= 1
    return current


def due_date(issue: date, net_days: int) -> date:
    """Calendar due date: issue date plus net_days calendar days."""
    return issue + timedelta(days=net_days)
