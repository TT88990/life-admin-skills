#!/usr/bin/env python3
"""Bill split: who owes whom, settled with at most n-1 transfers.

Input (stdin, JSON): {"people": ["A","B","C"], "expenses": [
  {"payer": "A", "amount": 90, "split_between": ["A","B","C"]}]}
split_between may be omitted to split among everyone. A bare list of
expenses is also accepted (people are then inferred). Currency-agnostic.
"""
import argparse, json, sys

def settle(data):
    if isinstance(data, list):
        data = {"expenses": data}
    if not isinstance(data, dict): raise ValueError("input must be a JSON object or list of expenses")
    expenses = data.get("expenses", [])
    if not isinstance(expenses, list): raise ValueError("expenses must be a list")
    people = list(data.get("people", []))
    for e in expenses:
        for name in [e["payer"], *e.get("split_between", [])]:
            if name not in people: people.append(name)
    if not people or not expenses:
        raise ValueError("need at least one person and one expense")
    balance = {p: 0.0 for p in people}   # positive = is owed money
    for e in expenses:
        amount = float(e["amount"])
        if amount < 0: raise ValueError("amount must be >= 0")
        split = e.get("split_between") or people
        share = amount / len(split)
        balance[e["payer"]] += amount
        for name in split: balance[name] -= share
    balance = {p: round(b, 2) for p, b in balance.items()}
    # Greedy: largest debtor pays largest creditor -> at most n-1 transfers.
    debtors = sorted(([p, -b] for p, b in balance.items() if b < -0.005),
                     key=lambda x: -x[1])
    creditors = sorted(([p, b] for p, b in balance.items() if b > 0.005),
                       key=lambda x: -x[1])
    transfers = []
    i = j = 0
    while i < len(debtors) and j < len(creditors):
        pay = round(min(debtors[i][1], creditors[j][1]), 2)
        if pay > 0:
            transfers.append({"from": debtors[i][0], "to": creditors[j][0],
                              "amount": pay})
        debtors[i][1] = round(debtors[i][1] - pay, 2)
        creditors[j][1] = round(creditors[j][1] - pay, 2)
        if debtors[i][1] <= 0.005: i += 1
        if creditors[j][1] <= 0.005: j += 1
    return {"people": people,
            "total_spent": round(sum(float(e["amount"]) for e in expenses), 2),
            "net_balances": balance, "transfers": transfers,
            "transfer_count": len(transfers)}

def main():
    argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='Example:\n  echo \'{"people":["A","B"],"expenses":[{"payer":"A","amount":50}]}\' | python3 bill_split.py').parse_args()
    try:
        print(json.dumps(settle(json.load(sys.stdin)), indent=2))
    except (ValueError, KeyError, TypeError, json.JSONDecodeError) as e:
        print(f"error: {e}\nHint: pipe JSON like {{\"people\":[\"A\",\"B\"],\"expenses\":[{{\"payer\":\"A\",\"amount\":50}}]}} on stdin.", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
