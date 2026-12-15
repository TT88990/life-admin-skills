#!/usr/bin/env python3
"""Subscription audit: annualise a list of subscriptions and total the waste.

Input (stdin, JSON): [{"name": "Video", "amount": 15, "period": "monthly",
"used": false}, ...]. Periods: daily, weekly, monthly, quarterly, yearly.
Currency-agnostic; do not mix currencies in one list.
"""
import argparse, json, sys

PER_YEAR = {"daily": 365, "weekly": 52, "monthly": 12, "quarterly": 4, "yearly": 1}

def audit(items):
    if not isinstance(items, list) or not items:
        raise ValueError("input must be a non-empty JSON list")
    rows = []
    for it in items:
        period = str(it.get("period", "monthly")).lower()
        if period not in PER_YEAR:
            raise ValueError(f"period must be one of {sorted(PER_YEAR)}, got {period!r}")
        if not isinstance(it, dict) or "amount" not in it: raise ValueError(f"each subscription needs amount, got {it!r}")
        amount = float(it["amount"])
        if amount < 0: raise ValueError("amount must be >= 0")
        annual = amount * PER_YEAR[period]
        rows.append({"name": str(it.get("name", "?")), "amount": amount,
                     "period": period, "used": bool(it.get("used", True)),
                     "annual_cost": round(annual, 2),
                     "monthly_equivalent": round(annual / 12, 2)})
    rows.sort(key=lambda r: -r["annual_cost"])
    total = sum(r["annual_cost"] for r in rows)
    waste = sum(r["annual_cost"] for r in rows if not r["used"])
    return {"subscriptions": rows, "count": len(rows),
            "total_annual_cost": round(total, 2),
            "total_monthly_equivalent": round(total / 12, 2),
            "unused_annual_waste": round(waste, 2),
            "unused_monthly_waste": round(waste / 12, 2),
            "waste_pct_of_total": round(waste / total * 100, 1) if total else 0.0,
            "cancel_candidates": [r["name"] for r in rows if not r["used"]]}

def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'[{"name":"Video","amount":15,"period":"monthly","used":false}]\' | python3 subscriptions.py').parse_args()
    try:
        print(json.dumps(audit(json.load(sys.stdin)), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe a JSON list like [{{\"name\":\"Video\",\"amount\":15,\"period\":\"monthly\",\"used\":false}}].", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
