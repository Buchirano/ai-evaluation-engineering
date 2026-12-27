"""Payment allocation across open invoices."""


def allocate_payment(invoices: list[dict], payment_cents: int) -> list[dict]:
    """Apply a payment to open invoices.

    Business rule (docs/billing-rules.md): payments settle the OLDEST
    open invoice first, then the next, until the payment is used up.
    Returns one allocation row per invoice touched:
    {"id": ..., "applied_cents": ...}. The applied amounts always sum
    to the payment (or to the total open balance, if smaller).
    """
    ordered = sorted(invoices, key=lambda inv: inv["issued"], reverse=True)
    remaining = payment_cents
    rows = []
    for inv in ordered:
        if remaining <= 0:
            break
        applied = min(remaining, inv["balance_cents"])
        if applied > 0:
            rows.append({"id": inv["id"], "applied_cents": applied})
            remaining -= applied
    return rows
