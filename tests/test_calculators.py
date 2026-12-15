"""Unit tests with hand-checked expected values. Run: python3 -m unittest discover tests"""
import json, subprocess, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run(script, *args, stdin=None):
    r = subprocess.run([sys.executable, str(ROOT / script), *args],
                       capture_output=True, text=True, input=stdin)
    assert r.returncode == 0, r.stderr
    return r.stdout

def run_json(script, *args, stdin=None):
    return json.loads(run(script, *args, stdin=stdin))

class TestLoanCost(unittest.TestCase):
    def test_standard_mortgage(self):
        # Well-known figure: 100,000 at 6%/yr over 30 years = 599.55/month.
        out = run_json("skills/loan-cost/scripts/loan.py", "--principal", "100000",
                       "--annual-rate-pct", "6", "--years", "30")
        self.assertEqual(out["monthly_payment"], 599.55)
        self.assertEqual(out["months_to_payoff"], 360)
        # 599.55*360 - 100,000 = 115,838 (approx, final payment is smaller).
        self.assertAlmostEqual(out["total_interest"], 115838.19, places=2)

    def test_zero_rate_and_early_repayment(self):
        # 12,000 / 12 = 1,000/month, no interest; +1,000 extra -> 6 months.
        out = run_json("skills/loan-cost/scripts/loan.py", "--principal", "12000",
                       "--annual-rate-pct", "0", "--months", "12",
                       "--extra-monthly", "1000")
        self.assertEqual(out["monthly_payment"], 1000.0)
        self.assertEqual(out["total_interest"], 0.0)
        self.assertEqual(out["early_repayment"]["months_to_payoff"], 6)
        self.assertEqual(out["early_repayment"]["months_saved"], 6)

    def test_extra_payment_saves_interest(self):
        # +200/month on the 6% loan: payoff in 197 months, saving 58,451.36.
        out = run_json("skills/loan-cost/scripts/loan.py", "--principal", "100000",
                       "--annual-rate-pct", "6", "--years", "30",
                       "--extra-monthly", "200")
        self.assertEqual(out["early_repayment"]["months_to_payoff"], 197)
        self.assertEqual(out["early_repayment"]["months_saved"], 163)
        self.assertAlmostEqual(out["early_repayment"]["interest_saved"],
                               58451.36, places=2)

class TestRentVsBuy(unittest.TestCase):
    def test_cash_buy_flat_prices(self):
        # Rent 1,000 x 24 months = 24,000. Cash buy 100,000, sell 100,000
        # two years later, no costs -> net cost of buying = 0.
        out = run_json("skills/rent-vs-buy/scripts/rent_vs_buy.py", "--years", "2",
                       "--rent-monthly", "1000", "--home-price", "100000",
                       "--down-pct", "100", "--annual-costs-pct", "0")
        self.assertEqual(out["rent"]["total_rent_paid"], 24000.0)
        self.assertEqual(out["buy"]["net_cost_of_buying"], 0.0)
        self.assertEqual(out["cheaper_over_horizon"], "buy")
        self.assertEqual(out["difference"], 24000.0)

    def test_rent_increases_yearly(self):
        # Year 1: 1,000/mo; year 2: 1,100/mo -> 12,000 + 13,200 = 25,200.
        out = run_json("skills/rent-vs-buy/scripts/rent_vs_buy.py", "--years", "2",
                       "--rent-monthly", "1000", "--rent-increase-pct", "10",
                       "--home-price", "100000", "--down-pct", "100",
                       "--annual-costs-pct", "0")
        self.assertEqual(out["rent"]["total_rent_paid"], 25200.0)

