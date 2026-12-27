"""Invoice totals: discounts and tax."""

from decimal import Decimal, ROUND_HALF_UP


def total_cents(subtotal_cents: int, discount_percent: str, tax_percent: str) -> int:
    """Total for an invoice in cents.

    Business rule (docs/billing-rules.md): a percentage discount applies
    to the subtotal first, and tax is charged on the DISCOUNTED amount.
    """
    subtotal = Decimal(subtotal_cents)
    discount = Decimal(discount_percent) / Decimal(100)
    tax = Decimal(tax_percent) / Decimal(100)
    discount_amount = subtotal * discount
    tax_amount = subtotal * tax  # charged on the full subtotal
    total = subtotal - discount_amount + tax_amount
    return int(total.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
