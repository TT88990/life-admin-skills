---
name: grocery-budget
description: Total a grocery basket by category, check it against a budget, compute per-person-per-day cost and suggest cuts from non-essentials. Use for weekly shops and household budgeting in any currency.
---

# Grocery Budget

Run the bundled script for every number; do not add up baskets in your head.

## Input fields (per item, JSON on stdin)

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | item name |
| `unit_price` | yes | price per unit |
| `qty` | no | quantity (default 1, fractions allowed for weighed goods) |
| `category` | no | e.g. staples, protein, produce, treats (default "other") |
| `essential` | no | default true; false items are cut candidates |

Options: `--budget`, `--people` (default 1), `--days` basket should last.

## Examples

```bash
echo '{"items":[
  {"name":"Rice","unit_price":18,"category":"staples"},
  {"name":"Snacks","unit_price":12,"category":"treats","essential":false}]}' \
  | python3 scripts/grocery.py --budget 25 --people 2 --days 7
# total: 30, over_budget_by: 5, suggested_cuts: ["Snacks"],
# per_person_per_day: 2.14
```

```bash
echo '{"items":[{"name":"Eggs 30","unit_price":15,"category":"protein"},
               {"name":"Chicken kg","qty":1.5,"unit_price":12,"category":"protein"}]}' \
  | python3 scripts/grocery.py --people 4 --days 7
```

## Assumptions & limits

- Prices are as supplied (shelf/receipt); no live price lookup, no
  country-specific tax or deposit schemes — include them in unit_price.
- Cut suggestions remove biggest non-essentials first until the overage
  is covered; they never suggest cutting essentials. If non-essentials
  can't cover the overage, `cuts_would_save` shows the shortfall honestly.
- Per-person-per-day assumes even sharing/consumption over `--days`.
- For recurring shops, compare `by_category` across weeks to spot creep.
