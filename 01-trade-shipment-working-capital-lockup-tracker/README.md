# Trade Shipment Working-Capital Lockup Tracker

SIMULATED DATA: 240 synthetic export shipments generated in Python with a
fixed seed (42). This is not Eximple data, not client data and not real
shipment data. It demonstrates method for a trade finance and supply chain
finance analyst role. Every number below comes from running analysis.py.

## Why this project

In global trade, profit on an invoice is not the same as cash in the bank.
Between order confirmation and buyer payment, an exporter funds production,
documentation, transit, customs clearance and buyer credit. A trade finance
team that cannot see where those days sit cannot price credit, set advance
terms or decide which shipments need intervention. This tracker turns
shipment stages into a working capital number a finance team can act on.

## Method

1. Generate 240 simulated shipments across six lanes (India to UAE,
   Southeast Asia, East Africa, UK, EU North and US East), five product
   groups and four incoterms (EXW, FOB, CIF, DDP), with invoice values,
   stage days and buyer payment terms of 30, 45, 60 or 90 days.
2. Define lockup as order-to-cash days: production plus pre-shipment
   documentation plus transit plus customs clearance plus buyer credit and
   collection. Cash is locked until payment even where title transfers
   earlier, so EXW and FOB shipments still count in full.
3. Weight every average by invoice value. A large invoice locked for longer
   costs more to fund than a small one, so a simple average of days would
   understate the funding need.
4. Convert value-days into money: average locked balance is total
   value-days divided by 365, and financing cost uses an illustrative 11%
   annual working capital rate.
5. Cut the result by stage, lane, incoterm and exporter in tidy CSV tables
   built for Excel pivots or a SQL load with GROUP BY. That is the
   Excel and SQL style reporting a trade operations team would refresh
   weekly.
6. Run two what-if tests: cap documentation and customs days, and collect
   exactly on agreed terms.

## Key findings (simulated)

- Total invoice value INR 119.67 crore. Value-weighted lockup is 111.8 days
  against a median of 108.2 days, so large shipments lock cash for longer
  than the typical shipment.
- Average working capital locked through the year is INR 36.65 crore, and
  financing that lockup costs INR 403.2 lakh, equal to 3.37% of invoice
  value. Lockup is a margin item, not just a treasury item.
- Buyer credit and collection is 56.5 value-weighted days and 50.6% of all
  value-days. Production is second at 24.1 days and 21.6%. Buyer terms and
  production planning decide most of the funding need.
- India to US East locks cash for 125.9 value-weighted days against 99.8
  days on India to UAE, so the same invoice needs roughly 1.3x the funding
  on the slow lane. One flat credit policy misprices both lanes.
- The top 10% of shipments ranked by value-days (24 shipments) hold 27.5%
  of all value-days. A watchlist sorted by value-days beats chasing every
  order equally.
- Documentation delay is exporter-specific. The slowest exporters average
  8.9, 8.7 and 8.3 value-weighted documentation days, which points to a
  fixable document-readiness problem at a few exporters.
- Capping documentation at 5 days and customs at 4 days saves 2.4
  value-weighted days, releases about INR 0.78 crore of average balance and
  saves about INR 8.6 lakh a year. Collecting on agreed terms saves 7.9
  days, releases about INR 2.58 crore and saves about INR 28.4 lakh a year.
  Fixing late collection is worth roughly three times fixing document speed
  on this simulated book.

## Outputs

| File | What it holds |
| --- | --- |
| analysis.py | Seeded simulated data generation and full analysis |
| findings.md | Computed findings with numbers, written by the script |
| outputs/shipment_lockup.csv | One row per shipment with stage days, lockup and financing cost |
| outputs/summary_by_stage.csv | Value-weighted days and financing cost by stage |
| outputs/summary_by_lane.csv | Lockup and financing cost by trade lane |
| outputs/summary_by_incoterm.csv | Lockup by EXW, FOB, CIF and DDP |
| outputs/summary_by_exporter.csv | Documentation and lockup days by exporter |

Run it with: python3 analysis.py

## How Harsh would explain it in an interview

Sixty-second version: "I built a simulated working capital lockup tracker
for export shipments because I wanted to understand where cash sits between
order and payment. I generated 240 shipments with a fixed seed, split
order-to-cash into production, documentation, transit, customs and buyer
credit, and weighted everything by invoice value. The headline was that
buyer credit alone was 50.6% of value-days, and collecting on terms
released about INR 2.58 crore of average balance, roughly three times the
gain from capping documentation and customs delays. For a company like
Eximple, that tells me the execution layer should flag document readiness
before dispatch and buyer collection risk before the due date, because
those two points decide the funding cost."

Likely follow-up questions and honest answers:

- Why value-weighted days? Because financing cost is value multiplied by
  days. A simple average treats a INR 10 lakh and a INR 2 crore shipment as
  equal, which no lender does.
- Why count transit and credit for FOB shipments? Because the question is
  cash lockup, not title transfer. The exporter has paid for production
  and waits for buyer cash regardless of incoterm.
- What would you change with real data? Replace simulated stage days with
  shipment milestones and drawdown dates, use each exporter real cost of
  funds, add partial payments, factoring and insurance fees, and track
  document days as a leading indicator per exporter.

## Limitations

Simulated stage days, one flat 11% financing rate, no partial payments, no
factoring or credit insurance fees and no seasonality. The method transfers
to live data. The numbers do not, and I would say so plainly.
