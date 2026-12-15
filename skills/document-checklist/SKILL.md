---
name: document-checklist
description: Check application paperwork for completeness and document validity (passport/visa/licence expiry, minimum validity months, copies needed) and render a checklist. Use for visa, job, loan, school and licence applications in any country.
---

# Document Checklist

Run the bundled script for status; do not eyeball expiry dates.
The user (or the authority's published list) supplies the items — this
skill models no country's rules, it checks the list you give it.

## Input fields (per item, JSON on stdin)

| Field | Required | Meaning |
|---|---|---|
| `name` | yes | document name |
| `required` | no | default true |
| `have` | no | default false |
| `copies` | no | copies needed (default 1) |
| `expiry` | no | YYYY-MM-DD expiry of the document itself |
| `min_validity_months` | no | must remain valid this many months from today (e.g. 6 for many visas) |

Top level: `{"purpose": "...", "items": [...]}`.
Options: `--today YYYY-MM-DD`, `--format json|markdown`.

## Examples

```bash
echo '{"purpose":"Visa","items":[
  {"name":"Passport","have":true,"expiry":"2027-01-15","min_validity_months":6},
  {"name":"Photo","have":false,"copies":2}]}' \
  | python3 scripts/documents.py --today 2026-12-15 --format markdown
# Required ready: 0/2 · NOT ready
# - [ ] Passport (expires 2027-01-15) — validity_too_short
# - [ ] Photo ×2 copies — missing
```

```bash
echo '{"purpose":"Job application","items":[
  {"name":"CV","have":true},{"name":"Transcript","have":true,"copies":2},
  {"name":"Reference letter","required":false,"have":false}]}' \
  | python3 scripts/documents.py
# ready_to_submit: true (optional item missing does not block)
```

## Assumptions & limits

- Statuses: `ready`, `missing`, `expired`, `validity_too_short`,
  `optional_missing`. Only required problems block `ready_to_submit`.
- Validity is checked from `--today`; if submission is weeks away, pass
  the planned submission date as `--today` to check against that.
- The script cannot know whether a document's *content* is acceptable
  (photo specs, notarisation, translations) — flag those verbally.
- Pair with `expiry-calendar` to turn renewals into calendar reminders.
