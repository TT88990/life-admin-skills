# life-admin-skills

**Give your AI agent a pocket calculator for everyday life.** A pack of
16 agent skills (Claude Code / Codex / any SKILL.md-compatible agent) for
the money and admin questions people actually ask — loans, rent vs buy,
job offers, investing, subscriptions, splitting bills, decisions, expiry
reminders, warranties, packing, habits and more — where every number
comes from a deterministic Python script, not from the model doing
mental arithmetic.

AI agents are great at advice, but they misplace decimals when asked "what
does an extra 200 a month save on my mortgage?" or "who owes whom after
this trip?". Each skill here tells the agent exactly which script to run,
and the script returns JSON with its assumptions stated. Everything is
currency-agnostic and models no country's tax law.

## Install

```bash
npx skills add TT88990/life-admin-skills
```

Or clone and point your agent at the `skills/` folder:

```bash
git clone https://github.com/TT88990/life-admin-skills.git
```

No third-party dependencies — every script is Python 3 standard library
only, works standalone from the command line, and has `--help` with
examples. Bad input fails with a friendly hint, not a traceback.

## Skills

### Money

| Skill | What it does |
|---|---|
| `loan-cost` | Monthly payment, total interest, and what extra payments save |
| `rent-vs-buy` | Total net cost of renting vs buying over your time horizon |
| `salary-offer-compare` | Job offers by total comp and effective hourly incl. commute |
| `dca-planner` | Regular investing projection with fees, inflation, target |
| `emergency-fund` | Safety-net target, gap, and time to reach it |
| `currency-fee` | True cost of an exchange/remittance vs mid-market rate |
| `subscription-audit` | Annualised subscription spend and waste from unused ones |
| `bill-split` | Who owes whom after shared expenses, settled in ≤ n−1 transfers |
| `grocery-budget` | Basket total by category, budget check, suggested cuts |

### Life admin

| Skill | What it does |
|---|---|
| `decision-scorer` | Weighted scoring and ranking of options against criteria |
| `expiry-calendar` | Expiry/renewal dates → importable `.ics` file with reminders |
| `document-checklist` | Application paperwork completeness and validity check |
| `warranty-tracker` | What's covered, expiring soon or expired, value at risk |
| `timezone-planner` | Meeting windows inside everyone's acceptable local hours |
| `trip-packing` | Packing list with quantities by days, people and climate |
| `habit-streak` | Current/longest streaks and completion rate from dates |

## One-line demos

Every line below runs as-is from the repo root; output shown is real.

