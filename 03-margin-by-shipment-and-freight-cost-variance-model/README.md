# Margin-by-Shipment and Freight Cost Variance Model

SIMULATED DATA: 260 synthetic export shipments generated in Python with a
fixed seed (99). This is not Eximple data, not client data and not real
shipment data. It demonstrates method for a trade finance and supply chain
finance analyst role. Every number below comes from running analysis.py.

## Why this project

Export pricing is agreed before freight is final. If actual freight,
demurrage and currency movement eat the margin after the buyer price is
locked, a shipment that looked profitable at quote stage can lose money by
delivery. Margin by shipment with a freight variance bridge shows a trade
team exactly where planned margin went, which lanes and products have no
buffer, and which booking habits destroy margin.

## Method

1. Generate 260 simulated shipments across six lanes, five product groups,
   sea and air modes, and contract and spot freight bookings, with invoice
   revenue, COGS, quoted freight and budgeted other costs.
2. Define planned margin at quote stage: invoice revenue minus COGS, quoted
   freight and budgeted other costs.
3. Define actual margin: realised revenue after foreign exchange movement,
   minus COGS, actual freight, actual other costs and demurrage.
4. Build a margin bridge from planned to actual, split into freight
   variance, other cost variance, demurrage and foreign exchange movement,
   so each erosion item has a money value and a percentage of revenue.
5. Cut margin by lane, product, mode and booking type in tidy CSV tables
   for Excel pivots or a SQL load with GROUP BY. That is the Excel and SQL
   style reporting a monthly trade review would use.
6. Test shipments against an illustrative 8% margin hurdle and run
   sensitivities for a 10% freight rise and a 2% adverse currency move.

## Key findings (simulated)

- Realised revenue INR 138.37 crore. Planned margin is 19.40% of invoice
  revenue and actual margin is 17.98% of realised revenue, an erosion of
  1.41 percentage points after buyer prices were already agreed.
- Freight variance is the largest erosion item at INR 136.6 lakh, equal to
  0.99% of invoice revenue. Demurrage takes INR 72.7 lakh and other cost
  variance INR 27.0 lakh, while foreign exchange adds INR 50.2 lakh and
  partly masks the freight problem. Currency luck is not margin management.
- Thirty shipments (11.5%) finish below the 8% hurdle and 10 shipments
  (3.8%) lose money outright. A healthy average margin hides a weak tail.
- Nine shipments pass the hurdle on planned margin but fail it on actual
  margin. Quote-stage screening alone would have waved them through, so
  the control belongs at booking and dispatch too.
- Spot bookings pay 17.7% over quoted freight in aggregate against 6.5%
  over quote on contract bookings. At contract-level variance, about
  INR 53.4 lakh of margin would have been protected on this simulated
  book. Booking discipline is a margin lever, not a logistics detail.
- Air freight on spot terms is the worst combination at 22.2% over quote,
  with 50.0% of those shipments below hurdle. Urgent air freight should
  need a margin check, not only a delivery deadline.
- India to East Africa earns 15.21% actual margin with 23.1% of shipments
  below hurdle, against 19.67% on India to Southeast Asia. Lane margin also
  reflects product mix, so I would read the lane and product tables
  together before changing any price.
- Agri products are thinnest at 10.55% actual margin while pharma earns
  27.49%. Thin products have no buffer for freight variance and need
  tighter freight caps or shorter price validity.
- Sensitivity: a further 10% rise in actual freight removes about
  INR 141.5 lakh (1.02 percentage points of margin), and a 2% adverse
  currency move removes about INR 275.7 lakh (1.99 percentage points).

## Outputs

| File | What it holds |
| --- | --- |
| analysis.py | Seeded simulated data generation and full analysis |
| findings.md | Computed findings with numbers, written by the script |
| outputs/shipment_margin.csv | One row per shipment with planned and actual margin |
| outputs/margin_bridge.csv | Planned to actual margin bridge by erosion item |
| outputs/summary_by_lane.csv | Margin and freight variance by trade lane |
| outputs/summary_by_product.csv | Margin and freight variance by product |
| outputs/summary_by_mode_and_booking.csv | Freight variance by sea or air and contract or spot |

Run it with: python3 analysis.py

## How Harsh would explain it in an interview

Sixty-second version: "I built a simulated margin-by-shipment model because
export margin is decided twice, once at pricing and again when freight is
actually booked. I generated 260 shipments, compared planned margin on
quoted freight with actual margin after freight variance, demurrage and
currency movement, and bridged the difference. Margin eroded from 19.40%
planned to 17.98% actual, freight variance was the biggest item at
INR 136.6 lakh, and spot bookings paid 17.7% over quote against 6.5% on
contract bookings. For an execution platform, the lesson is that booking
type and mode need a margin check before dispatch, especially air freight
bought at spot rates, where half the shipments fell below an 8% hurdle."

Likely follow-up questions and honest answers:

- Why is planned margin near 19%? Because the simulated product mix
  includes high-margin pharma at 27.49%. The level is a simulation
  assumption. The erosion bridge and the spot versus contract gap are the
  transferable insights, and I would recalibrate COGS and freight shares
  on real shipment data.
- Does lane margin prove the lane is badly priced? Not on its own. Product
  mix differs by lane, so I would compare like-for-like product and lane
  cells and check freight variance before recommending a price change.
- What would you add next? Financing cost of the receivable period, duty
  drawback and export incentives, buyer rebates and a join to receivable
  ageing, so each shipment is judged on margin and cash lockup together.

## Limitations

Simulated costs, no rebates, no duty drawback or incentives, no financing
cost of waiting for buyer payment and one hurdle for all products. The
bridge method and booking discipline insight transfer to live data. The
margin levels would need recalibration.
