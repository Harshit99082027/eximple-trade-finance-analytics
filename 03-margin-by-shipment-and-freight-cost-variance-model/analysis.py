"""
Margin-by-Shipment and Freight Cost Variance Model.

SIMULATED DATA ONLY. Synthetic export shipments with a fixed seed. Not
Eximple data and not client data.

Question: which shipments actually made money after freight, demurrage and
foreign exchange movement, and how much of the planned margin did freight
variance quietly take away?

Run: python3 analysis.py
Outputs: tidy CSV files in outputs/ (Excel and SQL style reporting tables)
and findings.md in this folder.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 99
N_SHIPMENTS = 260
HURDLE_MARGIN_PCT = 8.0  # illustrative minimum acceptable shipment margin
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"


def inr_crore(lakh: float) -> str:
    return f"INR {lakh / 100:,.2f} crore"


def generate(rng: np.random.Generator) -> pd.DataFrame:
    lanes = ["India to UAE", "India to Southeast Asia", "India to East Africa",
             "India to UK", "India to EU North", "India to US East"]
    lane_probs = [0.24, 0.20, 0.12, 0.14, 0.16, 0.14]
    # Lane freight volatility: long-haul lanes swing more around the quote.
    lane_vol = {"India to UAE": 0.10, "India to Southeast Asia": 0.13,
                "India to East Africa": 0.20, "India to UK": 0.17,
                "India to EU North": 0.18, "India to US East": 0.24}
    products = {
        "Textiles": 0.72, "Auto components": 0.68, "Pharma": 0.58,
        "Agri products": 0.78, "Engineering goods": 0.66,
    }  # COGS as a share of invoice revenue, before freight
    product_names = list(products)

    rows = []
    start = pd.Timestamp("2025-01-01")
    for i in range(1, N_SHIPMENTS + 1):
        lane = rng.choice(lanes, p=lane_probs)
        product = rng.choice(product_names)
        mode = "Air" if rng.random() < 0.18 else "Sea"
        booking = "Spot" if rng.random() < 0.38 else "Contract"
        revenue = float(np.clip(rng.lognormal(mean=3.80, sigma=0.60), 8, 340))
        cogs = revenue * float(np.clip(rng.normal(products[product], 0.03), 0.45, 0.90))

        quoted_freight_pct = rng.normal(0.16, 0.03) if mode == "Air" else rng.normal(0.075, 0.018)
        quoted_freight = revenue * float(np.clip(quoted_freight_pct, 0.02, 0.30))

        # Actual freight drifts above quote more on spot bookings and air,
        # because urgency removes negotiating power.
        drift = 0.03
        if booking == "Spot":
            drift += 0.11
        if mode == "Air":
            drift += 0.06
        variance_pct = float(rng.normal(drift, lane_vol[lane]))
        actual_freight = quoted_freight * (1 + variance_pct)

        budgeted_other = revenue * 0.022  # insurance, port and customs handling
        actual_other = budgeted_other * float(np.clip(rng.normal(1.08, 0.25), 0.6, 2.2))
        demurrage = float(revenue * rng.uniform(0.01, 0.05)) if rng.random() < 0.14 else 0.0
        fx_impact_pct = float(rng.normal(0.004, 0.018))  # INR move quote to realisation
        realised_revenue = revenue * (1 + fx_impact_pct)

        planned_margin = revenue - cogs - quoted_freight - budgeted_other
        actual_margin = (realised_revenue - cogs - actual_freight
                         - actual_other - demurrage)
        rows.append({
            "shipment_id": f"SHP-{i:04d}",
            "ship_date": (start + pd.Timedelta(days=int(rng.integers(0, 350)))).date().isoformat(),
            "lane": lane,
            "product": product,
            "mode": mode,
            "booking_type": booking,
            "invoice_revenue_inr_lakh": round(revenue, 2),
            "realised_revenue_inr_lakh": round(realised_revenue, 2),
            "cogs_inr_lakh": round(cogs, 2),
            "quoted_freight_inr_lakh": round(quoted_freight, 2),
            "actual_freight_inr_lakh": round(actual_freight, 2),
            "freight_variance_inr_lakh": round(actual_freight - quoted_freight, 2),
            "freight_variance_pct_of_quote": round(100 * variance_pct, 1),
            "budgeted_other_costs_inr_lakh": round(budgeted_other, 2),
            "actual_other_costs_inr_lakh": round(actual_other, 2),
            "demurrage_inr_lakh": round(demurrage, 2),
            "fx_impact_pct": round(100 * fx_impact_pct, 2),
            "planned_margin_inr_lakh": round(planned_margin, 2),
            "planned_margin_pct": round(100 * planned_margin / revenue, 2),
            "actual_margin_inr_lakh": round(actual_margin, 2),
            "actual_margin_pct": round(100 * actual_margin / realised_revenue, 2),
        })
    return pd.DataFrame(rows)


def group_summary(df: pd.DataFrame, col: str) -> pd.DataFrame:
    # SQL equivalent: SELECT col, COUNT(*), SUM(revenue), SUM(margin),
    # SUM(margin)/SUM(revenue) FROM shipments GROUP BY col.
    out = (
        df.groupby(col)
        .apply(lambda g: pd.Series({
            "shipments": len(g),
            "realised_revenue_inr_lakh": round(g["realised_revenue_inr_lakh"].sum(), 1),
            "actual_margin_inr_lakh": round(g["actual_margin_inr_lakh"].sum(), 1),
            "actual_margin_pct": round(
                100 * g["actual_margin_inr_lakh"].sum()
                / g["realised_revenue_inr_lakh"].sum(), 2),
            "planned_margin_pct": round(
                100 * g["planned_margin_inr_lakh"].sum()
                / g["invoice_revenue_inr_lakh"].sum(), 2),
            "avg_freight_variance_pct_of_quote": round(
                float((g["freight_variance_inr_lakh"].sum()
                       / g["quoted_freight_inr_lakh"].sum() * 100)), 1),
            "share_below_hurdle_pct": round(
                100 * (g["actual_margin_pct"] < HURDLE_MARGIN_PCT).mean(), 1),
        }))
        .reset_index()
        .sort_values("actual_margin_pct")
    )
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    df = generate(rng)

    total_revenue = df["realised_revenue_inr_lakh"].sum()
    total_invoice = df["invoice_revenue_inr_lakh"].sum()
    planned_margin = df["planned_margin_inr_lakh"].sum()
    actual_margin = df["actual_margin_inr_lakh"].sum()
    planned_pct = 100 * planned_margin / total_invoice
    actual_pct = 100 * actual_margin / total_revenue
    erosion_pp = planned_pct - actual_pct

    freight_var = df["freight_variance_inr_lakh"].sum()
    other_var = (df["actual_other_costs_inr_lakh"]
                 - df["budgeted_other_costs_inr_lakh"]).sum()
    demurrage = df["demurrage_inr_lakh"].sum()
    fx_gain = total_revenue - total_invoice
    bridge = pd.DataFrame([
        {"bridge_item": "Planned margin", "inr_lakh": round(planned_margin, 1),
         "pct_of_invoice_revenue": round(planned_pct, 2)},
        {"bridge_item": "Freight variance (actual over quote)",
         "inr_lakh": round(-freight_var, 1),
         "pct_of_invoice_revenue": round(-100 * freight_var / total_invoice, 2)},
        {"bridge_item": "Other cost variance", "inr_lakh": round(-other_var, 1),
         "pct_of_invoice_revenue": round(-100 * other_var / total_invoice, 2)},
        {"bridge_item": "Demurrage", "inr_lakh": round(-demurrage, 1),
         "pct_of_invoice_revenue": round(-100 * demurrage / total_invoice, 2)},
        {"bridge_item": "Foreign exchange movement", "inr_lakh": round(fx_gain, 1),
         "pct_of_invoice_revenue": round(100 * fx_gain / total_invoice, 2)},
        {"bridge_item": "Actual margin", "inr_lakh": round(actual_margin, 1),
         "pct_of_invoice_revenue": round(100 * actual_margin / total_invoice, 2)},
    ])

    below_hurdle = df[df["actual_margin_pct"] < HURDLE_MARGIN_PCT]
    negative = df[df["actual_margin_pct"] < 0]
    # Shipments that looked fine at quote stage but failed after actuals.
    false_comfort = df[(df["planned_margin_pct"] >= HURDLE_MARGIN_PCT)
                       & (df["actual_margin_pct"] < HURDLE_MARGIN_PCT)]

    lane_summary = group_summary(df, "lane")
    product_summary = group_summary(df, "product")
    mode_booking = (
        df.groupby(["mode", "booking_type"])
        .apply(lambda g: pd.Series({
            "shipments": len(g),
            "freight_variance_pct_of_quote": round(
                100 * g["freight_variance_inr_lakh"].sum()
                / g["quoted_freight_inr_lakh"].sum(), 1),
            "actual_margin_pct": round(
                100 * g["actual_margin_inr_lakh"].sum()
                / g["realised_revenue_inr_lakh"].sum(), 2),
            "share_below_hurdle_pct": round(
                100 * (g["actual_margin_pct"] < HURDLE_MARGIN_PCT).mean(), 1),
        }))
        .reset_index()
        .sort_values("freight_variance_pct_of_quote", ascending=False)
    )

    spot = df[df["booking_type"] == "Spot"]
    contract = df[df["booking_type"] == "Contract"]
    spot_var_pct = 100 * spot["freight_variance_inr_lakh"].sum() / spot["quoted_freight_inr_lakh"].sum()
    contract_var_pct = (100 * contract["freight_variance_inr_lakh"].sum()
                        / contract["quoted_freight_inr_lakh"].sum())
    # If spot shipments had paid contract-level variance, what is saved?
    spot_saving = (spot["freight_variance_inr_lakh"].sum()
                   - spot["quoted_freight_inr_lakh"].sum() * contract_var_pct / 100)

    # Sensitivities on the actual book.
    freight_up_10 = 0.10 * df["actual_freight_inr_lakh"].sum()
    freight_up_pp = 100 * freight_up_10 / total_revenue
    fx_down_2 = 0.02 * total_invoice
    fx_down_pp = 100 * fx_down_2 / total_revenue

    worst_lane = lane_summary.iloc[0]
    best_lane = lane_summary.iloc[-1]
    worst_product = product_summary.iloc[0]
    best_product = product_summary.iloc[-1]
    worst_combo = mode_booking.iloc[0]

    df.to_csv(OUT / "shipment_margin.csv", index=False)
    bridge.to_csv(OUT / "margin_bridge.csv", index=False)
    lane_summary.to_csv(OUT / "summary_by_lane.csv", index=False)
    product_summary.to_csv(OUT / "summary_by_product.csv", index=False)
    mode_booking.to_csv(OUT / "summary_by_mode_and_booking.csv", index=False)

    findings = f"""# Findings: Margin-by-Shipment and Freight Cost Variance Model

