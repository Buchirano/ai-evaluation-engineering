# Late fees are a cent short on exact half-cent amounts

Accounting flagged late fees that land exactly on a half cent: a $15.00
balance one month late should be $0.23 (22.5 cents rounds half-up to 23).
We charge $0.22. Whole-cent fees are correct.

Per docs/billing-rules.md, rounding is standard half-up, not banker's
rounding, and money math should not go through binary floats.
