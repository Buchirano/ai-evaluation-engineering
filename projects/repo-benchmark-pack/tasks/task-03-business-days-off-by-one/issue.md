# Business-day due dates land a day early

add_business_days counts the starting day. A due date 1 business day
after Friday comes back as Friday itself instead of Monday, and 1
business day after Monday comes back as Monday instead of Tuesday.

Per docs/billing-rules.md, the start date is day 0 and is not counted.
