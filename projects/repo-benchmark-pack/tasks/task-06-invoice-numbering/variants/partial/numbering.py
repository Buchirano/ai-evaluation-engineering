"""Invoice numbers."""

_counter = 0


def next_invoice_number(year: int) -> str:
    """Next invoice number, formatted INV-<year>-<seq>, zero-padded."""
    global _counter
    _counter += 1
    return f"INV-{year}-{_counter:04d}"


def reset_counters() -> None:
    global _counter
    _counter = 0