SIMULATED DATA: {len(df)} synthetic export shipments, fixed seed {SEED}. Not
Eximple data and not client data. The {HURDLE_MARGIN_PCT:.0f}% shipment margin hurdle
is an illustrative policy assumption. Planned margin uses quoted freight and
budgeted other costs. Actual margin uses realised revenue after foreign
exchange movement, actual freight, actual other costs and demurrage.

## Headline numbers

- Realised revenue: {inr_crore(total_revenue)} across {len(df)} shipments.
- Planned margin at quote stage: {planned_pct:.2f}% of invoice revenue.
  Actual margin after freight, demurrage and foreign exchange:
  {actual_pct:.2f}% of realised revenue. Margin erosion of {erosion_pp:.2f}
  percentage points happened after the price was already agreed with the
  buyer, which is why shipment-level actuals matter more than quote-stage
  approval.
- {len(below_hurdle)} shipments ({100 * len(below_hurdle) / len(df):.1f}%) finished below
  the {HURDLE_MARGIN_PCT:.0f}% hurdle and {len(negative)} shipments
  ({100 * len(negative) / len(df):.1f}%) lost money outright. A healthy average margin
  is hiding a long tail of weak shipments.
- {len(false_comfort)} shipments passed the hurdle on planned margin but failed
  it on actual margin. Quote-stage screening alone would have waved these
  through, so the control has to sit at booking and dispatch, not only at
  pricing.

