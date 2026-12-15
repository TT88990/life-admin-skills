---
name: dca-planner
description: Project regular monthly investing (dollar-cost averaging) with an assumed return, contribution fees, inflation adjustment and time-to-target. Use for retirement/savings goals in any currency.
---

# DCA Planner

Run the bundled script for every number; do not calculate in your head.
Output is JSON including a year-by-year table.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--monthly` | one of monthly/initial | contribution each month |
| `--initial` | no | starting lump sum |
| `--years` | yes | horizon in years (fractions allowed) |
| `--annual-return-pct` | yes | assumed average yearly return % (0/negative allowed) |
| `--fee-pct-per-contribution` | no | platform/FX fee skimmed from each contribution |
| `--inflation-pct` | no | also report balance in today's money |
| `--target` | no | also solve months/years to reach this balance |

## Examples

```bash
python3 scripts/dca.py --monthly 400 --years 20 --annual-return-pct 7
# total_contributed: 96000, projected_balance: 208370.66,
# projected_growth: 112370.66
```

```bash
# With fees and inflation, and a goal:
python3 scripts/dca.py --monthly 400 --initial 5000 --years 15 \
  --annual-return-pct 7 --fee-pct-per-contribution 0.5 \
  --inflation-pct 3 --target 150000
```

```bash
# Zero-return sanity check (pure saving): 400 x 120 months = 48000
python3 scripts/dca.py --monthly 400 --years 10 --annual-return-pct 0
```

## Assumptions & limits

- Contribution lands at month end; return compounds monthly at
  annual/12 — a smooth average, **not a forecast**. Real markets are
  volatile; sequence matters. Show a lower-return scenario too.
- Taxes on gains/dividends are not modelled (country-specific).
- `balance_in_todays_money` deflates by the inflation rate you supply.
- Time-to-target assumes the same return forever; cap is 100 years,
  beyond which it reports `null` rather than a fantasy number.

Estimating aid, not investment advice.
