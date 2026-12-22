"""
Trade Shipment Working-Capital Lockup Tracker.

SIMULATED DATA ONLY. This script generates a synthetic export shipment
dataset with a fixed seed. It is not Eximple data and it is not client data.
It exists to demonstrate trade finance and working capital analysis method.

Question: where does cash get locked between order confirmation and buyer
payment, which lanes and stages drive the lockup, and what is a realistic
release if documentation and customs delays are capped?

Run: python3 analysis.py
Outputs: tidy CSV files in outputs/ (Excel and SQL style reporting tables)
and findings.md in this folder.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 42
N_SHIPMENTS = 240
FINANCING_RATE = 0.11  # illustrative annual working capital borrowing cost
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"


def inr_crore(lakh: float) -> str:
    return f"INR {lakh / 100:,.2f} crore"


def generate(rng: np.random.Generator) -> pd.DataFrame:
    lanes = {
        "India to UAE": 9,
        "India to Southeast Asia": 14,
        "India to East Africa": 24,
        "India to UK": 27,
        "India to EU North": 29,
        "India to US East": 38,
    }
    lane_names = list(lanes)
    lane_probs = [0.24, 0.20, 0.12, 0.14, 0.16, 0.14]
    products = ["Textiles", "Auto components", "Pharma", "Agri products", "Engineering goods"]
    incoterms = ["EXW", "FOB", "CIF", "DDP"]
    incoterm_probs = [0.12, 0.42, 0.31, 0.15]

    # Hidden exporter quality: a few exporters repeatedly lose days on documents.
    exporter_doc_mean = {f"EXP-{i:02d}": rng.choice([3.5, 5.5, 9.0], p=[0.5, 0.35, 0.15])
                         for i in range(1, 19)}
    # Hidden buyer payment behaviour: most pay near terms, a minority drift.
    buyer_delay_mean = {f"BUY-{i:02d}": rng.choice([2, 10, 26], p=[0.62, 0.27, 0.11])
                        for i in range(1, 31)}

    rows = []
    start = pd.Timestamp("2025-01-01")
    for i in range(1, N_SHIPMENTS + 1):
        lane = rng.choice(lane_names, p=lane_probs)
        incoterm = rng.choice(incoterms, p=incoterm_probs)
        exporter = f"EXP-{rng.integers(1, 19):02d}"
        buyer = f"BUY-{rng.integers(1, 31):02d}"
        order_date = start + pd.Timedelta(days=int(rng.integers(0, 330)))
        invoice_lakh = float(np.clip(rng.lognormal(mean=3.75, sigma=0.65), 6, 320))

        production = float(np.clip(rng.normal(24, 7), 8, 55))
        doc = float(np.clip(rng.normal(exporter_doc_mean[exporter], 2.2), 1, 22))
        transit = float(np.clip(rng.normal(lanes[lane], lanes[lane] * 0.18), 4, 65))
        # DDP and CIF put more clearance responsibility on the seller side.
        customs_base = {"EXW": 2.0, "FOB": 3.0, "CIF": 5.0, "DDP": 7.0}[incoterm]
        customs = float(np.clip(rng.normal(customs_base, 2.4), 0.5, 18))
        terms = int(rng.choice([30, 45, 60, 90], p=[0.30, 0.30, 0.28, 0.12]))
        collection_delay = float(np.clip(rng.normal(buyer_delay_mean[buyer], 7), -5, 70))
        credit_days = terms + collection_delay

        lockup_days = production + doc + transit + customs + credit_days
        rows.append({
            "shipment_id": f"SHP-{i:04d}",
            "order_date": order_date.date().isoformat(),
            "exporter_id": exporter,
            "buyer_id": buyer,
            "lane": lane,
            "product": rng.choice(products),
            "incoterm": incoterm,
            "invoice_value_inr_lakh": round(invoice_lakh, 2),
            "production_days": round(production, 1),
            "pre_shipment_doc_days": round(doc, 1),
            "transit_days": round(transit, 1),
            "customs_clearance_days": round(customs, 1),
            "buyer_terms_days": terms,
            "collection_delay_days": round(collection_delay, 1),
            "buyer_credit_days": round(credit_days, 1),
            "lockup_days_order_to_cash": round(lockup_days, 1),
        })
    df = pd.DataFrame(rows)
    df["value_days_lakh"] = df["invoice_value_inr_lakh"] * df["lockup_days_order_to_cash"]
    df["financing_cost_inr_lakh"] = (
        df["invoice_value_inr_lakh"] * FINANCING_RATE
        * df["lockup_days_order_to_cash"] / 365
    )
    return df


def weighted_avg(df: pd.DataFrame, col: str) -> float:
    return float((df[col] * df["invoice_value_inr_lakh"]).sum()
                 / df["invoice_value_inr_lakh"].sum())


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    df = generate(rng)

    total_value = df["invoice_value_inr_lakh"].sum()
    wtd_lockup = weighted_avg(df, "lockup_days_order_to_cash")
    median_lockup = df["lockup_days_order_to_cash"].median()
    avg_balance = df["value_days_lakh"].sum() / 365  # average cash locked, INR lakh
    total_fin_cost = df["financing_cost_inr_lakh"].sum()
    fin_cost_pct = 100 * total_fin_cost / total_value

    stage_cols = {
        "Production": "production_days",
        "Pre-shipment documentation": "pre_shipment_doc_days",
        "Transit": "transit_days",
        "Customs clearance": "customs_clearance_days",
        "Buyer credit and collection": "buyer_credit_days",
    }
    stage_rows = []
    for label, col in stage_cols.items():
        value_days = (df[col] * df["invoice_value_inr_lakh"]).sum()
        stage_rows.append({
            "stage": label,
            "value_weighted_days": round(weighted_avg(df, col), 1),
            "share_of_value_days_pct": round(100 * value_days / df["value_days_lakh"].sum(), 1),
            "financing_cost_inr_lakh": round(
                (df["invoice_value_inr_lakh"] * FINANCING_RATE * df[col] / 365).sum(), 2),
        })
    stage_summary = pd.DataFrame(stage_rows).sort_values(
        "share_of_value_days_pct", ascending=False)

    # SQL equivalent: SELECT lane, COUNT(*), SUM(value), SUM(value*days)/SUM(value)
    # FROM shipments GROUP BY lane. The CSV is built for Excel pivot use too.
    lane_summary = (
        df.groupby("lane")
        .apply(lambda g: pd.Series({
            "shipments": len(g),
            "invoice_value_inr_lakh": round(g["invoice_value_inr_lakh"].sum(), 1),
            "value_weighted_lockup_days": round(weighted_avg(g, "lockup_days_order_to_cash"), 1),
            "value_weighted_transit_days": round(weighted_avg(g, "transit_days"), 1),
            "value_weighted_credit_days": round(weighted_avg(g, "buyer_credit_days"), 1),
            "financing_cost_inr_lakh": round(g["financing_cost_inr_lakh"].sum(), 2),
            "financing_cost_pct_of_invoice": round(
                100 * g["financing_cost_inr_lakh"].sum() / g["invoice_value_inr_lakh"].sum(), 2),
        }))
        .reset_index()
        .sort_values("value_weighted_lockup_days", ascending=False)
    )

    incoterm_summary = (
        df.groupby("incoterm")
        .apply(lambda g: pd.Series({
            "shipments": len(g),
            "invoice_value_inr_lakh": round(g["invoice_value_inr_lakh"].sum(), 1),
            "value_weighted_lockup_days": round(weighted_avg(g, "lockup_days_order_to_cash"), 1),
            "value_weighted_doc_plus_customs_days": round(
                weighted_avg(g, "pre_shipment_doc_days")
                + weighted_avg(g, "customs_clearance_days"), 1),
        }))
        .reset_index()
        .sort_values("value_weighted_lockup_days", ascending=False)
    )

    exporter_summary = (
        df.groupby("exporter_id")
        .apply(lambda g: pd.Series({
            "shipments": len(g),
            "invoice_value_inr_lakh": round(g["invoice_value_inr_lakh"].sum(), 1),
            "value_weighted_doc_days": round(weighted_avg(g, "pre_shipment_doc_days"), 1),
            "value_weighted_lockup_days": round(weighted_avg(g, "lockup_days_order_to_cash"), 1),
        }))
        .reset_index()
        .sort_values("value_weighted_doc_days", ascending=False)
    )

    # Concentration: share of value-days in the top decile ranked by
    # value-days itself, which is how an operations watchlist would be sorted.
    worst = df.nlargest(max(1, len(df) // 10), "value_days_lakh")
    cutoff = worst["lockup_days_order_to_cash"].min()
    worst_share = 100 * worst["value_days_lakh"].sum() / df["value_days_lakh"].sum()

    # What-if: cap documentation at 5 days and customs at 4 days per shipment.
    days_saved = ((df["pre_shipment_doc_days"] - 5).clip(lower=0)
                  + (df["customs_clearance_days"] - 4).clip(lower=0))
    wtd_days_saved = float((days_saved * df["invoice_value_inr_lakh"]).sum() / total_value)
    balance_released = float((days_saved * df["invoice_value_inr_lakh"]).sum() / 365)
    fin_saved = float((days_saved * df["invoice_value_inr_lakh"]
                       * FINANCING_RATE / 365).sum())
    affected = int((days_saved > 0).sum())

    # What-if 2: collect on terms, that is remove positive collection delay only.
    delay_saved = df["collection_delay_days"].clip(lower=0)
    wtd_delay_saved = float((delay_saved * df["invoice_value_inr_lakh"]).sum() / total_value)
    delay_balance_released = float((delay_saved * df["invoice_value_inr_lakh"]).sum() / 365)
    delay_fin_saved = float((delay_saved * df["invoice_value_inr_lakh"]
                             * FINANCING_RATE / 365).sum())

    df.round(2).to_csv(OUT / "shipment_lockup.csv", index=False)
    stage_summary.to_csv(OUT / "summary_by_stage.csv", index=False)
    lane_summary.to_csv(OUT / "summary_by_lane.csv", index=False)
    incoterm_summary.to_csv(OUT / "summary_by_incoterm.csv", index=False)
    exporter_summary.to_csv(OUT / "summary_by_exporter.csv", index=False)

    top_stage = stage_summary.iloc[0]
    second_stage = stage_summary.iloc[1]
    slowest_lane = lane_summary.iloc[0]
    fastest_lane = lane_summary.iloc[-1]
    worst_exporters = exporter_summary.head(3)

    findings = f"""# Findings: Trade Shipment Working-Capital Lockup Tracker

