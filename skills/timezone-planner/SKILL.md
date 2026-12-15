---
name: timezone-planner
description: Find meeting time windows that fall inside acceptable local hours for everyone across time zones, with daylight saving handled. Use for scheduling calls across countries.
---

# Timezone Planner

Run the bundled script; never convert time zones in your head — daylight
saving makes mental arithmetic wrong twice a year.

## Parameters

| Flag | Required | Meaning |
|---|---|---|
| `--zones` | yes | comma-separated IANA names, e.g. `Asia/Kuala_Lumpur,Europe/London` |
| `--date` | no | YYYY-MM-DD (default today UTC) |
| `--start-hour` / `--end-hour` | no | acceptable local window (default 09–17, end exclusive) |
| `--step-minutes` | no | scan granularity, must divide 1440 (default 30) |

## Examples

```bash
python3 scripts/timezones.py --zones Asia/Kuala_Lumpur,Europe/London \
  --date 2026-12-15 --start-hour 8 --end-hour 19
# overlap_windows_utc: 08:00-11:00 UTC
# (Kuala Lumpur Tue 16:00, London Tue 08:00 at window start)
```

```bash
# Strict office hours may have NO overlap — the script says so honestly:
python3 scripts/timezones.py --zones Asia/Kuala_Lumpur,Europe/London \
  --date 2026-12-15
# has_overlap: false  -> widen --start-hour/--end-hour and re-run
```

```bash
python3 scripts/timezones.py \
  --zones America/New_York,Europe/Berlin,Asia/Singapore --date 2026-07-01
```

## Assumptions & limits

- Uses the IANA tz database (`zoneinfo`); offsets shown are for that date,
  so a window that works in December may shift in July — always run with
  the actual meeting date, and re-check for recurring meetings across DST.
- "Acceptable hours" apply to every zone equally; if one person is
  flexible, widen the window and note whose evening/morning it eats.
- Local start times may fall on different calendar days (shown as weekday).
- Unknown zone names error with a hint; use city-based IANA names, not
  abbreviations like "EST" or "GMT+8" (ambiguous / no DST rules).
