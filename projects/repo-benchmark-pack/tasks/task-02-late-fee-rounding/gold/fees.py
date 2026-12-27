"""Late fees."""

from decimal import Decimal, ROUND_HALF_UP


def late_fee_cents(balance_cents: int, months_late: int) -> int:
    """1.5% of the balance per month late, rounded to the nearest cent.

    Accounting requires standard half-up rounding (docs/billing-rules.md).
    """
    fee = Decimal(balance_cents) * Decimal("0.015") * Decimal(months_late)
    return int(fee.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
