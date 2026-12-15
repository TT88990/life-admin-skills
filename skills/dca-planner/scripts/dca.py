#!/usr/bin/env python3
"""DCA planner: regular investing (dollar-cost averaging) projection.

Monthly contribution at month end, monthly compounding of an assumed
annual return. Currency-agnostic. The return is an assumption you supply,
not a forecast; fees and inflation can be modelled explicitly.
"""
import argparse, json, sys

def plan(monthly, years, annual_return_pct, initial=0.0, fee_pct_per_contribution=0.0,
         inflation_pct=0.0, target=None):
    if monthly < 0 or initial < 0: raise ValueError("monthly/initial must be >= 0")
    if monthly == 0 and initial == 0: raise ValueError("give --monthly and/or --initial")
    if years <= 0: raise ValueError("years must be > 0")
    if not 0 <= fee_pct_per_contribution < 100: raise ValueError("fee pct must be 0-99")
    months = round(years * 12)
    r = annual_return_pct / 100 / 12
    net_monthly = monthly * (1 - fee_pct_per_contribution / 100)
    balance, contributed, fees = initial, initial, 0.0
    yearly = []
    for m in range(1, months + 1):
        balance = balance * (1 + r) + net_monthly
        contributed += monthly
        fees += monthly - net_monthly
        if m % 12 == 0 or m == months:
            yearly.append({"month": m, "contributed": round(contributed, 2),
                           "balance": round(balance, 2)})
    real = balance / (1 + inflation_pct / 100) ** years if inflation_pct else balance
    out = {"monthly_contribution": monthly, "initial": initial, "years": years,
           "assumed_annual_return_pct": annual_return_pct,
           "total_contributed": round(contributed, 2),
           "total_fees_paid": round(fees, 2),
           "projected_balance": round(balance, 2),
           "projected_growth": round(balance - contributed + fees, 2),
           "balance_in_todays_money": round(real, 2),
           "year_by_year": yearly}
    if target:
        if target <= 0: raise ValueError("target must be > 0")
        # Solve months to target by simulation (cap 100 years).
        b, m = initial, 0
        while b < target and m < 1200:
            m += 1; b = b * (1 + r) + net_monthly
        out["target"] = target
        out["months_to_target"] = m if b >= target else None
        out["years_to_target"] = round(m / 12, 2) if b >= target else None
    return out

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python3 dca.py --monthly 400 --years 20 --annual-return-pct 7\n"
               "  python3 dca.py --monthly 400 --years 10 --annual-return-pct 7 --target 100000")
    p.add_argument("--monthly", type=float, default=0.0, help="contribution each month")
    p.add_argument("--initial", type=float, default=0.0, help="starting lump sum")
    p.add_argument("--years", type=float, required=True)
    p.add_argument("--annual-return-pct", type=float, required=True,
                   help="assumed average yearly return %% (can be 0 or negative)")
    p.add_argument("--fee-pct-per-contribution", type=float, default=0.0,
                   help="platform/FX fee taken from each contribution, %%")
    p.add_argument("--inflation-pct", type=float, default=0.0,
                   help="also report balance in today's money")
    p.add_argument("--target", type=float, help="also solve time to reach this balance")
    a = p.parse_args()
    try:
        print(json.dumps(plan(a.monthly, a.years, a.annual_return_pct, a.initial,
                              a.fee_pct_per_contribution, a.inflation_pct, a.target), indent=2))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
