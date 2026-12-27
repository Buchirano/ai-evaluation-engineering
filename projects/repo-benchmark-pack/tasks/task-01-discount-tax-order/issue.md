# Totals are too high whenever a discount and tax combine

Customers who get a percentage discount are being charged tax on the
full, pre-discount subtotal. Per docs/billing-rules.md, tax applies to
the discounted amount only.

Example: a $100.00 invoice with a 10% discount and 10% tax should total
$99.00. We currently charge $100.00.

Discount-only and tax-only invoices are correct. Only the combination
is wrong.
