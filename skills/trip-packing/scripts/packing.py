#!/usr/bin/env python3
"""Trip packing list by days, people and climate.

Deterministic rules of thumb (per person unless marked shared): underwear
and socks one per day, tops one per two days, bottoms one per three days.
With laundry access, clothing is capped at a 5-day supply.
"""
import argparse, json, math, sys

CLIMATES = ("hot", "mild", "cold", "rainy")

def packing(days, people, climate="mild", laundry=False):
    if days <= 0 or people <= 0: raise ValueError("days and people must be > 0")
    if days > 365 or people > 100: raise ValueError("days/people look too large; check inputs")
    if climate not in CLIMATES:
        raise ValueError(f"climate must be one of {CLIMATES}")
    clothes_days = min(days, 5) if laundry else days
    per_person = {
        "underwear": clothes_days,
        "pairs of socks": clothes_days,
        "tops / t-shirts": math.ceil(clothes_days / 2),
        "bottoms (trousers/shorts/skirts)": math.ceil(clothes_days / 3),
        "sleepwear": 1,
        "comfortable walking shoes (worn)": 1,
        "toothbrush": 1,
    }
    if climate == "hot":
        per_person.update({"swimwear": 1, "sun hat": 1, "sandals": 1})
    elif climate == "mild":
        per_person.update({"light jacket": 1})
    elif climate == "cold":
        per_person.update({"thermal base layers": math.ceil(clothes_days / 2),
                           "warm jacket": 1, "gloves": 1, "warm hat": 1,
                           "scarf": 1})
    elif climate == "rainy":
        per_person.update({"waterproof jacket": 1, "umbrella": 1,
                           "spare pair of shoes": 1})
    shared = {"phone charger": 1, "power bank": 1, "toiletries bag": 1,
              "first-aid / medication": 1, "travel documents": 1}
    if climate == "hot": shared["sunscreen"] = 1
    if climate == "rainy": shared["dry bags / zip pouches"] = 1
    return {"days": days, "people": people, "climate": climate,
            "laundry": laundry, "clothing_days_packed": clothes_days,
            "per_person": per_person,
            "totals_for_group": {k: v * people for k, v in per_person.items()},
            "shared_items": shared}

def to_markdown(out):
    lines = [f"# Packing list — {out['days']} days, {out['people']} people, "
             f"{out['climate']}" + (" (laundry: 5-day clothing cap)" if out["laundry"] else ""),
             "", "## Per person"]
    lines += [f"- [ ] {k} × {v}" for k, v in out["per_person"].items()]
    lines += ["", "## Shared"]
    lines += [f"- [ ] {k} × {v}" for k, v in out["shared_items"].items()]
    return "\n".join(lines) + "\n"

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python3 packing.py --days 7 --people 2 --climate hot --format markdown")
    p.add_argument("--days", type=int, required=True, help="trip length in days")
    p.add_argument("--people", type=int, default=1, help="group size (default 1)")
    p.add_argument("--climate", choices=CLIMATES, default="mild")
    p.add_argument("--laundry", action="store_true",
                   help="laundry access: cap clothing at a 5-day supply")
    p.add_argument("--format", choices=["json", "markdown"], default="json")
    a = p.parse_args()
    try:
        out = packing(a.days, a.people, a.climate, a.laundry)
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)
    print(to_markdown(out) if a.format == "markdown" else json.dumps(out, indent=2))

if __name__ == "__main__":
    main()
