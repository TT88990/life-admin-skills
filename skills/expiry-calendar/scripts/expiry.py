#!/usr/bin/env python3
"""Expiry calendar: turn expiry/renewal dates into an .ics calendar file.

Input (stdin, JSON): [{"name": "Passport", "expiry": "2027-01-15",
"remind_days_before": 30}, ...]. Default output is iCalendar text with an
all-day event and a reminder alarm per item; --format json instead lists
items sorted by expiry with days remaining relative to --today.
"""
import argparse, json, re, sys
from datetime import date, timedelta

def parse_items(data):
    if not isinstance(data, list) or not data:
        raise ValueError("input must be a non-empty JSON list")
    items = []
    for it in data:
        try: expiry = date.fromisoformat(str(it["expiry"]))
        except (KeyError, ValueError): raise ValueError(f"item {it.get('name','?')!r}: expiry must be YYYY-MM-DD")
        remind = int(it.get("remind_days_before", 7))
        if remind < 0: raise ValueError("remind_days_before must be >= 0")
        items.append({"name": str(it["name"]), "expiry": expiry,
                      "remind_days_before": remind})
    return sorted(items, key=lambda x: x["expiry"])

def escape(text):
    return text.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,") \
               .replace("\n", "\\n")

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "item"

def to_ics(items, dtstamp):
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0",
             "PRODID:-//life-admin-skills//expiry-calendar//EN"]
    for it in items:
        d = it["expiry"]
        lines += ["BEGIN:VEVENT",
                  f"UID:{slug(it['name'])}-{d.isoformat()}@life-admin-skills",
                  f"DTSTAMP:{dtstamp}",
                  f"DTSTART;VALUE=DATE:{d:%Y%m%d}",
                  f"DTEND;VALUE=DATE:{d + timedelta(days=1):%Y%m%d}",
                  f"SUMMARY:{escape(it['name'])} expires",
                  "BEGIN:VALARM", "ACTION:DISPLAY",
                  f"DESCRIPTION:{escape(it['name'])} expires on {d.isoformat()}",
                  f"TRIGGER:-P{it['remind_days_before']}D",
                  "END:VALARM", "END:VEVENT"]
    lines.append("END:VCALENDAR")
    return "\r\n".join(lines) + "\r\n"

def to_json(items, today):
    return {"today": today.isoformat(), "items": [
        {"name": it["name"], "expiry": it["expiry"].isoformat(),
         "remind_days_before": it["remind_days_before"],
         "days_until_expiry": (it["expiry"] - today).days,
         "expired": it["expiry"] < today} for it in items]}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'[{"name":"Passport","expiry":"2027-01-15","remind_days_before":30}]\' | python3 expiry.py --output reminders.ics')
    p.add_argument("--format", choices=["ics", "json"], default="ics")
    p.add_argument("--today", help="reference date YYYY-MM-DD (json format)")
    p.add_argument("--output", help="write .ics to this file instead of stdout")
    a = p.parse_args()
    try:
        items = parse_items(json.load(sys.stdin))
        if a.format == "json":
            today = date.fromisoformat(a.today) if a.today else date.today()
            print(json.dumps(to_json(items, today), indent=2))
        else:
            from datetime import datetime, timezone
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
            ics = to_ics(items, stamp)
            if a.output:
                with open(a.output, "w", newline="") as f: f.write(ics)
                print(json.dumps({"written": a.output, "events": len(items)}))
            else:
                sys.stdout.write(ics)
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
