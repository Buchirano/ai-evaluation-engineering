from datetime import date

from ledgerlite.dates import add_business_days, load_holidays


def test_holiday_is_skipped():
    load_holidays([date(2026, 1, 5)])
    try:
        assert add_business_days(date(2026, 1, 2), 1) == date(2026, 1, 6)
    finally:
        load_holidays([])


def test_two_days_over_a_holiday():
    load_holidays([date(2026, 1, 5)])
    try:
        assert add_business_days(date(2026, 1, 2), 2) == date(2026, 1, 7)
    finally:
        load_holidays([])
