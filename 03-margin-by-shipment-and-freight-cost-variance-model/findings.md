# Findings: Margin-by-Shipment and Freight Cost Variance Model

SIMULATED DATA: 260 synthetic export shipments, fixed seed 99. Not
Eximple data and not client data. The 8% shipment margin hurdle
is an illustrative policy assumption. Planned margin uses quoted freight and
budgeted other costs. Actual margin uses realised revenue after foreign
exchange movement, actual freight, actual other costs and demurrage.

## Headline numbers

- Realised revenue: INR 138.37 crore across 260 shipments.
- Planned margin at quote stage: 19.40% of invoice revenue.
  Actual margin after freight, demurrage and foreign exchange:
  17.98% of realised revenue. Margin erosion of 1.41
  percentage points happened after the price was already agreed with the
  buyer, which is why shipment-level actuals matter more than quote-stage
  approval.
- 30 shipments (11.5%) finished below
  the 8% hurdle and 10 shipments
  (3.8%) lost money outright. A healthy average margin
  is hiding a long tail of weak shipments.
- 9 shipments passed the hurdle on planned margin but failed
  it on actual margin. Quote-stage screening alone would have waved these
  through, so the control has to sit at booking and dispatch, not only at
  pricing.

## Margin bridge: where the planned margin went

- Freight variance took INR 136.6 lakh, equal to
  0.99% of invoice revenue. It is the single
  largest erosion item in the bridge in outputs/margin_bridge.csv.
- Demurrage took INR 72.7 lakh and other cost variance took
  INR 27.0 lakh. Foreign exchange movement added
  INR 50.2 lakh and partly masked the freight problem. Relying on
  currency gains to cover freight slippage is luck, not margin management.

## What drives freight variance

- Spot bookings paid 17.7% over quoted freight in aggregate,
  against 6.5% over quote on contract bookings. If spot
  shipments had achieved contract-level variance, about
  INR 53.4 lakh of margin would have been protected on this
  simulated book. Booking discipline is a margin lever, not a logistics
  detail.
- The worst mode and booking combination is Air on
  Spot terms at
  22.2% over quote, with
  50.0% of those shipments below hurdle.
  Urgent air freight bought at spot rates is where margin goes to die, and
  it should need explicit approval against the shipment margin, not just a
  delivery deadline.
- Lane margin spread: India to East Africa earns
  15.21% actual margin with
  23.1% of shipments below hurdle, against
  19.67% on India to Southeast Asia. One pricing rule for
  all lanes overprices the easy lane and underprices the hard one. Lane
  margin also reflects product mix on that lane, so I would read it with the
  product table before changing any price.
- Product margin spread: Agri products is thinnest at
  10.55% actual margin, while
  Pharma earns 27.49%. Thin
  product margins have no buffer for freight variance, so they need tighter
  freight caps or price validity windows.

## Sensitivity

- A further 10% rise in actual freight cost would remove about
  INR 141.5 lakh, or 1.02 percentage points of margin
  on this book.
- A 2% adverse foreign exchange move on invoice value would remove about
  INR 275.7 lakh, or 1.99 percentage points. Freight and
  currency shocks of ordinary size can erase a large share of the remaining
  margin, which argues for hedging and freight validity clauses on thin
  shipments.

## So what for a trade finance team

1. Approve shipments on margin after a freight variance buffer by lane and
   booking type, not on quoted freight alone.
2. Put spot and air bookings above a value threshold through a margin check
   before dispatch.
3. Report margin by shipment, lane and product every month in Excel or SQL
   style tables like the CSV outputs here, and review below-hurdle shipments
   by name while the next order is still negotiable.

## Limitations

Simulated costs, no buyer rebates, no duty drawback or export incentives,
no financing cost of the receivable period, and a single hurdle for all
products. In live work I would join this to the receivable ageing view so a
shipment is judged on margin and cash lockup together.