class TestSubscriptionAudit(unittest.TestCase):
    def test_annualised_waste(self):
        # Video 15x12=180 unused, Music 10x12=120 used, Cloud 120/yr unused.
        # Total 420/yr, waste 180+120=300/yr = 71.4%.
        items = json.dumps([
            {"name": "Video", "amount": 15, "period": "monthly", "used": False},
            {"name": "Music", "amount": 10, "period": "monthly", "used": True},
            {"name": "Cloud", "amount": 120, "period": "yearly", "used": False}])
        out = run_json("skills/subscription-audit/scripts/subscriptions.py", stdin=items)
        self.assertEqual(out["total_annual_cost"], 420.0)
        self.assertEqual(out["unused_annual_waste"], 300.0)
        self.assertEqual(out["unused_monthly_waste"], 25.0)
        self.assertEqual(out["waste_pct_of_total"], 71.4)
        self.assertEqual(out["cancel_candidates"], ["Video", "Cloud"])

    def test_weekly_factor(self):  # 5/week x 52 = 260/yr
        items = json.dumps([{"name": "News", "amount": 5, "period": "weekly"}])
        out = run_json("skills/subscription-audit/scripts/subscriptions.py", stdin=items)
        self.assertEqual(out["total_annual_cost"], 260.0)

class TestBillSplit(unittest.TestCase):
    def test_simple_split(self):
        # A pays 90 for A,B,C -> B and C each owe A 30. Two transfers.
        data = json.dumps({"people": ["A", "B", "C"], "expenses": [
            {"payer": "A", "amount": 90, "split_between": ["A", "B", "C"]}]})
        out = run_json("skills/bill-split/scripts/bill_split.py", stdin=data)
        self.assertEqual(out["net_balances"], {"A": 60.0, "B": -30.0, "C": -30.0})
        self.assertEqual(out["transfer_count"], 2)
        self.assertEqual(sorted(t["amount"] for t in out["transfers"]), [30.0, 30.0])
        self.assertTrue(all(t["to"] == "A" for t in out["transfers"]))

    def test_two_expenses_minimum_transfers(self):
        # A pays 90 for all (30 each); B pays 30 for B,C (15 each).
        # Balances: A +60, B -15, C -45 -> C pays A 45, B pays A 15.
        data = json.dumps({"people": ["A", "B", "C"], "expenses": [
            {"payer": "A", "amount": 90, "split_between": ["A", "B", "C"]},
            {"payer": "B", "amount": 30, "split_between": ["B", "C"]}]})
        out = run_json("skills/bill-split/scripts/bill_split.py", stdin=data)
        self.assertEqual(out["net_balances"], {"A": 60.0, "B": -15.0, "C": -45.0})
        self.assertEqual(out["transfers"],
                         [{"from": "C", "to": "A", "amount": 45.0},
                          {"from": "B", "to": "A", "amount": 15.0}])

class TestDecisionScorer(unittest.TestCase):
    def test_weighted_ranking(self):
        # Weights price 2, quality 1. X: (2*10+0)/3 = 6.6667. Y: 5. X wins.
        data = json.dumps({
            "criteria": [{"name": "price", "weight": 2},
                         {"name": "quality", "weight": 1}],
            "options": [{"name": "X", "scores": {"price": 10, "quality": 0}},
                        {"name": "Y", "scores": {"price": 5, "quality": 5}}]})
        out = run_json("skills/decision-scorer/scripts/decision.py", stdin=data)
        self.assertEqual(out["winner"], "X")
        self.assertEqual(out["ranking"][0]["weighted_score_out_of_10"], 6.6667)
        self.assertEqual(out["ranking"][1]["weighted_score_out_of_10"], 5.0)

    def test_missing_score_refused(self):
        data = json.dumps({
            "criteria": [{"name": "price", "weight": 1}],
            "options": [{"name": "X", "scores": {}}]})
        r = subprocess.run([sys.executable,
                            str(ROOT / "skills/decision-scorer/scripts/decision.py")],
                           capture_output=True, text=True, input=data)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("missing a score", r.stderr)

