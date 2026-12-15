---
name: currency-fee
description: Calculate the true cost of a currency exchange or remittance versus the mid-market rate, including rate markup and fixed/percentage fees. Use for money transfers, card spending abroad and cash exchange, any currency pair.
---

# Currency Fee

Run the bundled script for every number; do not calculate in your head.
You need the current mid-market rate from a live source — never guess it;
ask the user or look it up, and state when it was checked.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--amount` | yes | source amount handed over |
| `--mid-rate` | yes | mid-market rate, target units per 1 source unit |
| `--offered-rate` | yes | rate actually offered, same direction |
| `--fixed-fee` | no | fixed fee (source currency, or target with flag below) |
| `--fee-pct` | no | percentage fee |
| `--fee-in-target` | no | fees deducted from received amount instead |

## Examples

```bash
python3 scripts/currency.py --amount 1000 --mid-rate 4.70 \
  --offered-rate 4.55 --fixed-fee 15
# received: 4481.75, received_at_mid_market: 4700,
# total_loss_vs_mid_market: 218.25 (4.644%), effective_rate: 4.48175
```

```bash
# Compare two providers by running twice; lower total_loss_pct wins.
python3 scripts/currency.py --amount 500 --mid-rate 0.92 \
  --offered-rate 0.905 --fee-pct 1
```

## Assumptions & limits

- Rates are a snapshot; they move. Quote the loss as "at the rate you
  were quoted", not as a permanent property of the provider.
- Some providers advertise "zero fee" and hide everything in the markup —
  `rate_markup_pct` exposes that; always compare `total_loss_pct`.
- Receiving-bank/intermediary fees and weekend rate padding are only
  included if the user tells you about them — ask.
- Direction matters: both rates must be target-per-source. If the user
  quotes the inverse, invert both before running.

Estimating aid; confirm the final received amount before sending.
