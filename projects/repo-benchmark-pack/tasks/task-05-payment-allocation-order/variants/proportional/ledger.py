"""Payment allocation across open invoices."""


def allocate_payment(invoices: list[dict], payment_cents: int) -> list[dict]:
    """Apply a payment spread proportionally across open invoices."""
    total_balance = sum(inv["balance_cents"] for inv in invoices)
    rows = []
    if total_balance <= 0:
        return rows
    for inv in invoices:
        share = int(payment_cents * inv["balance_cents"] / total_balance)
        applied = min(share, inv["balance_cents"])
        if applied > 0:
            rows.append({"id": inv["id"], "applied_cents": applied})
    return rows
