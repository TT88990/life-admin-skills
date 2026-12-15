#!/usr/bin/env python3
"""Timezone planner: find meeting times that work across time zones.

Scans a day in 30-minute steps (UTC) and reports the windows where every
zone is inside the acceptable local hours, plus each zone's local time.
Uses the IANA database via zoneinfo, so daylight saving is handled.
"""
import argparse, json, sys
from datetime import date, datetime, time, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

def plan(zones, day, start_hour=9, end_hour=17, step_minutes=30):
    if len(zones) < 2: raise ValueError("give at least two --zones")
    if not 0 <= start_hour < end_hour <= 24:
        raise ValueError("need 0 <= start-hour < end-hour <= 24")
    if step_minutes <= 0 or 1440 % step_minutes:
        raise ValueError("step-minutes must divide 1440 (e.g. 15, 30, 60)")
    try:
        tz = [ZoneInfo(z) for z in zones]
    except ZoneInfoNotFoundError as e:
        raise ValueError(f"unknown timezone {e}; use IANA names like Asia/Kuala_Lumpur, Europe/London")
    base = datetime.combine(day, time(0, 0), tzinfo=timezone.utc)
    good = []
    for i in range(1440 // step_minutes):
        t = base + timedelta(minutes=i * step_minutes)
        locals_ = [t.astimezone(z) for z in tz]
        if all(start_hour <= lt.hour + lt.minute / 60 < end_hour for lt in locals_):
            good.append((t, locals_))
    windows = []
    for t, locals_ in good:
        if windows and t - windows[-1]["_last"] == timedelta(minutes=step_minutes):
            windows[-1]["_last"] = t
            windows[-1]["utc_end"] = (t + timedelta(minutes=step_minutes)).strftime("%H:%M")
        else:
            windows.append({"utc_start": t.strftime("%H:%M"),
                            "utc_end": (t + timedelta(minutes=step_minutes)).strftime("%H:%M"),
                            "_last": t,
                            "local_start_times": {z: lt.strftime("%a %H:%M")
                                                  for z, lt in zip(zones, locals_)}})
    for w in windows: del w["_last"]
    offsets = {}
    for z, zone in zip(zones, tz):
        noon = datetime.combine(day, time(12, 0), tzinfo=zone)
        offsets[z] = noon.strftime("UTC%z")
    return {"date": day.isoformat(), "zones": zones, "utc_offsets_at_noon": offsets,
            "acceptable_local_hours": f"{start_hour:02d}:00-{end_hour:02d}:00",
            "overlap_windows_utc": windows,
            "has_overlap": bool(windows)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python3 timezones.py --zones Asia/Kuala_Lumpur,Europe/London,America/New_York "
               "--date 2026-12-15")
    p.add_argument("--zones", required=True, help="comma-separated IANA zone names")
    p.add_argument("--date", help="YYYY-MM-DD (default today, UTC)")
    p.add_argument("--start-hour", type=int, default=9, help="earliest acceptable local hour")
    p.add_argument("--end-hour", type=int, default=17, help="latest acceptable local hour (exclusive)")
    p.add_argument("--step-minutes", type=int, default=30)
    a = p.parse_args()
    try:
        day = date.fromisoformat(a.date) if a.date else datetime.now(timezone.utc).date()
        zones = [z.strip() for z in a.zones.split(",") if z.strip()]
        print(json.dumps(plan(zones, day, a.start_hour, a.end_hour, a.step_minutes), indent=2))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
