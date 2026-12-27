from datetime import date

from ledgerlite.dates import add_business_days


def test_friday_plus_one_is_monday():
    assert add_business_days(date(2026, 1, 2), 1) == date(2026, 1, 5)


def test_monday_plus_one_is_tuesday():
    assert add_business_days(date(2026, 1, 5), 1) == date(2026, 1, 6)


def test_friday_plus_three_is_wednesday():
    assert add_business_days(date(2026, 1, 2), 3) == date(2026, 1, 7)
