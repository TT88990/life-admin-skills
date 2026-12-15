#!/usr/bin/env python3
"""Document checklist: application paperwork status and expiry warnings.

Input (stdin, JSON): {"purpose": "Visa application", "items": [
{"name": "Passport", "required": true, "have": true, "copies": 2,
 "expiry": "2027-01-15", "min_validity_months": 6}, ...]}.
Country-agnostic: you supply the list your authority asks for; the script
checks completeness and whether documents stay valid long enough.
"""
import argparse, json, sys
from datetime import date

def add_months(d, months):
    y = d.year + (d.month - 1 + months) // 12
    m = (d.month - 1 + months) % 12 + 1
    day = min(d.day, [31, 29 if y % 4 == 0 and (y % 100 or y % 400 == 0) else 28,
                      31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    return date(y, m, day)

def checklist(data, today):
    items = data.get("items") if isinstance(data, dict) else data
    if not isinstance(items, list) or not items:
        raise ValueError("input must be {\"items\": [ ... ]} with at least one item")
    rows, problems = [], []
    for it in items:
        if not isinstance(it, dict) or "name" not in it:
            raise ValueError(f"each item needs a name, got {it!r}")
        required = bool(it.get("required", True))
        have = bool(it.get("have", False))
        copies = int(it.get("copies", 1))
        if copies < 0: raise ValueError("copies must be >= 0")
        expiry = date.fromisoformat(str(it["expiry"])) if it.get("expiry") else None
        min_valid = float(it.get("min_validity_months", 0))
        status = "ready"
        if required and not have: status = "missing"
        elif expiry and expiry < today: status = "expired"
        elif expiry and min_valid and expiry < add_months(today, round(min_valid)):
            status = "validity_too_short"
        elif not have: status = "optional_missing"
        if status in ("missing", "expired", "validity_too_short"):
            problems.append({"name": str(it["name"]), "problem": status})
        rows.append({"name": str(it["name"]), "required": required, "have": have,
                     "copies_needed": copies,
                     "expiry": expiry.isoformat() if expiry else None,
                     "days_until_expiry": (expiry - today).days if expiry else None,
                     "status": status})
    required_rows = [r for r in rows if r["required"]]
    ready = sum(1 for r in required_rows if r["status"] == "ready")
    return {"purpose": data.get("purpose") if isinstance(data, dict) else None,
            "today": today.isoformat(), "items": rows,
            "required_ready": f"{ready}/{len(required_rows)}",
            "ready_to_submit": not problems, "problems": problems}

def to_markdown(out):
    lines = [f"# Document checklist — {out['purpose'] or 'application'}",
             f"Required ready: {out['required_ready']} · "
             f"{'Ready to submit' if out['ready_to_submit'] else 'NOT ready'}", ""]
    for r in out["items"]:
        box = "x" if r["status"] == "ready" else " "
        extra = f" ×{r['copies_needed']} copies" if r["copies_needed"] > 1 else ""
        exp = f" (expires {r['expiry']})" if r["expiry"] else ""
        lines.append(f"- [{box}] {r['name']}{extra}{exp} — {r['status']}")
    return "\n".join(lines) + "\n"

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"purpose":"Visa","items":[{"name":"Passport","have":true,'
               '"expiry":"2027-01-15","min_validity_months":6}]}\' | python3 documents.py --format markdown')
    p.add_argument("--today", help="reference date YYYY-MM-DD (default today)")
    p.add_argument("--format", choices=["json", "markdown"], default="json")
    a = p.parse_args()
    try:
        today = date.fromisoformat(a.today) if a.today else date.today()
        out = checklist(json.load(sys.stdin), today)
        print(to_markdown(out) if a.format == "markdown" else json.dumps(out, indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe {{\"items\":[{{\"name\":\"Passport\",\"have\":true}}]}} on stdin.",
              file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
