#!/usr/bin/env python3
"""Decision scorer: weighted scoring of options against criteria.

Input (stdin, JSON): {"criteria": [{"name": "price", "weight": 2}, ...],
"options": [{"name": "X", "scores": {"price": 10, ...}}, ...]}
Scores are 0-10 (10 = best, so score cheapness not price). Weights are
normalised, so only their ratios matter.
"""
import argparse, json, sys

def score(data):
    criteria, options = data["criteria"], data["options"]
    if not criteria or not options:
        raise ValueError("need at least one criterion and one option")
    weights = {}
    for c in criteria:
        w = float(c["weight"])
        if w < 0: raise ValueError("weights must be >= 0")
        if c["name"] in weights: raise ValueError(f"duplicate criterion {c['name']!r}")
        weights[c["name"]] = w
    total_w = sum(weights.values())
    if total_w <= 0: raise ValueError("weights must sum to more than 0")
    ranked = []
    for opt in options:
        contributions, weighted = {}, 0.0
        for name, w in weights.items():
            if name not in opt["scores"]:
                raise ValueError(f"option {opt['name']!r} is missing a score for {name!r}")
            s = float(opt["scores"][name])
            if not 0 <= s <= 10: raise ValueError("scores must be between 0 and 10")
            contributions[name] = round(w / total_w * s, 4)
            weighted += w * s
        ranked.append({"name": opt["name"],
                       "weighted_score_out_of_10": round(weighted / total_w, 4),
                       "contributions": contributions})
    ranked.sort(key=lambda r: -r["weighted_score_out_of_10"])
    for i, r in enumerate(ranked, 1): r["rank"] = i
    return {"criteria_weights_normalised":
                {k: round(v / total_w, 4) for k, v in weights.items()},
            "ranking": ranked, "winner": ranked[0]["name"]}

def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"criteria":[{"name":"price","weight":2}],"options":[{"name":"X","scores":{"price":8}}]}\' | python3 decision.py').parse_args()
    try:
        print(json.dumps(score(json.load(sys.stdin)), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: scores are 0-10 (10=best); every option needs a score per criterion.", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
