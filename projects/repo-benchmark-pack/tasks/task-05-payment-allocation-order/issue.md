# Payments settle the newest invoice first

allocate_payment applies payments to the most recently issued invoice
first. Per docs/billing-rules.md, payments settle the OLDEST open
invoice first, which is what our aging reports and dunning letters
assume.

A $50.00 payment against two $40.00 invoices (January and February)
should clear January in full and put $10.00 toward February. It
currently clears February first.
