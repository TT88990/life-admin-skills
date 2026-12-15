#!/usr/bin/env python3
"""Loan cost: monthly payment, total interest, early-repayment saving.

Standard amortising loan, monthly compounding. Currency-agnostic: all
amounts are in whatever currency the principal is given in. Fees, taxes
and insurance are not included unless folded into the principal/rate.
"""
import argparse, json, math, sys

def payment(principal, annual_rate_pct, months):
    if principal <= 0: raise ValueError("principal must be > 0")
    if months <= 0: raise ValueError("term must be > 0 months")
    if annual_rate_pct < 0: raise ValueError("rate must be >= 0 (use 0 for interest-free)")
    if months > 1200: raise ValueError("term over 100 years; check --years/--months")
    r = annual_rate_pct / 100 / 12
    if r == 0: return principal / months
    return principal * r / (1 - (1 + r) ** -months)

def amortise(principal, annual_rate_pct, months, extra_monthly=0.0, lump_sum=0.0):
    """Simulate month by month; lump_sum is paid at the end of month 1."""
    if extra_monthly < 0 or lump_sum < 0: raise ValueError("extra payments must be >= 0")
    r = annual_rate_pct / 100 / 12
    pmt = payment(principal, annual_rate_pct, months)
    balance, total_interest, m = principal, 0.0, 0
    while balance > 1e-9 and m < months + 1200:
        m += 1
        interest = balance * r
        total_interest += interest
        due = balance + interest
        pay = pmt + extra_monthly + (lump_sum if m == 1 else 0.0)
        balance = due - min(pay, due)
    return {"monthly_payment": round(pmt, 2), "months_to_payoff": m,
            "total_interest": round(total_interest, 2),
            "total_paid": round(principal + total_interest, 2)}

def loan(principal, annual_rate_pct, months, extra_monthly=0.0, lump_sum=0.0):
    base = amortise(principal, annual_rate_pct, months)
    out = {"principal": principal, "annual_rate_pct": annual_rate_pct,
           "term_months": months, **base}
    if extra_monthly or lump_sum:
        early = amortise(principal, annual_rate_pct, months, extra_monthly, lump_sum)
        out["early_repayment"] = {**early, "extra_monthly": extra_monthly,
            "lump_sum": lump_sum,
            "interest_saved": round(base["total_interest"] - early["total_interest"], 2),
            "months_saved": base["months_to_payoff"] - early["months_to_payoff"]}
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Examples:\n  python3 loan.py --principal 100000 --annual-rate-pct 6 --years 30\n  python3 loan.py --principal 100000 --annual-rate-pct 6 --years 30 --extra-monthly 200")
    p.add_argument("--principal", type=float, required=True, help="amount borrowed")
    p.add_argument("--annual-rate-pct", type=float, required=True, help="nominal yearly interest rate, %%")
    g = p.add_mutually_exclusive_group(required=True)
    g.add_argument("--years", type=float)
    g.add_argument("--months", type=int)
    p.add_argument("--extra-monthly", type=float, default=0.0,
                   help="extra principal paid every month")
    p.add_argument("--lump-sum", type=float, default=0.0,
                   help="one-off extra payment at end of month 1")
    a = p.parse_args()
    months = a.months if a.months else round(a.years * 12)
    try:
        print(json.dumps(loan(a.principal, a.annual_rate_pct, months,
                              a.extra_monthly, a.lump_sum), indent=2))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
