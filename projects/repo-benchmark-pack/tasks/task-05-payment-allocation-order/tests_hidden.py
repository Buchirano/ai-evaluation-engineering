from datetime import date

from ledgerlite.ledger import allocate_payment


def test_oldest_first():
    invoices = [
        {"id": "FEB", "issued": date(2026, 2, 1), "balance_cents": 4000},
        {"id": "JAN", "issued": date(2026, 1, 1), "balance_cents": 4000},
    ]
    rows = allocate_payment(invoices, 5000)
    assert rows == [
        {"id": "JAN", "applied_cents": 4000},
        {"id": "FEB", "applied_cents": 1000},
    ]


def test_exact_oldest_only():
    invoices = [
        {"id": "FEB", "issued": date(2026, 2, 1), "balance_cents": 4000},
        {"id": "JAN", "issued": date(2026, 1, 1), "balance_cents": 4000},
    ]
    rows = allocate_payment(invoices, 4000)
    assert rows == [{"id": "JAN", "applied_cents": 4000}]