SIMULATED DATA: {len(df)} synthetic export shipments, fixed seed {SEED}. Not Eximple
data and not client data. Financing cost uses an illustrative
{FINANCING_RATE:.0%} annual working capital rate. Lockup is measured from order
confirmation to cash receipt, so it captures cash locked even where title
transfers earlier under EXW or FOB terms.

## Headline numbers

- Total simulated invoice value: {inr_crore(total_value)} across {len(df)} shipments.
- Value-weighted order-to-cash lockup: {wtd_lockup:.1f} days. Median shipment:
  {median_lockup:.1f} days. The weighted figure is the one that prices financing,
  because a large invoice locked for longer costs more than a small one.
- Average working capital locked through the year: {inr_crore(avg_balance)}.
  This is total value-days divided by 365, the balance a lender or treasury
  team would actually have to fund.
- Financing cost of that lockup: INR {total_fin_cost:,.1f} lakh, equal to
  {fin_cost_pct:.2f}% of invoice value. On thin export margins, lockup is a
  margin item, not just a treasury item.

## Where the cash sits

- {top_stage['stage']} is the largest stage at {top_stage['value_weighted_days']:.1f}
  value-weighted days and {top_stage['share_of_value_days_pct']:.1f}% of all
  value-days. {second_stage['stage']} is second at
  {second_stage['value_weighted_days']:.1f} days and
  {second_stage['share_of_value_days_pct']:.1f}%. Together they decide most of the
  funding need, so buyer terms and production planning matter more than small
  savings in transit.
