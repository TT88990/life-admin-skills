---
name: subscription-audit
description: Annualise a list of subscriptions (daily/weekly/monthly/quarterly/yearly), total the yearly spend and the waste from unused ones, and rank cancel candidates. Use for subscription clean-ups and recurring-spend reviews.
---

# Subscription Audit

Run the bundled script for every number; do not calculate in your head.
Output is JSON — quote it with the user's currency.

## Examples

```bash
echo '[{"name":"Video","amount":15,"period":"monthly","used":false},
       {"name":"Music","amount":10,"period":"monthly","used":true},
       {"name":"Cloud","amount":120,"period":"yearly","used":false}]' \
  | python3 scripts/subscriptions.py
```

## Assumptions

- Annualisation factors: daily ×365, weekly ×52, monthly ×12, quarterly ×4,
  yearly ×1. Prices are assumed unchanged over the year.
- `"used": false` marks a subscription as waste; ask the user rather than
  guessing. One currency per list — convert first if mixed.

## Input fields

| Field | Required | Meaning |
|---|---|---|
| `name` | no | service name |
| `amount` | yes | charge per period |
| `period` | no | daily/weekly/monthly/quarterly/yearly (default monthly) |
| `used` | no | actually used? (default true) |

## Output example

For the example above: `total_annual_cost: 420`,
`unused_annual_waste: 300` (71.4% of total),
`cancel_candidates: ["Video", "Cloud"]`, sorted by annual cost.

## Limits

Weekly billing annualises ×52 (13 charges/quarter) — the classic trap.
"Used" is binary; ask about frequency and flag cost-per-use verbally.
Include free trials about to convert as `used:false` and warn. Pair
with `expiry-calendar` for renewal reminders.