class TestExpiryCalendar(unittest.TestCase):
    def test_ics_event_and_alarm(self):
        items = json.dumps([{"name": "Passport", "expiry": "2027-01-15",
                             "remind_days_before": 90}])
        out = run("skills/expiry-calendar/scripts/expiry.py", stdin=items)
        self.assertIn("BEGIN:VCALENDAR", out)
        self.assertIn("DTSTART;VALUE=DATE:20270115", out)
        self.assertIn("DTEND;VALUE=DATE:20270116", out)  # all-day: end is next day
        self.assertIn("SUMMARY:Passport expires", out)
        self.assertIn("TRIGGER:-P90D", out)
        # iCalendar requires CRLF; check raw bytes (text mode hides them).
        raw = subprocess.run([sys.executable,
                              str(ROOT / "skills/expiry-calendar/scripts/expiry.py")],
                             capture_output=True, input=items.encode()).stdout
        self.assertIn(b"\r\n", raw)

    def test_json_days_until(self):
        # 2026-12-15 -> 2027-01-15 is 31 days.
        items = json.dumps([{"name": "Passport", "expiry": "2027-01-15"}])
        out = run_json("skills/expiry-calendar/scripts/expiry.py",
                       "--format", "json", "--today", "2026-12-15", stdin=items)
        self.assertEqual(out["items"][0]["days_until_expiry"], 31)
        self.assertFalse(out["items"][0]["expired"])

class TestTripPacking(unittest.TestCase):
    def test_hot_four_days_two_people(self):
        # Per person: underwear/socks 4, tops ceil(4/2)=2, bottoms ceil(4/3)=2.
        out = run_json("skills/trip-packing/scripts/packing.py", "--days", "4",
                       "--people", "2", "--climate", "hot")
        self.assertEqual(out["per_person"]["underwear"], 4)
        self.assertEqual(out["per_person"]["tops / t-shirts"], 2)
        self.assertEqual(out["per_person"]["bottoms (trousers/shorts/skirts)"], 2)
        self.assertEqual(out["totals_for_group"]["underwear"], 8)
        self.assertIn("sunscreen", out["shared_items"])

    def test_laundry_caps_clothing(self):
        # 10 days with laundry -> 5-day clothing supply.
        out = run_json("skills/trip-packing/scripts/packing.py", "--days", "10",
                       "--climate", "cold", "--laundry")
        self.assertEqual(out["clothing_days_packed"], 5)
        self.assertEqual(out["per_person"]["underwear"], 5)
        self.assertEqual(out["per_person"]["warm jacket"], 1)

