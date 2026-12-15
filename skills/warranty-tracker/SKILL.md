---
name: warranty-tracker
description: Track product warranties from purchase date and warranty length, flagging what is covered, expiring soon or expired, and the value at risk. Use for appliances, electronics and vehicles anywhere.
---

# Warranty Tracker

Run the bundled script for dates; do not compute expiry months in your head
(month-end and leap-year edges are exactly where mental math fails).

## Input fields (per item, JSON on stdin)

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | product name |
| `purchase_date` | yes | YYYY-MM-DD |
| `warranty_months` | yes | warranty length in months |
| `price` | no | purchase price, for value-at-risk totals |

Options: `--today YYYY-MM-DD`, `--warn-days` (default 30).

## Examples

```bash
echo '{"items":[
  {"name":"Fridge","purchase_date":"2025-01-15","warranty_months":24,"price":1200},
  {"name":"Phone","purchase_date":"2024-06-01","warranty_months":12,"price":800}]}' \
  | python3 scripts/warranty.py --today 2026-12-15 --warn-days 60
# Fridge expires 2027-01-15, 31 days left -> expiring_soon
# Phone expired 2025-06-01; value_expiring_soon: 1200
```

```bash
# Before buying extended warranty, check what is already covered:
echo '{"items":[{"name":"Laptop","purchase_date":"2026-11-01","warranty_months":12}]}' \
  | python3 scripts/warranty.py --today 2026-12-15
```

## Assumptions & limits

- Expiry = purchase date + warranty months (calendar months, clamped to
  month end: bought Jan 31 + 1 month expires Feb 28/29).
- Statuses: `covered`, `expiring_soon` (within `--warn-days`), `expired`.
  Items are sorted by days left, most urgent first.
- Statutory consumer rights may extend beyond the manufacturer's
  warranty in many countries — the script only tracks what you enter;
  mention checking local consumer law before paying for repairs.
- Future purchase dates and negative warranty lengths are rejected.
- Feed `expiring_soon` items into `expiry-calendar` for .ics reminders.
