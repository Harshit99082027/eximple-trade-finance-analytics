# Findings: Trade Shipment Working-Capital Lockup Tracker

SIMULATED DATA: 240 synthetic export shipments, fixed seed 42. Not Eximple
data and not client data. Financing cost uses an illustrative
11% annual working capital rate. Lockup is measured from order
confirmation to cash receipt, so it captures cash locked even where title
transfers earlier under EXW or FOB terms.

## Headline numbers

- Total simulated invoice value: INR 119.67 crore across 240 shipments.
- Value-weighted order-to-cash lockup: 111.8 days. Median shipment:
  108.2 days. The weighted figure is the one that prices financing,
  because a large invoice locked for longer costs more than a small one.
- Average working capital locked through the year: INR 36.65 crore.
  This is total value-days divided by 365, the balance a lender or treasury
  team would actually have to fund.
- Financing cost of that lockup: INR 403.2 lakh, equal to
  3.37% of invoice value. On thin export margins, lockup is a
  margin item, not just a treasury item.

## Where the cash sits

- Buyer credit and collection is the largest stage at 56.5
  value-weighted days and 50.6% of all
  value-days. Production is second at
  24.1 days and
  21.6%. Together they decide most of the
  funding need, so buyer terms and production planning matter more than small
  savings in transit.
- Lane spread is wide: India to US East locks cash for
  125.9 value-weighted days against
  99.8 days on India to UAE.
  The same invoice value on the slow lane therefore needs roughly
  1.3x
  the funding of the fast lane, which argues for lane-specific credit pricing
  or advance and discounting terms rather than one flat policy.
- Concentration is real: the top 10% of shipments ranked by value-days
  (24 shipments, each locked for at least 95 days) hold
  27.5% of all value-days. A watchlist sorted by value-days beats a
  blanket push on every order, because invoice size and days multiply.
- Documentation delay is exporter-specific, not random. The slowest exporters
  by value-weighted documentation days are
  EXP-12 at 8.9 days, EXP-03 at 8.7 days, EXP-06 at 8.3 days.
  That pattern points to a fixable process or document-readiness problem at a
  few exporters, which is exactly where an execution layer can intervene
  before dispatch rather than after a payment is already late.

## What-if results

- Capping pre-shipment documentation at 5 days and customs clearance at
  4 days touches 175 of 240 shipments, saves 2.4
  value-weighted days, releases about INR 0.78 crore of average
  locked balance and saves about INR 8.6 lakh a year in financing
  cost at the assumed rate. Small day caps release real money because they
  apply to full invoice value.
- Collecting exactly on agreed terms, removing positive collection delay
  only, saves 7.9 value-weighted days and releases about
  INR 2.58 crore of average balance, worth about
  INR 28.4 lakh a year. Late collection is therefore at least as
  valuable to fix as document speed, and it needs buyer-level follow-up, not
  shipment-level chasing.

## So what for a trade finance team

1. Price and approve by lane and buyer terms together, because lockup days
   multiply invoice value.
2. Intervene on documentation readiness for repeat slow exporters before
   dispatch, and track doc days as a leading indicator.
3. Run a weekly long-lockup watchlist from the shipment table in
   outputs/shipment_lockup.csv, sorted by value-days, not by invoice value
   alone. The CSV summaries are structured for Excel pivots or a SQL load
   with GROUP BY on lane, stage, incoterm or exporter.

## Limitations

Simulated stage days, one flat financing rate, no partial payments, no
insurance or factoring fees, and no seasonality in borrowing cost. In live
work I would replace each assumption with shipment milestones, actual
drawdown dates and the exporter's real cost of funds.