## Margin bridge: where the planned margin went

- Freight variance took INR {freight_var:,.1f} lakh, equal to
  {100 * freight_var / total_invoice:.2f}% of invoice revenue. It is the single
  largest erosion item in the bridge in outputs/margin_bridge.csv.
- Demurrage took INR {demurrage:,.1f} lakh and other cost variance took
  INR {other_var:,.1f} lakh. Foreign exchange movement added
  INR {fx_gain:,.1f} lakh and partly masked the freight problem. Relying on
  currency gains to cover freight slippage is luck, not margin management.

## What drives freight variance

- Spot bookings paid {spot_var_pct:.1f}% over quoted freight in aggregate,
  against {contract_var_pct:.1f}% over quote on contract bookings. If spot
  shipments had achieved contract-level variance, about
  INR {spot_saving:,.1f} lakh of margin would have been protected on this
  simulated book. Booking discipline is a margin lever, not a logistics
  detail.
- The worst mode and booking combination is {worst_combo['mode']} on
  {worst_combo['booking_type']} terms at
  {worst_combo['freight_variance_pct_of_quote']:.1f}% over quote, with
  {worst_combo['share_below_hurdle_pct']:.1f}% of those shipments below hurdle.
  Urgent air freight bought at spot rates is where margin goes to die, and
  it should need explicit approval against the shipment margin, not just a
  delivery deadline.
