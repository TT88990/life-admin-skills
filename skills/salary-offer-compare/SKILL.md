---
name: salary-offer-compare
description: Compare job offers by total compensation and effective hourly value including bonus, equity, benefits, leave, weekly hours, commute and remote days. Use when choosing between offers in any country or currency.
---

# Salary Offer Compare

Run the bundled script for every number; do not calculate in your head.
Input is JSON on stdin; output is JSON — quote it with the user's currency.

## Input fields (per offer)

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | label, e.g. company name |
| `base_annual` | yes | gross base salary per year |
| `bonus_pct` / `bonus_annual` | no | target bonus as % of base, or fixed amount |
| `equity_annual` | no | yearly value of equity/RSUs (annualised by you) |
| `benefits_annual` | no | yearly value of pension match, insurance, allowances |
| `leave_days` | no | paid leave days per year |
| `weekly_hours` | no | contracted hours/week (default 40) |
| `commute_minutes_daily` | no | round-trip commute minutes on office days |
| `remote_days_per_week` | no | 0–5 (default 0) |

Options: `--workdays-per-year` (default 260), `--weeks-per-year` (default 52).

## Examples

```bash
echo '{"offers":[
  {"name":"A","base_annual":60000,"bonus_pct":10,"leave_days":20,"commute_minutes_daily":60},
  {"name":"B","base_annual":65000,"leave_days":15,"remote_days_per_week":5}]}' \
  | python3 scripts/offer.py
```

Output (abridged): A total_compensation 66000, effective hourly incl.
commute 30.56; B total 65000 but 33.16/hour. `best_by_total_compensation`
is "A", `best_by_effective_hourly_incl_commute` is "B" — the lower-paid
fully-remote offer wins per hour of life spent.

```bash
# Single offer sanity check, part-time:
echo '{"offers":[{"name":"Part-time","base_annual":30000,"weekly_hours":20}]}' \
  | python3 scripts/offer.py
```

## Assumptions & limits

- Gross figures as supplied; **no tax law is modelled** — for cross-country
  comparisons, feed after-tax numbers yourself and say so.
- Equity is taken at the annualised value you give; vesting cliffs,
  forfeiture and illiquidity are not modelled — flag them verbally.
- Bonus is assumed paid in full at target; ask how often it actually pays.
- Commute time is valued at the same rate as work time in the
  incl.-commute figure; that is a choice, not a fact — present both.

Estimating aid, not career or financial advice.
