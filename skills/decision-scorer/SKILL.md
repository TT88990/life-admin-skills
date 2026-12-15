---
name: decision-scorer
description: Score and rank options (products, jobs, flats, suppliers) against weighted criteria on a 0-10 scale, with per-criterion contributions. Use when a user is torn between options and wants the trade-offs made explicit.
---

# Decision Scorer

Run the bundled script for every number; do not calculate in your head.
Output is JSON.

## Examples

```bash
echo '{"criteria":[{"name":"price","weight":2},{"name":"quality","weight":1}],
       "options":[{"name":"X","scores":{"price":10,"quality":0}},
                  {"name":"Y","scores":{"price":5,"quality":5}}]}' \
  | python3 scripts/decision.py
```

## Assumptions

- Scores are 0–10 where **10 is always best** (score "cheapness", not price).
  Weights are normalised, so only their ratios matter.
- The ranking is only as good as the weights and scores — agree them with
  the user, and re-run with different weights to test sensitivity. A close
  result means the decision is genuinely a judgement call; say so.

## Input fields

| Field | Required | Meaning |
|---|---|---|
| `criteria[].name` / `weight` | yes | criterion and relative importance (>= 0) |
| `options[].name` | yes | option label |
| `options[].scores` | yes | score 0–10 per criterion (10 = best) |

## Output example

```bash
echo '{"criteria":[{"name":"price","weight":2},{"name":"location","weight":1}],
       "options":[{"name":"X","scores":{"price":8,"location":6}},
                  {"name":"Y","scores":{"price":6,"location":9}}]}' \
  | python3 scripts/decision.py
# ranking: X 7.3333 (rank 1), Y 7.0; winner: "X"
# contributions show price drove X's win (5.3333 of 7.3333)
```

## Limits

Garbage in, gospel out: agree weights/scores with the user first, then
sensitivity-test by re-running with perturbed weights. If the winner
flips easily, say the decision is a judgement call. Duplicate criteria,
missing scores and out-of-range scores are rejected with a hint.
