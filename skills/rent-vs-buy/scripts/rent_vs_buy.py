#!/usr/bin/env python3
"""Rent vs buy: total net cost of each option over a horizon in years.

Currency-agnostic, no country tax law: property taxes/insurance/fees enter
only as the generic annual-cost percentage the user supplies.
"""
import argparse, json, sys

def mortgage(principal, annual_rate_pct, months):
    if principal <= 0: return 0.0, 0.0
    r = annual_rate_pct / 100 / 12
    if r == 0: return principal / months, principal
    pmt = principal * r / (1 - (1 + r) ** -months)
    return pmt, principal

def balance_after(principal, annual_rate_pct, months, paid_months):
    if principal <= 0 or paid_months >= months: return 0.0
    r = annual_rate_pct / 100 / 12
    pmt, _ = mortgage(principal, annual_rate_pct, months)
    if r == 0: return max(principal - pmt * paid_months, 0.0)
    return principal * (1 + r) ** paid_months - pmt * ((1 + r) ** paid_months - 1) / r

def compare(years, rent_monthly, rent_increase_pct, home_price, down_pct,
            mortgage_rate_pct, mortgage_years, appreciation_pct,
            annual_costs_pct, selling_cost_pct, opportunity_rate_pct=0.0):
    if years <= 0 or rent_monthly < 0 or home_price <= 0:
        raise ValueError("years and home price must be > 0, rent >= 0")
    if not 0 <= down_pct <= 100: raise ValueError("down payment must be 0-100%")
    if mortgage_rate_pct < 0 or mortgage_years <= 0:
        raise ValueError("mortgage rate must be >= 0 and mortgage years > 0")
    if not 0 <= selling_cost_pct < 100: raise ValueError("selling cost must be 0-99%")
    if annual_costs_pct < 0 or opportunity_rate_pct < 0:
        raise ValueError("annual costs / opportunity rate must be >= 0")
    months = round(years * 12)
    # Rent: monthly rent steps up once a year.
    rent_total = sum(rent_monthly * (1 + rent_increase_pct / 100) ** (m // 12)
                     for m in range(months))
    # Buy.
    down = home_price * down_pct / 100
    loan_amount = home_price - down
    term_months = round(mortgage_years * 12)
    pmt, _ = mortgage(loan_amount, mortgage_rate_pct, term_months)
    mortgage_paid = pmt * min(months, term_months)
    remaining = balance_after(loan_amount, mortgage_rate_pct, term_months, months)
    annual_costs = home_price * annual_costs_pct / 100 * years
    sale_price = home_price * (1 + appreciation_pct / 100) ** years
    net_sale = sale_price * (1 - selling_cost_pct / 100) - remaining
    opportunity = down * ((1 + opportunity_rate_pct / 100) ** years - 1)
    buy_net = down + mortgage_paid + annual_costs + opportunity - net_sale
    cheaper = "buy" if buy_net < rent_total else "rent" if rent_total < buy_net else "equal"
    return {"horizon_years": years,
            "rent": {"monthly_rent_start": rent_monthly,
                     "rent_increase_pct_per_year": rent_increase_pct,
                     "total_rent_paid": round(rent_total, 2)},
            "buy": {"home_price": home_price, "down_payment": round(down, 2),
                    "loan_amount": round(loan_amount, 2),
                    "monthly_mortgage_payment": round(pmt, 2),
                    "mortgage_paid_over_horizon": round(mortgage_paid, 2),
                    "remaining_balance_at_sale": round(remaining, 2),
                    "annual_costs_total": round(annual_costs, 2),
                    "opportunity_cost_of_down_payment": round(opportunity, 2),
                    "assumed_sale_price": round(sale_price, 2),
                    "net_proceeds_at_sale": round(net_sale, 2),
                    "net_cost_of_buying": round(buy_net, 2)},
            "cheaper_over_horizon": cheaper,
            "difference": round(abs(rent_total - buy_net), 2)}

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="Example:\n  python3 rent_vs_buy.py --years 5 --rent-monthly 1200 --home-price 300000 --down-pct 20 --mortgage-rate-pct 4.5 --appreciation-pct 2")
    p.add_argument("--years", type=float, required=True, help="how long you would stay")
    p.add_argument("--rent-monthly", type=float, required=True)
    p.add_argument("--rent-increase-pct", type=float, default=0.0)
    p.add_argument("--home-price", type=float, required=True)
    p.add_argument("--down-pct", type=float, default=20.0)
    p.add_argument("--mortgage-rate-pct", type=float, default=0.0)
    p.add_argument("--mortgage-years", type=float, default=30.0)
    p.add_argument("--appreciation-pct", type=float, default=0.0,
                   help="assumed yearly home-price change; can be negative")
    p.add_argument("--annual-costs-pct", type=float, default=1.0,
                   help="maintenance+insurance+property tax etc, %% of price per year")
    p.add_argument("--selling-cost-pct", type=float, default=0.0)
    p.add_argument("--opportunity-rate-pct", type=float, default=0.0,
                   help="return the down payment could earn if invested instead")
    a = p.parse_args()
    try:
        print(json.dumps(compare(a.years, a.rent_monthly, a.rent_increase_pct,
            a.home_price, a.down_pct, a.mortgage_rate_pct, a.mortgage_years,
            a.appreciation_pct, a.annual_costs_pct, a.selling_cost_pct,
            a.opportunity_rate_pct), indent=2))
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr); sys.exit(2)

if __name__ == "__main__":
    main()
