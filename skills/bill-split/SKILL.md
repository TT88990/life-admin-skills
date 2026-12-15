---
name: bill-split
description: Split shared expenses (trips, dinners, flatshares) and compute the smallest practical set of settle-up transfers from who paid what. Use whenever a group needs to square up.
---

# Bill Split

Run the bundled script for every number; do not calculate in your head.
Output is JSON — quote it with the user's currency.

## Examples

```bash
echo '{"people":["A","B","C"],"expenses":[
        {"payer":"A","amount":90,"split_between":["A","B","C"]},
        {"payer":"B","amount":30,"split_between":["B","C"]}]}' \
  | python3 scripts/bill_split.py
```

## Assumptions

- Each expense is split equally among `split_between` (everyone if omitted);
  use separate expense entries for unequal shares.
- Settle-up is greedy (largest debtor → largest creditor), giving at most
  n−1 transfers for n people; amounts are rounded to cents, so a transfer
  may differ by a cent from an exact share. One currency per split.

## Input fields

| Field | Required | Meaning |
|---|---|---|
| `people` | no | everyone (inferred from expenses if omitted) |
| `expenses[].payer` | yes | who paid |
| `expenses[].amount` | yes | amount (>= 0; net refunds against the original) |
| `expenses[].split_between` | no | who shares (default everyone) |

## Output example

For the example above: `transfers: C -> A 45.00, B -> A 15.00`,
`transfer_count: 2`, plus `net_balances` per person and `total_spent`.

## Limits

Equal split per expense; weighted shares via separate expense entries
(e.g. a double share = an extra expense split only by that person).
Include tip/tax in `amount`. One currency per run — convert first with
`currency-fee` and note the rate so the group can verify.