- Lane spread is wide: {slowest_lane['lane']} locks cash for
  {slowest_lane['value_weighted_lockup_days']:.1f} value-weighted days against
  {fastest_lane['value_weighted_lockup_days']:.1f} days on {fastest_lane['lane']}.
  The same invoice value on the slow lane therefore needs roughly
  {slowest_lane['value_weighted_lockup_days'] / fastest_lane['value_weighted_lockup_days']:.1f}x
  the funding of the fast lane, which argues for lane-specific credit pricing
  or advance and discounting terms rather than one flat policy.
- Concentration is real: the top 10% of shipments ranked by value-days
  ({len(worst)} shipments, each locked for at least {cutoff:.0f} days) hold
  {worst_share:.1f}% of all value-days. A watchlist sorted by value-days beats a
  blanket push on every order, because invoice size and days multiply.
- Documentation delay is exporter-specific, not random. The slowest exporters
  by value-weighted documentation days are
  {", ".join(f"{r.exporter_id} at {r.value_weighted_doc_days:.1f} days" for r in worst_exporters.itertuples())}.
  That pattern points to a fixable process or document-readiness problem at a
  few exporters, which is exactly where an execution layer can intervene
  before dispatch rather than after a payment is already late.

## What-if results

- Capping pre-shipment documentation at 5 days and customs clearance at
  4 days touches {affected} of {len(df)} shipments, saves {wtd_days_saved:.1f}
  value-weighted days, releases about {inr_crore(balance_released)} of average
  locked balance and saves about INR {fin_saved:,.1f} lakh a year in financing
  cost at the assumed rate. Small day caps release real money because they
  apply to full invoice value.
- Collecting exactly on agreed terms, removing positive collection delay
  only, saves {wtd_delay_saved:.1f} value-weighted days and releases about
  {inr_crore(delay_balance_released)} of average balance, worth about
  INR {delay_fin_saved:,.1f} lakh a year. Late collection is therefore at least as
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
"""
    (BASE / "findings.md").write_text(findings, encoding="utf-8")
    print(f"Shipments: {len(df)}  total value: {inr_crore(total_value)}")
    print(f"Value-weighted lockup: {wtd_lockup:.1f} days  median: {median_lockup:.1f}")
    print(f"Average balance locked: {inr_crore(avg_balance)}")
    print(stage_summary.to_string(index=False))
    print(lane_summary.to_string(index=False))
    print(f"Worst decile share of value-days: {worst_share:.1f}%")
    print(f"Doc/customs cap: {wtd_days_saved:.1f} days saved, "
          f"release {inr_crore(balance_released)}, save INR {fin_saved:.1f} lakh")
    print(f"On-terms collection: {wtd_delay_saved:.1f} days saved, "
          f"release {inr_crore(delay_balance_released)}, save INR {delay_fin_saved:.1f} lakh")


if __name__ == "__main__":
    main()
