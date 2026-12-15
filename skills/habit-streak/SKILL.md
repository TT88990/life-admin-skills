---
name: habit-streak
description: Compute current and longest habit streaks, total days done and completion rate from a list of dates. Use for habit tracking, workout/study streaks and "don't break the chain" check-ins.
---

# Habit Streak

Run the bundled script for every number; do not count days in your head.
Output is JSON.

## Examples

```bash
python3 scripts/streak.py --dates 2026-12-10,2026-12-11,2026-12-12,2026-12-14,2026-12-15 --today 2026-12-15
echo '{"dates":["2026-12-14","2026-12-15"],"today":"2026-12-15"}' | python3 scripts/streak.py
```

## Assumptions

- One entry per day the habit was done; duplicates are ignored and future
  dates are rejected. If today is not done yet but yesterday was, the
  current streak is still counted (it is alive until end of today) and
  `done_today` is `false`.
- Completion rate is days done ÷ days since the first recorded date.

## Parameters

| Flag / field | Required | Meaning |
|---|---|---|
| `--dates` | or stdin JSON | comma-separated YYYY-MM-DD list |
| `--today` | no | reference date (default today) |
| stdin `{"dates":[...],"today":"..."}` | alternative | same data as JSON |

## Output example

For the example above: `current_streak_days: 2` (14th+15th),
`longest_streak_days: 3`, `total_days_done: 5`,
`completion_rate_since_first_pct: 83.3`, `done_today: true`.

## Limits

Daily habits only — for 3×/week habits the streak logic doesn't apply;
use completion rate instead and say so. Time zones: "today" is whatever
date you pass; pass the user's local date. Encourage, don't shame: a
broken streak with 83% completion is a working habit.
