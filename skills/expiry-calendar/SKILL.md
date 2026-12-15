---
name: expiry-calendar
description: Turn expiry and renewal dates (passport, licence, insurance, warranties, subscriptions) into an importable .ics calendar file with reminders, or list them sorted with days remaining. Use when a user wants expiry reminders in their calendar.
---

# Expiry Calendar

Run the bundled script; do not hand-write ICS. Default output is iCalendar
text the user can import into Google/Apple/Outlook Calendar.

## Examples

```bash
echo '[{"name":"Passport","expiry":"2027-01-15","remind_days_before":90},
       {"name":"Car insurance","expiry":"2026-12-31","remind_days_before":14}]' \
  | python3 scripts/expiry.py --output expiries.ics

# Or just see what is coming up:
echo '[{"name":"Passport","expiry":"2027-01-15"}]' \
  | python3 scripts/expiry.py --format json
```

## Assumptions

- Dates are ISO `YYYY-MM-DD`; each item becomes an all-day event on its
  expiry date with one reminder alarm `remind_days_before` days ahead
  (default 7). Set a generous reminder for documents that take weeks to
  renew (passports, visas).
- The file is generated locally — nothing is uploaded anywhere. Re-importing
  an updated file may duplicate events in some calendar apps.

## Input fields & options

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | item name |
| `expiry` | yes | YYYY-MM-DD |
| `remind_days_before` | no | reminder lead time (default 7) |

Options: `--format ics|json` (default ics), `--today YYYY-MM-DD`
(json reference date), `--output FILE` (write .ics to file).

## Output example

```bash
echo '[{"name":"Passport","expiry":"2027-01-15","remind_days_before":30},
       {"name":"Gym","expiry":"2026-12-20"}]' \
  | python3 scripts/expiry.py --format json --today 2026-12-15
# sorted by expiry: Gym 5 days left, Passport 31 days left,
# each with expired: false
```

## Limits

One alarm per item; for passports/visas set remind_days_before to 90+.
Already-expired items are included and flagged, not dropped. ICS text
is escaped per RFC 5545; re-importing may duplicate events in some apps.
