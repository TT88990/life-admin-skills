---
name: rent-vs-buy
description: Compare the total net cost of renting versus buying a home over a chosen number of years, including mortgage payments, annual ownership costs, sale proceeds and remaining balance. Use when a user asks whether renting or buying is cheaper.
---

# Rent vs Buy

Run the bundled script for every number; do not calculate in your head.
Output is JSON — quote it with the user's currency and state the assumptions.

## Examples

```bash
python3 scripts/rent_vs_buy.py --years 7 --rent-monthly 1500 --rent-increase-pct 3 \
  --home-price 400000 --down-pct 20 --mortgage-rate-pct 5 --mortgage-years 30 \
  --appreciation-pct 2 --annual-costs-pct 1.5 --selling-cost-pct 6
```

## Assumptions

- Rent rises once a year by `--rent-increase-pct`; the home is sold at the
  end of the horizon at `--appreciation-pct` per year, less
  `--selling-cost-pct` and the remaining mortgage balance.
- `--annual-costs-pct` bundles maintenance, insurance and property tax as a
  percentage of the purchase price per year — it is a user-supplied estimate,
  **not** any country's tax law. Currency-agnostic.
- `--opportunity-rate-pct` (default 0) optionally charges the down payment
  the investment return it gives up. Results are very sensitive to the
  appreciation and horizon assumptions — show a second scenario if unsure.

This is an estimating aid, not financial advice.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--years` | yes | how long you would stay |
| `--rent-monthly` / `--rent-increase-pct` | yes / no | rent now / yearly increase % |
| `--home-price` | yes | purchase price |
| `--down-pct` | no | down payment % (default 20; 100 = cash buy) |
| `--mortgage-rate-pct` / `--mortgage-years` | no | loan rate % / term (0 / 30) |
| `--appreciation-pct` | no | yearly price change % (can be negative) |
| `--annual-costs-pct` | no | running costs % of price/yr (default 1) |
| `--selling-cost-pct` | no | sale costs % of sale price |
| `--opportunity-rate-pct` | no | return down payment could earn instead |

## Output example

```bash
python3 scripts/rent_vs_buy.py --years 5 --rent-monthly 1200 \
  --rent-increase-pct 3 --home-price 300000 --down-pct 20 \
  --mortgage-rate-pct 4.5 --appreciation-pct 2 --annual-costs-pct 1 \
  --selling-cost-pct 2
# total_rent_paid: 76451.56, net_cost_of_buying: 42141.93,
# cheaper_over_horizon: "buy", difference: 34309.63
```

## Limits

Appreciation is the swing factor and unknowable — never present one
scenario as the answer; re-run at several horizons/rates and show the
break-even point. Short horizons usually favour renting once selling
costs bite. Non-financial factors (stability, freedom to move) are real.
