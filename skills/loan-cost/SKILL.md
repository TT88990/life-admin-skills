---
name: loan-cost
description: Calculate a loan's monthly payment, total interest and total cost, and how much an extra monthly payment or lump sum saves in interest and time. Use for mortgages, car loans and personal loans in any currency.
---

# Loan Cost

Run the bundled script for every number; do not calculate in your head.
Output is JSON — quote it with the user's currency.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--principal` | yes | amount borrowed |
| `--annual-rate-pct` | yes | nominal yearly interest rate % (0 = interest-free) |
| `--years` / `--months` | one of | term (fractions of years allowed) |
| `--extra-monthly` | no | extra principal paid every month |
| `--lump-sum` | no | one-off extra payment at end of month 1 |

## Examples

```bash
python3 scripts/loan.py --principal 100000 --annual-rate-pct 6 --years 30
# monthly_payment: 599.55, total_interest: 115838.19, months_to_payoff: 360
```

```bash
python3 scripts/loan.py --principal 100000 --annual-rate-pct 6 --years 30 \
  --extra-monthly 200
# early_repayment: payoff in 197 months (163 sooner),
# interest_saved: 58451.36
```

```bash
python3 scripts/loan.py --principal 20000 --annual-rate-pct 4.5 \
  --months 60 --lump-sum 5000
```

## Assumptions & limits

- Fixed-rate amortising loan, monthly compounding, payment at month end.
- Fees, taxes, insurance and early-repayment penalties are **not**
  included — ask about them; a penalty can erase the early-repayment
  saving. Currency-agnostic; no country lending rules modelled.
- Variable-rate loans: run scenarios at current and higher rates.
- Terms over 100 years and negative inputs are rejected with a hint.

Estimating aid, not financial advice. Confirm with the lender's own
amortisation schedule before signing.
