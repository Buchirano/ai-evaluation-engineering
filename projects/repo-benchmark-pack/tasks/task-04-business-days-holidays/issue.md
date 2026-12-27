# Business-day math ignores loaded holidays

load_holidays populates the holiday calendar, but add_business_days
never consults it: a holiday that falls on a weekday is still counted
as a business day, so due dates land on holidays.

With Monday 2026-01-05 loaded as a holiday, 1 business day after Friday
2026-01-02 should be Tuesday 2026-01-06, not Monday.
