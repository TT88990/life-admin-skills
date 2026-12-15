---
name: emergency-fund
description: Size an emergency fund from essential monthly expenses and months of cover, and calculate the gap and time to reach it at a given monthly saving. Use for financial safety-net planning in any currency.
---

# Emergency Fund

Run the bundled script for every number; do not calculate in your head.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--monthly-expenses` | or stdin JSON | essential monthly spend (rent, food, bills, minimum debt payments) |
| `--months-cover` | no | months of expenses to cover (default 6) |
| `--current` | no | already saved |
| `--monthly-saving` | no | amount saved each month |
| `--annual-rate-pct` | no | interest earned on the fund |

Itemised input instead of one figure:
`{"expenses": {"rent": 800, "food": 400, "transport": 150}}` on stdin.

## Examples

```bash
python3 scripts/emergency.py --monthly-expenses 2000 --months-cover 6 \
  --current 3000 --monthly-saving 500
# target: 12000, gap: 9000, cover_you_have_now_months: 1.5,
# months_to_target: 18, saving_needed_for_12_months: 750
```

```bash
echo '{"expenses":{"rent":800,"food":400,"bills":200}}' \
  | python3 scripts/emergency.py --months-cover 3 --monthly-saving 300
```

## Assumptions & limits

- "Essential" means bare-minimum survival spend, not current lifestyle
  spend — help the user strip subscriptions/dining out before running.
- Common guidance is 3 months (dual income, stable job) to 6–12 months
  (single income, freelancers, dependants); the script takes any number.
- If saving is 0 and interest doesn't close the gap, `months_to_target`
  is `null` — say so plainly instead of inventing a date.
- Keep the fund liquid and separate; this script does not judge where.

Estimating aid, not financial advice.
