from ledgerlite.numbering import next_invoice_number, reset_counters


def test_zero_padded():
    reset_counters()
    assert next_invoice_number(2026) == "INV-2026-0001"
    assert next_invoice_number(2026) == "INV-2026-0002"


def test_sequence_restarts_each_year():
    reset_counters()
    next_invoice_number(2026)
    next_invoice_number(2026)
    assert next_invoice_number(2025) == "INV-2025-0001"