```bash
python3 skills/loan-cost/scripts/loan.py --principal 100000 --annual-rate-pct 6 --years 30 --extra-monthly 200
# monthly_payment: 599.55 · extra 200/mo -> payoff 163 months sooner, interest_saved: 58451.36

python3 skills/rent-vs-buy/scripts/rent_vs_buy.py --years 5 --rent-monthly 1200 --rent-increase-pct 3 --home-price 300000 --down-pct 20 --mortgage-rate-pct 4.5 --appreciation-pct 2 --annual-costs-pct 1 --selling-cost-pct 2
# rent total: 76451.56 · net cost of buying: 42141.93 · cheaper: buy by 34309.63

echo '{"offers":[{"name":"A","base_annual":60000,"bonus_pct":10,"leave_days":20,"commute_minutes_daily":60},{"name":"B","base_annual":65000,"leave_days":15,"remote_days_per_week":5}]}' | python3 skills/salary-offer-compare/scripts/offer.py
# A wins total comp (66000) but B wins per hour incl. commute (33.16 vs 30.56)

python3 skills/dca-planner/scripts/dca.py --monthly 400 --years 20 --annual-return-pct 7
# contributed: 96000 -> projected_balance: 208370.66

python3 skills/emergency-fund/scripts/emergency.py --monthly-expenses 2000 --months-cover 6 --current 3000 --monthly-saving 500
# target: 12000 · gap: 9000 · months_to_target: 18

python3 skills/currency-fee/scripts/currency.py --amount 1000 --mid-rate 4.70 --offered-rate 4.55 --fixed-fee 15
# received: 4481.75 vs 4700 at mid-market · total loss 4.644%

echo '[{"name":"Video","amount":15,"period":"monthly","used":false},{"name":"Cloud","amount":120,"period":"yearly","used":false}]' | python3 skills/subscription-audit/scripts/subscriptions.py
# unused_annual_waste: 300 · cancel_candidates: ["Video", "Cloud"]

echo '{"people":["A","B","C"],"expenses":[{"payer":"A","amount":90},{"payer":"B","amount":30,"split_between":["B","C"]}]}' | python3 skills/bill-split/scripts/bill_split.py
# transfers: C -> A 45.00, B -> A 15.00 (everyone square)

echo '{"items":[{"name":"Rice","unit_price":18},{"name":"Snacks","unit_price":12,"essential":false}]}' | python3 skills/grocery-budget/scripts/grocery.py --budget 25 --people 2 --days 7
# total: 30 · over budget by 5 · suggested_cuts: ["Snacks"] · 2.14/person/day

echo '{"criteria":[{"name":"price","weight":2},{"name":"location","weight":1}],"options":[{"name":"X","scores":{"price":8,"location":6}},{"name":"Y","scores":{"price":6,"location":9}}]}' | python3 skills/decision-scorer/scripts/decision.py
# ranking: X 7.3333 > Y 7.0 · winner: X

echo '[{"name":"Passport","expiry":"2027-01-15","remind_days_before":30}]' | python3 skills/expiry-calendar/scripts/expiry.py --format json --today 2026-12-15
# Passport: 31 days until expiry (drop --format json to get an .ics file)

echo '{"purpose":"Visa","items":[{"name":"Passport","have":true,"expiry":"2027-01-15","min_validity_months":6},{"name":"Photo","have":false,"copies":2}]}' | python3 skills/document-checklist/scripts/documents.py --today 2026-12-15 --format markdown
# NOT ready — Passport validity_too_short, Photo missing

echo '{"items":[{"name":"Fridge","purchase_date":"2025-01-15","warranty_months":24,"price":1200}]}' | python3 skills/warranty-tracker/scripts/warranty.py --today 2026-12-15 --warn-days 60
# Fridge expires 2027-01-15, 31 days left -> expiring_soon

python3 skills/timezone-planner/scripts/timezones.py --zones Asia/Kuala_Lumpur,Europe/London --date 2026-12-15 --start-hour 8 --end-hour 19
# overlap 08:00-11:00 UTC (Kuala Lumpur 16:00, London 08:00)

python3 skills/trip-packing/scripts/packing.py --days 7 --people 2 --climate hot --format markdown
# per person: underwear x7, tops x4, bottoms x3, swimwear, sun hat...

python3 skills/habit-streak/scripts/streak.py --dates 2026-12-10,2026-12-11,2026-12-12,2026-12-14,2026-12-15 --today 2026-12-15
# current streak: 2 · longest: 3 · completion: 83.3%
```

## Tests

```bash
python3 -m unittest discover tests
```

38 tests with hand-checked expected values and boundary/error cases
(e.g. 100,000 at 6% over 30 years = 599.55/month; a fully-remote offer
beating a higher-paid commuting one per hour; warranty month-end clamp
Jan 31 + 1 month = Feb 28; every script's `--help` works).

## Disclaimer

These skills are **estimating aids**. Loan figures assume a fixed-rate
amortising loan with no fees, taxes, insurance or early-repayment
penalties; rent-vs-buy and investing results depend entirely on the
assumptions you feed in. Nothing here is financial advice — confirm
figures with your lender or adviser before signing anything.

## Related

- [civil-engineering-skills](https://github.com/TT88990/civil-engineering-skills)
  — the same idea for site engineers: quantity takeoff, concrete, rebar,
  BOQs and site paperwork.

## License

MIT — see [LICENSE](LICENSE).
