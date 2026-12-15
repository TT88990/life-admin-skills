#!/usr/bin/env python3
"""Grocery budget: basket total, category split and where to cut.

Input (stdin, JSON): {"items": [{"name": "Rice 5kg", "qty": 1,
"unit_price": 18, "category": "staples", "essential": true}, ...]}.
Currency-agnostic; prices are whatever you paid or saw on the shelf.
"""
import argparse, json, sys

def budget(items, budget_amount=None, people=1, days=None):
    if not isinstance(items, list) or not items:
        raise ValueError("input must be {\"items\": [ ... ]} with at least one item")
    if people <= 0: raise ValueError("people must be > 0")
    if days is not None and days <= 0: raise ValueError("days must be > 0")
    rows, by_cat = [], {}
    for it in items:
        if not isinstance(it, dict) or "name" not in it or "unit_price" not in it:
            raise ValueError(f"each item needs name and unit_price, got {it!r}")
        qty, price = float(it.get("qty", 1)), float(it["unit_price"])
        if qty <= 0 or price < 0: raise ValueError("qty must be > 0, unit_price >= 0")
        line = qty * price
        cat = str(it.get("category", "other"))
        by_cat[cat] = by_cat.get(cat, 0.0) + line
        rows.append({"name": str(it["name"]), "qty": qty, "unit_price": price,
                     "category": cat, "essential": bool(it.get("essential", True)),
                     "line_total": round(line, 2)})
    total = sum(r["line_total"] for r in rows)
    non_essential = sorted((r for r in rows if not r["essential"]),
                           key=lambda r: -r["line_total"])
    out = {"items": rows, "item_count": len(rows), "total": round(total, 2),
           "by_category": {k: round(v, 2) for k, v in
                           sorted(by_cat.items(), key=lambda x: -x[1])},
           "essential_total": round(sum(r["line_total"] for r in rows if r["essential"]), 2),
           "non_essential_total": round(sum(r["line_total"] for r in non_essential), 2),
           "per_person": round(total / people, 2)}
    if days:
        out["per_person_per_day"] = round(total / people / days, 2)
        out["days"] = days
    if budget_amount is not None:
        if budget_amount < 0: raise ValueError("budget must be >= 0")
        over = round(total - budget_amount, 2)
        out["budget"] = budget_amount
        out["over_budget_by"] = over if over > 0 else 0.0
        out["within_budget"] = over <= 0
        cuts, saved = [], 0.0
        for r in non_essential:  # biggest non-essentials first
            if saved >= over: break
            cuts.append(r["name"]); saved += r["line_total"]
        out["suggested_cuts"] = cuts if over > 0 else []
        out["cuts_would_save"] = round(saved, 2) if over > 0 else 0.0
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"items":[{"name":"Rice","unit_price":18},'
               '{"name":"Snacks","unit_price":12,"essential":false}]}\' | '
               'python3 grocery.py --budget 25 --people 2 --days 7')
    p.add_argument("--budget", type=float, help="budget for this basket")
    p.add_argument("--people", type=float, default=1)
    p.add_argument("--days", type=float, help="days this basket should last")
    a = p.parse_args()
    try:
        data = json.load(sys.stdin)
        items = data["items"] if isinstance(data, dict) else data
        print(json.dumps(budget(items, a.budget, a.people, a.days), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe {{\"items\":[{{\"name\":\"Rice\",\"unit_price\":18}}]}} on stdin.",
              file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
