#!/usr/bin/env python3
"""Habit streaks from a list of dates the habit was done.

Input: --dates 2026-12-10,2026-12-11,... or stdin JSON
{"dates": [...], "today": "2026-12-15"}. Current streak counts back from
today, or from yesterday if today is not done yet (streak still alive).
"""
import argparse, json, sys
from datetime import date, timedelta

def streaks(dates, today):
    done = sorted({date.fromisoformat(str(d)) for d in dates})
    if not done: raise ValueError("no dates given")
    if done[-1] > today: raise ValueError("dates must not be in the future")
    longest = run = 1
    for prev, cur in zip(done, done[1:]):
        run = run + 1 if cur - prev == timedelta(days=1) else 1
        longest = max(longest, run)
    done_set = set(done)
    anchor = today if today in done_set else today - timedelta(days=1)
    current = 0
    while anchor in done_set:
        current += 1
        anchor -= timedelta(days=1)
    span_days = (today - done[0]).days + 1
    return {"today": today.isoformat(), "done_today": today in done_set,
            "current_streak_days": current, "longest_streak_days": longest,
            "total_days_done": len(done), "first_date": done[0].isoformat(),
            "last_date": done[-1].isoformat(),
            "completion_rate_since_first_pct": round(len(done) / span_days * 100, 1)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python3 streak.py --dates 2026-12-13,2026-12-14,2026-12-15 --today 2026-12-15")
    p.add_argument("--dates", help="comma-separated YYYY-MM-DD list")
    p.add_argument("--today", help="reference date YYYY-MM-DD (default: today)")
    a = p.parse_args()
    try:
        if a.dates:
            dates = [d.strip() for d in a.dates.split(",") if d.strip()]
            today = date.fromisoformat(a.today) if a.today else date.today()
        else:
            data = json.load(sys.stdin)
            dates = data["dates"]
            today = date.fromisoformat(a.today or data.get("today") or date.today().isoformat())
        print(json.dumps(streaks(dates, today), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: dates are YYYY-MM-DD, comma-separated or JSON {{\"dates\":[...]}}.", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