class TestHabitStreak(unittest.TestCase):
    def test_streaks(self):
        # Done 10,11,12 (run of 3), gap, 14,15 (current run of 2).
        # 5 days done out of 6 since the 10th = 83.3%.
        out = run_json("skills/habit-streak/scripts/streak.py",
                       "--dates", "2026-12-10,2026-12-11,2026-12-12,2026-12-14,2026-12-15",
                       "--today", "2026-12-15")
        self.assertEqual(out["current_streak_days"], 2)
        self.assertEqual(out["longest_streak_days"], 3)
        self.assertEqual(out["total_days_done"], 5)
        self.assertEqual(out["completion_rate_since_first_pct"], 83.3)
        self.assertTrue(out["done_today"])

    def test_streak_alive_before_today_done(self):
        # Done yesterday and the day before, not yet today: streak = 2, alive.
        out = run_json("skills/habit-streak/scripts/streak.py",
                       "--dates", "2026-12-13,2026-12-14", "--today", "2026-12-15")
        self.assertEqual(out["current_streak_days"], 2)
        self.assertFalse(out["done_today"])

    def test_future_date_refused(self):
        r = subprocess.run([sys.executable,
                            str(ROOT / "skills/habit-streak/scripts/streak.py"),
                            "--dates", "2026-12-16", "--today", "2026-12-15"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("future", r.stderr)

class TestSalaryOfferCompare(unittest.TestCase):
    def test_remote_wins_per_hour(self):
        # A: 60000+10% bonus=66000 total, 240 worked days, 240 commute hrs
        # -> 66000/(1920+240)=30.56/hr. B: 65000, no commute -> 33.16/hr.
        data = json.dumps({"offers": [
            {"name": "A", "base_annual": 60000, "bonus_pct": 10,
             "leave_days": 20, "commute_minutes_daily": 60},
            {"name": "B", "base_annual": 65000, "leave_days": 15,
             "remote_days_per_week": 5}]})
        out = run_json("skills/salary-offer-compare/scripts/offer.py", stdin=data)
        self.assertEqual(out["offers"][0]["total_compensation"], 66000.0)
        self.assertEqual(out["offers"][0]["effective_hourly_incl_commute"], 30.56)
        self.assertEqual(out["best_by_total_compensation"], "A")
        self.assertEqual(out["best_by_effective_hourly_incl_commute"], "B")

    def test_missing_base_refused(self):
        r = subprocess.run([sys.executable, str(ROOT / "skills/salary-offer-compare/scripts/offer.py")],
                           capture_output=True, text=True, input='{"offers":[{"name":"X"}]}')
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("base_annual", r.stderr)

class TestDcaPlanner(unittest.TestCase):
    def test_zero_return_is_pure_saving(self):
        # 400 x 120 months = 48,000 contributed, no growth.
        out = run_json("skills/dca-planner/scripts/dca.py", "--monthly", "400",
                       "--years", "10", "--annual-return-pct", "0")
        self.assertEqual(out["total_contributed"], 48000.0)
        self.assertEqual(out["projected_balance"], 48000.0)
        self.assertEqual(out["projected_growth"], 0.0)

    def test_growth_and_target(self):
        # 400/mo, 20y, 7%: contributed 96,000 -> 208,370.66.
        out = run_json("skills/dca-planner/scripts/dca.py", "--monthly", "400",
                       "--years", "20", "--annual-return-pct", "7")
        self.assertEqual(out["total_contributed"], 96000.0)
        self.assertAlmostEqual(out["projected_balance"], 208370.66, places=2)
        # At 0% return, 10,000 target at 400/mo takes 25 months.
        out = run_json("skills/dca-planner/scripts/dca.py", "--monthly", "400",
                       "--years", "10", "--annual-return-pct", "0", "--target", "10000")
        self.assertEqual(out["months_to_target"], 25)

    def test_fee_reduces_balance(self):
        out = run_json("skills/dca-planner/scripts/dca.py", "--monthly", "100",
                       "--years", "1", "--annual-return-pct", "0",
                       "--fee-pct-per-contribution", "10")
        self.assertEqual(out["total_fees_paid"], 120.0)
        self.assertEqual(out["projected_balance"], 1080.0)

class TestEmergencyFund(unittest.TestCase):
    def test_target_and_timeline(self):
        # 2000/mo x 6 = 12,000 target; have 3,000 (1.5 months); gap 9,000
        # at 500/mo = 18 months.
        out = run_json("skills/emergency-fund/scripts/emergency.py",
                       "--monthly-expenses", "2000", "--months-cover", "6",
                       "--current", "3000", "--monthly-saving", "500")
        self.assertEqual(out["target"], 12000.0)
        self.assertEqual(out["gap"], 9000.0)
        self.assertEqual(out["cover_you_have_now_months"], 1.5)
        self.assertEqual(out["months_to_target"], 18)

    def test_itemised_and_unreachable(self):
        # 800+400=1200/mo, 3 months = 3,600; saving 0 -> unreachable (null).
        out = run_json("skills/emergency-fund/scripts/emergency.py",
                       "--months-cover", "3",
                       stdin='{"expenses":{"rent":800,"food":400}}')
        self.assertEqual(out["target"], 3600.0)
        self.assertIsNone(out["months_to_target"])

class TestCurrencyFee(unittest.TestCase):
    def test_markup_plus_fixed_fee(self):
        # (1000-15)*4.55=4481.75 vs 4700 at mid -> loss 218.25 = 4.644%.
        out = run_json("skills/currency-fee/scripts/currency.py", "--amount", "1000",
                       "--mid-rate", "4.70", "--offered-rate", "4.55",
                       "--fixed-fee", "15")
        self.assertEqual(out["received"], 4481.75)
        self.assertEqual(out["total_loss_vs_mid_market"], 218.25)
        self.assertEqual(out["total_loss_pct"], 4.644)
        self.assertEqual(out["effective_rate"], 4.48175)

    def test_no_markup_no_fee_no_loss(self):
        out = run_json("skills/currency-fee/scripts/currency.py", "--amount", "100",
                       "--mid-rate", "2", "--offered-rate", "2")
        self.assertEqual(out["total_loss_pct"], 0.0)

class TestTimezonePlanner(unittest.TestCase):
    def test_no_overlap_strict_hours(self):
        # KL (UTC+8) 9-17 = 01-09 UTC; London (UTC+0 in Dec) 9-17 UTC.
        out = run_json("skills/timezone-planner/scripts/timezones.py",
                       "--zones", "Asia/Kuala_Lumpur,Europe/London",
                       "--date", "2026-12-15")
        self.assertFalse(out["has_overlap"])

    def test_overlap_wide_hours(self):
        # 8-19 local both: overlap 08:00-11:00 UTC (KL 16:00, London 08:00).
        out = run_json("skills/timezone-planner/scripts/timezones.py",
                       "--zones", "Asia/Kuala_Lumpur,Europe/London",
                       "--date", "2026-12-15", "--start-hour", "8", "--end-hour", "19")
        self.assertTrue(out["has_overlap"])
        w = out["overlap_windows_utc"][0]
        self.assertEqual((w["utc_start"], w["utc_end"]), ("08:00", "11:00"))
        self.assertEqual(w["local_start_times"]["Asia/Kuala_Lumpur"], "Tue 16:00")

    def test_bad_zone_refused(self):
        r = subprocess.run([sys.executable, str(ROOT / "skills/timezone-planner/scripts/timezones.py"),
                            "--zones", "Mars/Olympus,Europe/London"],
                           capture_output=True, text=True)
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("IANA", r.stderr)

class TestDocumentChecklist(unittest.TestCase):
    def test_validity_too_short_and_missing(self):
        # Passport expires 2027-01-15, needs 6 months validity from
        # 2026-12-15 -> too short. Photo missing. Not ready.
        data = json.dumps({"purpose": "Visa", "items": [
            {"name": "Passport", "have": True, "expiry": "2027-01-15",
             "min_validity_months": 6},
            {"name": "Photo", "have": False, "copies": 2}]})
        out = run_json("skills/document-checklist/scripts/documents.py",
                       "--today", "2026-12-15", stdin=data)
        self.assertFalse(out["ready_to_submit"])
        self.assertEqual(out["required_ready"], "0/2")
        self.assertEqual({p["problem"] for p in out["problems"]},
                         {"validity_too_short", "missing"})

    def test_optional_missing_still_ready(self):
        data = json.dumps({"items": [{"name": "CV", "have": True},
            {"name": "Reference", "required": False, "have": False}]})
        out = run_json("skills/document-checklist/scripts/documents.py", stdin=data)
        self.assertTrue(out["ready_to_submit"])

class TestGroceryBudget(unittest.TestCase):
    def test_over_budget_cut_suggestion(self):
        # 18+12=30 vs budget 25 -> over by 5, cut Snacks (saves 12).
        data = json.dumps({"items": [
            {"name": "Rice", "unit_price": 18, "category": "staples"},
            {"name": "Snacks", "unit_price": 12, "category": "treats",
             "essential": False}]})
        out = run_json("skills/grocery-budget/scripts/grocery.py",
                       "--budget", "25", "--people", "2", "--days", "7", stdin=data)
        self.assertEqual(out["total"], 30.0)
        self.assertEqual(out["over_budget_by"], 5.0)
        self.assertEqual(out["suggested_cuts"], ["Snacks"])
        self.assertEqual(out["per_person_per_day"], 2.14)

    def test_within_budget_no_cuts(self):
        data = json.dumps({"items": [{"name": "Rice", "unit_price": 18}]})
        out = run_json("skills/grocery-budget/scripts/grocery.py",
                       "--budget", "25", stdin=data)
        self.assertTrue(out["within_budget"])
        self.assertEqual(out["suggested_cuts"], [])

class TestWarrantyTracker(unittest.TestCase):
    def test_expiring_soon_and_expired(self):
        # Fridge 2025-01-15+24mo=2027-01-15 (31 days from 2026-12-15);
        # Phone 2024-06-01+12mo expired 2025-06-01.
        data = json.dumps({"items": [
            {"name": "Fridge", "purchase_date": "2025-01-15",
             "warranty_months": 24, "price": 1200},
            {"name": "Phone", "purchase_date": "2024-06-01",
             "warranty_months": 12, "price": 800}]})
        out = run_json("skills/warranty-tracker/scripts/warranty.py",
                       "--today", "2026-12-15", "--warn-days", "60", stdin=data)
        self.assertEqual(out["expiring_soon"], ["Fridge"])
        self.assertEqual(out["expired"], ["Phone"])
        self.assertEqual(out["value_expiring_soon"], 1200.0)
        fridge = [i for i in out["items"] if i["name"] == "Fridge"][0]
        self.assertEqual(fridge["days_left"], 31)

    def test_month_end_clamp(self):
        # Bought Jan 31 + 1 month -> expires Feb 28 (2026 not a leap year).
        data = json.dumps({"items": [{"name": "X", "purchase_date": "2026-01-31",
                                      "warranty_months": 1}]})
        out = run_json("skills/warranty-tracker/scripts/warranty.py",
                       "--today", "2026-02-01", stdin=data)
        self.assertEqual(out["items"][0]["expires"], "2026-02-28")

class TestBoundaryErrors(unittest.TestCase):
    """Bad input must fail with a friendly hint, not a traceback."""
    def check_fails(self, script, args=(), stdin=None, needle="error:"):
        r = subprocess.run([sys.executable, str(ROOT / script), *args],
                           capture_output=True, text=True, input=stdin)
        self.assertNotEqual(r.returncode, 0, script)
        self.assertIn(needle, r.stderr)
        self.assertNotIn("Traceback", r.stderr)

    def test_bad_inputs(self):
        self.check_fails("skills/loan-cost/scripts/loan.py",
                         ("--principal", "-5", "--annual-rate-pct", "6", "--years", "30"))
        self.check_fails("skills/bill-split/scripts/bill_split.py", stdin="not json", needle="Hint:")
        self.check_fails("skills/subscription-audit/scripts/subscriptions.py",
                         stdin='[{"name":"X"}]', needle="Hint:")
        self.check_fails("skills/decision-scorer/scripts/decision.py",
                         stdin='{"criteria":[{"name":"a","weight":1},{"name":"a","weight":1}],'
                               '"options":[{"name":"X","scores":{"a":5}}]}',
                         needle="duplicate")
        self.check_fails("skills/expiry-calendar/scripts/expiry.py",
                         stdin='[{"name":"Passport","expiry":"15/01/2027"}]',
                         needle="YYYY-MM-DD")
        self.check_fails("skills/trip-packing/scripts/packing.py", ("--days", "0"))
        self.check_fails("skills/dca-planner/scripts/dca.py",
                         ("--years", "10", "--annual-return-pct", "7"))
        self.check_fails("skills/currency-fee/scripts/currency.py",
                         ("--amount", "10", "--mid-rate", "2", "--offered-rate", "2",
                          "--fixed-fee", "50"), needle="fees exceed")
        self.check_fails("skills/grocery-budget/scripts/grocery.py",
                         stdin='{"items":[]}', needle="Hint:")

    def test_all_scripts_have_help(self):
        import glob
        for script in sorted(glob.glob(str(ROOT / "skills/*/scripts/*.py"))):
            r = subprocess.run([sys.executable, script, "--help"],
                               capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, script)
            self.assertIn("usage:", r.stdout.lower())


if __name__ == "__main__":
    unittest.main()
