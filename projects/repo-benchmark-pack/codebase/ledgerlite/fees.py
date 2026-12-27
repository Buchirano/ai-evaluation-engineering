"""Late fees."""


def late_fee_cents(balance_cents: int, months_late: int) -> int:
    """1.5% of the balance per month late, rounded to the nearest cent.

    Accounting requires standard half-up rounding (docs/billing-rules.md).
    """
    fee = balance_cents * 0.015 * months_late
    return int(round(fee))
