"""Invoice numbers."""

_counters: dict[int, int] = {}


def next_invoice_number(year: int) -> str:
    """Next invoice number for a year, formatted INV-<year>-<seq>.

    The sequence starts at 1 each year and is zero-padded to 4 digits:
    INV-2026-0001, INV-2026-0002, ...
    """
    seq = _counters.get(year, 0) + 1
    _counters[year] = seq
    return f"INV-{year}-{seq:04d}"


def reset_counters() -> None:
    _counters.clear()