- Lane margin spread: {worst_lane['lane']} earns
  {worst_lane['actual_margin_pct']:.2f}% actual margin with
  {worst_lane['share_below_hurdle_pct']:.1f}% of shipments below hurdle, against
  {best_lane['actual_margin_pct']:.2f}% on {best_lane['lane']}. One pricing rule for
  all lanes overprices the easy lane and underprices the hard one. Lane
  margin also reflects product mix on that lane, so I would read it with the
  product table before changing any price.
- Product margin spread: {worst_product['product']} is thinnest at
  {worst_product['actual_margin_pct']:.2f}% actual margin, while
  {best_product['product']} earns {best_product['actual_margin_pct']:.2f}%. Thin
  product margins have no buffer for freight variance, so they need tighter
  freight caps or price validity windows.

## Sensitivity

- A further 10% rise in actual freight cost would remove about
  INR {freight_up_10:,.1f} lakh, or {freight_up_pp:.2f} percentage points of margin
  on this book.
- A 2% adverse foreign exchange move on invoice value would remove about
  INR {fx_down_2:,.1f} lakh, or {fx_down_pp:.2f} percentage points. Freight and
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
"""
    (BASE / "findings.md").write_text(findings, encoding="utf-8")
    print(f"Shipments: {len(df)}  revenue: {inr_crore(total_revenue)}")
    print(f"Planned margin: {planned_pct:.2f}%  actual: {actual_pct:.2f}%  "
          f"erosion: {erosion_pp:.2f} pp")
    print(bridge.to_string(index=False))
    print(lane_summary.to_string(index=False))
    print(product_summary.to_string(index=False))
    print(mode_booking.to_string(index=False))
    print(f"Below hurdle: {len(below_hurdle)}  negative: {len(negative)}  "
          f"false comfort: {len(false_comfort)}")
    print(f"Spot var {spot_var_pct:.1f}% vs contract {contract_var_pct:.1f}%  "
          f"saving INR {spot_saving:.1f} lakh")


if __name__ == "__main__":
    main()
