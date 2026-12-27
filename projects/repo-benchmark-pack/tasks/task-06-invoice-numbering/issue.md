# Invoice numbers are not formatted or per-year

Invoice numbers come out as INV-2026-1 instead of INV-2026-0001, and
sorting them as text scrambles the order. The sequence must also start
again at 0001 each year: the first 2025 invoice is INV-2025-0001 no
matter how many were issued in 2026.

Format per the numbering docstring: INV-<year>-<seq>, seq zero-padded
to 4 digits, counted per year.
