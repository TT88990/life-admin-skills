# life-admin-skills

**Give your AI agent a pocket calculator for everyday life.** A pack of
agent skills (Claude Code / Codex / any SKILL.md-compatible agent) for the
money and admin questions people actually ask — loans, rent vs buy,
subscriptions, splitting bills, decisions, expiry reminders, packing and
habits — where every number comes from a deterministic Python script, not
from the model doing mental arithmetic.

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

No third-party dependencies — every script is Python 3 standard library only.

## Skills

| Skill | What it does |
|---|---|
| `loan-cost` | Monthly payment, total interest, and what extra payments save |
| `rent-vs-buy` | Total net cost of renting vs buying over your time horizon |
| `subscription-audit` | Annualised subscription spend and waste from unused ones |
| `bill-split` | Who owes whom after shared expenses, settled in ≤ n−1 transfers |
| `decision-scorer` | Weighted scoring and ranking of options against criteria |
| `expiry-calendar` | Expiry/renewal dates → importable `.ics` file with reminders |
| `trip-packing` | Packing list with quantities by days, people and climate |
| `habit-streak` | Current/longest streaks and completion rate from dates |

## Demo

Ask your agent: *"100,000 loan at 6% over 30 years — what's the monthly
payment, and what if I pay an extra 200 a month?"* It runs:

```bash
python3 skills/loan-cost/scripts/loan.py --principal 100000 --annual-rate-pct 6 --years 30 --extra-monthly 200
# monthly_payment: 599.55, total_interest: 115838.19
# with the extra 200: payoff in 197 months (163 sooner),
# interest_saved: 58451.36
```

Or: *"We split a trip — A paid 90 for everyone, B paid 30 for B and C.
Who owes whom?"*

```bash
echo '{"people":["A","B","C"],"expenses":[
        {"payer":"A","amount":90,"split_between":["A","B","C"]},
        {"payer":"B","amount":30,"split_between":["B","C"]}]}' \
  | python3 skills/bill-split/scripts/bill_split.py
# transfers: C -> A 45.00, B -> A 15.00  (2 transfers, everyone square)
```

Every script also works standalone from the command line — try `--help`.

## Tests

```bash
python3 -m unittest discover tests
```

18 tests with hand-checked expected values (e.g. 100,000 at 6% over 30
years = 599.55/month; an unused 15/month subscription plus an unused
120/year one = 300/year of waste).

## Disclaimer

These skills are **estimating aids**. Loan figures assume a fixed-rate
amortising loan with no fees, taxes, insurance or early-repayment
penalties; rent-vs-buy results depend entirely on the appreciation, cost
and horizon assumptions you feed in. Nothing here is financial advice —
confirm figures with your lender or adviser before signing anything.

## Related

- [civil-engineering-skills](https://github.com/TT88990/civil-engineering-skills)
  — the same idea for site engineers: quantity takeoff, concrete, rebar,
  BOQs and site paperwork.

## License

MIT — see [LICENSE](LICENSE).
