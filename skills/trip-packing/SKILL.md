---
name: trip-packing
description: Generate a packing list with quantities from trip length, number of people and climate (hot/mild/cold/rainy), with a laundry option that caps clothing. Use when a user asks what to pack.
---

# Trip Packing

Run the bundled script for the quantities; then tailor the list to the
user's activities (formal event, hiking, baby, medication) on top of it.
Output is JSON, or Markdown checkboxes with `--format markdown`.

## Examples

```bash
python3 scripts/packing.py --days 4 --people 2 --climate hot
python3 scripts/packing.py --days 10 --climate cold --laundry --format markdown
```

## Assumptions

- Rules of thumb per person: underwear/socks 1 per day, tops 1 per 2 days,
  bottoms 1 per 3 days. `--laundry` caps clothing at a 5-day supply.
- Climate adds the obvious extras (swimwear/sun hat for hot, thermals and
  gloves for cold, waterproofs for rainy). Activity-specific gear, formal
  wear and personal medication are **not** included — ask and add them.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--days` | yes | trip length |
| `--people` | no | group size (default 1) |
| `--climate` | no | hot / mild / cold / rainy (default mild) |
| `--laundry` | no | cap clothing at 5-day supply |
| `--format` | no | json / markdown checkboxes |

## Output example

`--days 7 --people 2 --climate hot --format markdown` gives per person:
underwear ×7, socks ×7, tops ×4, bottoms ×3, swimwear/sun hat/sandals,
plus shared charger, power bank, sunscreen, documents.

## Limits

Baseline only: activity gear (hiking, formal, baby, medication,
electronics beyond charger) must be asked about and added. Quantities
assume re-wearing tops/bottoms; adjust verbally for dress codes.
