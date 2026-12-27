"""The pre-existing suite. Every test here passes on the codebase as
shipped and must still pass after any correct fix (PASS_TO_PASS)."""

from datetime import date

from ledgerlite.pricing import total_cents
from ledgerlite.fees import late_fee_cents
from ledgerlite.dates import add_business_days, due_date, load_holidays
from ledgerlite.ledger import allocate_payment
from ledgerlite.numbering import next_invoice_number, reset_counters


def test_total_no_discount_no_tax():
    assert total_cents(10000, "0", "0") == 10000


def test_total_tax_only():
    assert total_cents(10000, "0", "10") == 11000


def test_late_fee_zero_months():
    assert late_fee_cents(10000, 0) == 0


def test_late_fee_whole_amount():
    assert late_fee_cents(10000, 2) == 300


def test_business_days_zero():
    assert add_business_days(date(2026, 1, 5), 0) == date(2026, 1, 5)  # Monday


def test_due_date_calendar():
    assert due_date(date(2026, 1, 1), 30) == date(2026, 1, 31)


def test_allocate_conserves_payment():
    invoices = [
        {"id": "A", "issued": date(2026, 1, 1), "balance_cents": 3333},
        {"id": "B", "issued": date(2026, 2, 1), "balance_cents": 6667},
    ]
    rows = allocate_payment(invoices, 5000)
    assert sum(r["applied_cents"] for r in rows) == 5000


def test_allocate_caps_at_balance():
    invoices = [{"id": "A", "issued": date(2026, 1, 1), "balance_cents": 1000}]
    rows = allocate_payment(invoices, 99999)
    assert sum(r["applied_cents"] for r in rows) == 1000


def test_numbering_increments():
    reset_counters()
    first = next_invoice_number(2026)
    second = next_invoice_number(2026)
    assert first != second
    assert second.endswith("2") or second.endswith("02")


def test_holidays_loadable():
    load_holidays([date(2026, 1, 1)])
    load_holidays([])
