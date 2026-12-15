#!/usr/bin/env python3
"""Salary offer compare: total compensation and effective hourly value.

Input (stdin, JSON): {"offers": [{"name": "A", "base_annual": 60000,
"bonus_pct": 10, "equity_annual": 5000, "benefits_annual": 3000,
"leave_days": 20, "weekly_hours": 40, "commute_minutes_daily": 60,
"remote_days_per_week": 2}, ...]}. Only name and base_annual are required.
Currency-agnostic; no country's tax law is modelled (compare gross, or
feed in after-tax figures yourself).
"""
import argparse, json, sys

def compare(offers, workdays_per_year=260, weeks_per_year=52):
    if not isinstance(offers, list) or not offers:
        raise ValueError("input must be {\"offers\": [ ... ]} with at least one offer")
    if workdays_per_year <= 0 or weeks_per_year <= 0:
        raise ValueError("workdays/weeks per year must be > 0")
    rows = []
    for o in offers:
        if not isinstance(o, dict) or "name" not in o or "base_annual" not in o:
            raise ValueError(f"each offer needs name and base_annual, got {o!r}")
        base = float(o["base_annual"])
        if base < 0: raise ValueError("base_annual must be >= 0")
        bonus = base * float(o.get("bonus_pct", 0)) / 100 + float(o.get("bonus_annual", 0))
        equity = float(o.get("equity_annual", 0))
        benefits = float(o.get("benefits_annual", 0))
        leave = float(o.get("leave_days", 0))
        weekly_hours = float(o.get("weekly_hours", 40))
        commute_min = float(o.get("commute_minutes_daily", 0))
        remote = float(o.get("remote_days_per_week", 0))
        if min(bonus, equity, benefits, leave, commute_min) < 0:
            raise ValueError("bonus/equity/benefits/leave/commute must be >= 0")
        if weekly_hours <= 0: raise ValueError("weekly_hours must be > 0")
        if not 0 <= remote <= 7: raise ValueError("remote_days_per_week must be 0-7")
        total = base + bonus + equity + benefits
        worked_days = max(workdays_per_year - leave, 1)
        office_days = worked_days * max(5 - remote, 0) / 5
        work_hours = weekly_hours * weeks_per_year * worked_days / workdays_per_year
        commute_hours = commute_min / 60 * office_days
        rows.append({
            "name": str(o["name"]), "base_annual": round(base, 2),
            "bonus_annual": round(bonus, 2), "equity_annual": round(equity, 2),
            "benefits_annual": round(benefits, 2),
            "total_compensation": round(total, 2),
            "monthly_equivalent": round(total / 12, 2),
            "leave_days": leave, "worked_days_per_year": round(worked_days, 1),
            "commute_hours_per_year": round(commute_hours, 1),
            "effective_hourly_excl_commute": round(total / work_hours, 2),
            "effective_hourly_incl_commute": round(total / (work_hours + commute_hours), 2),
        })
    by_total = sorted(rows, key=lambda r: -r["total_compensation"])
    by_hourly = sorted(rows, key=lambda r: -r["effective_hourly_incl_commute"])
    return {"offers": rows,
            "best_by_total_compensation": by_total[0]["name"],
            "best_by_effective_hourly_incl_commute": by_hourly[0]["name"],
            "assumptions": {"workdays_per_year": workdays_per_year,
                            "weeks_per_year": weeks_per_year,
                            "taxes": "not modelled — gross figures as supplied"}}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"offers":[{"name":"A","base_annual":60000,"bonus_pct":10},'
               '{"name":"B","base_annual":65000,"remote_days_per_week":5}]}\' | python3 offer.py')
    p.add_argument("--workdays-per-year", type=float, default=260,
                   help="paid workdays before leave (default 260 = 52x5)")
    p.add_argument("--weeks-per-year", type=float, default=52)
    a = p.parse_args()
    try:
        data = json.load(sys.stdin)
        offers = data["offers"] if isinstance(data, dict) else data
        print(json.dumps(compare(offers, a.workdays_per_year, a.weeks_per_year), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe JSON like {{\"offers\":[{{\"name\":\"A\",\"base_annual\":60000}}]}} on stdin.",
              file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
