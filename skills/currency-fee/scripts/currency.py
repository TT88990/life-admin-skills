#!/usr/bin/env python3
"""Currency conversion fee: what an exchange actually costs you.

Compares the rate you are offered against the mid-market rate, plus any
fixed/percentage fees, and reports the true loss. Works for any currency
pair and for remittances, card spending and cash exchange alike.
"""
import argparse, json, sys

def convert(amount, mid_rate, offered_rate, fixed_fee=0.0, fee_pct=0.0,
            fee_in_source=True):
    if amount <= 0: raise ValueError("amount must be > 0")
    if mid_rate <= 0 or offered_rate <= 0: raise ValueError("rates must be > 0")
    if fixed_fee < 0 or not 0 <= fee_pct < 100:
        raise ValueError("fixed fee >= 0 and fee pct 0-99 required")
    pct_fee = amount * fee_pct / 100
    if fee_in_source:
        converted_base = amount - fixed_fee - pct_fee
        if converted_base < 0: raise ValueError("fees exceed the amount")
        received = converted_base * offered_rate
        fees_source = fixed_fee + pct_fee
    else:
        received = amount * offered_rate - fixed_fee - amount * offered_rate * fee_pct / 100
        if received < 0: raise ValueError("fees exceed the converted amount")
        fees_source = (amount * offered_rate - received) / mid_rate
    at_mid = amount * mid_rate
    loss_target = at_mid - received
    return {"amount": amount, "mid_market_rate": mid_rate,
            "offered_rate": offered_rate,
            "rate_markup_pct": round((1 - offered_rate / mid_rate) * 100, 3),
            "fees_in_source_currency": round(fees_source, 2),
            "received": round(received, 2),
            "received_at_mid_market": round(at_mid, 2),
            "total_loss_vs_mid_market": round(loss_target, 2),
            "total_loss_pct": round(loss_target / at_mid * 100, 3) if at_mid else 0.0,
            "effective_rate": round(received / amount, 6)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example (1,000 at mid 4.70, offered 4.55, 15 fixed fee):\n"
               "  python3 currency.py --amount 1000 --mid-rate 4.70 --offered-rate 4.55 --fixed-fee 15")
    p.add_argument("--amount", type=float, required=True, help="source amount you hand over")
    p.add_argument("--mid-rate", type=float, required=True,
                   help="mid-market rate (target units per 1 source unit)")
    p.add_argument("--offered-rate", type=float, required=True,
                   help="rate actually offered to you, same direction")
    p.add_argument("--fixed-fee", type=float, default=0.0)
    p.add_argument("--fee-pct", type=float, default=0.0, help="percentage fee")
    p.add_argument("--fee-in-target", action="store_true",
                   help="fees are deducted from the received amount, not the source")
    a = p.parse_args()
    try:
        print(json.dumps(convert(a.amount, a.mid_rate, a.offered_rate, a.fixed_fee,
                                 a.fee_pct, not a.fee_in_target), indent=2))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
