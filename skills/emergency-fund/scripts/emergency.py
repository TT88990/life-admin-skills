#!/usr/bin/env python3
"""Emergency fund: target size and how long saving to it takes.

Give essential monthly expenses (one figure, or itemised via stdin JSON
{"expenses": {"rent": 800, "food": 400, ...}}), months of cover wanted,
what you already have and what you can save monthly. Currency-agnostic.
"""
import argparse, json, sys

def fund(monthly_expenses, months_cover, current=0.0, monthly_saving=0.0,
         annual_rate_pct=0.0):
    if monthly_expenses <= 0: raise ValueError("monthly expenses must be > 0")
    if months_cover <= 0: raise ValueError("months of cover must be > 0")
    if current < 0 or monthly_saving < 0: raise ValueError("current/saving must be >= 0")
    target = monthly_expenses * months_cover
    gap = max(target - current, 0.0)
    r = annual_rate_pct / 100 / 12
    balance, months = current, 0
    while balance < target and months < 1200:
        if monthly_saving == 0 and r <= 0:
            months = None; break
        months += 1
        balance = balance * (1 + r) + monthly_saving
    return {"essential_monthly_expenses": round(monthly_expenses, 2),
            "months_of_cover_wanted": months_cover,
            "target": round(target, 2), "current": round(current, 2),
            "gap": round(gap, 2),
            "cover_you_have_now_months": round(current / monthly_expenses, 2),
            "monthly_saving": monthly_saving,
            "months_to_target": months,
            "years_to_target": round(months / 12, 2) if months is not None else None,
            "saving_needed_for_12_months": round(gap / 12, 2) if gap else 0.0,
            "saving_needed_for_24_months": round(gap / 24, 2) if gap else 0.0}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  python3 emergency.py --monthly-expenses 2000 --months-cover 6 "
               "--current 3000 --monthly-saving 500\n"
               "  echo '{\"expenses\":{\"rent\":800,\"food\":400}}' | python3 emergency.py --months-cover 3")
    p.add_argument("--monthly-expenses", type=float,
                   help="essential monthly spend (or pipe itemised JSON on stdin)")
    p.add_argument("--months-cover", type=float, default=6,
                   help="months of expenses to cover (default 6; 3 is a common starter)")
    p.add_argument("--current", type=float, default=0.0, help="already saved")
    p.add_argument("--monthly-saving", type=float, default=0.0)
    p.add_argument("--annual-rate-pct", type=float, default=0.0,
                   help="interest earned on the fund, %%/yr")
    a = p.parse_args()
    try:
        expenses = a.monthly_expenses
        if expenses is None:
            data = json.load(sys.stdin)
            items = data["expenses"] if isinstance(data, dict) else data
            expenses = sum(float(v) for v in items.values()) if isinstance(items, dict) \
                else sum(float(i["amount"]) for i in items)
        print(json.dumps(fund(expenses, a.months_cover, a.current,
                              a.monthly_saving, a.annual_rate_pct), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pass --monthly-expenses or pipe {{\"expenses\":{{\"rent\":800}}}}.",
              file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
