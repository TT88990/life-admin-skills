#!/usr/bin/env python3
"""Warranty tracker: what is still covered, what expires soon.

Input (stdin, JSON): {"items": [{"name": "Fridge", "purchase_date":
"2025-01-15", "warranty_months": 24, "price": 1200}, ...]}.
Currency-agnostic. Pair with expiry-calendar to get .ics reminders.
"""
import argparse, json, sys
from datetime import date

def add_months(d, months):
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    day = min(d.day, [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28,
                      31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    return date(y, m, day)

def track(items, today, warn_days=30):
    if not isinstance(items, list) or not items:
        raise ValueError("input must be {\"items\": [ ... ]} with at least one item")
    if warn_days < 0: raise ValueError("warn-days must be >= 0")
    rows = []
    for it in items:
        if not isinstance(it, dict) or "name" not in it or "purchase_date" not in it \
                or "warranty_months" not in it:
            raise ValueError(f"each item needs name, purchase_date, warranty_months, got {it!r}")
        bought = date.fromisoformat(str(it["purchase_date"]))
        months = int(it["warranty_months"])
        if months < 0: raise ValueError("warranty_months must be >= 0")
        if bought > today: raise ValueError(f"{it['name']}: purchase_date is in the future")
        expires = add_months(bought, months)
        days_left = (expires - today).days
        status = "expired" if days_left < 0 else \
                 "expiring_soon" if days_left <= warn_days else "covered"
        rows.append({"name": str(it["name"]), "purchase_date": bought.isoformat(),
                     "warranty_months": months, "expires": expires.isoformat(),
                     "days_left": days_left, "status": status,
                     "price": float(it.get("price", 0))})
    rows.sort(key=lambda r: r["days_left"])
    return {"today": today.isoformat(), "warn_days": warn_days, "items": rows,
            "covered_count": sum(1 for r in rows if r["status"] == "covered"),
            "expiring_soon": [r["name"] for r in rows if r["status"] == "expiring_soon"],
            "expired": [r["name"] for r in rows if r["status"] == "expired"],
            "value_expiring_soon": round(sum(r["price"] for r in rows
                                             if r["status"] == "expiring_soon"), 2)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"items":[{"name":"Fridge","purchase_date":"2025-01-15",'
               '"warranty_months":24,"price":1200}]}\' | python3 warranty.py --warn-days 60')
    p.add_argument("--today", help="reference date YYYY-MM-DD (default today)")
    p.add_argument("--warn-days", type=int, default=30,
                   help="flag warranties expiring within this many days")
    a = p.parse_args()
    try:
        today = date.fromisoformat(a.today) if a.today else date.today()
        data = json.load(sys.stdin)
        items = data["items"] if isinstance(data, dict) else data
        print(json.dumps(track(items, today, a.warn_days), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe {{\"items\":[{{\"name\":\"Fridge\",\"purchase_date\":"
              f"\"2025-01-15\",\"warranty_months\":24}}]}} on stdin.", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
