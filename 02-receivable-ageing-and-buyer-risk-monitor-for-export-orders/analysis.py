"""
Receivable Ageing and Buyer Risk Monitor for Export Orders.

SIMULATED DATA ONLY. Synthetic export invoices with a fixed seed. Not
Eximple data and not client data.

Question: how much of the receivable book is overdue, which buyers drive
the risk, and who should go on a watchlist before the next shipment is
approved on open credit terms?

Run: python3 analysis.py
Outputs: tidy CSV files in outputs/ (Excel and SQL style reporting tables)
and findings.md in this folder.
"""

from pathlib import Path

import numpy as np
import pandas as pd

SEED = 7
N_INVOICES = 340
AS_OF = pd.Timestamp("2025-12-31")
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"

# Illustrative provisioning policy by ageing bucket. An assumption to state
# out loud in an interview, not a regulatory claim.
PROVISION_RATES = {
    "Current (not due)": 0.005,
    "1 to 30 days overdue": 0.02,
    "31 to 60 days overdue": 0.05,
    "61 to 90 days overdue": 0.12,
    "Over 90 days overdue": 0.30,
}
BUCKET_ORDER = list(PROVISION_RATES)


def inr_crore(lakh: float) -> str:
    return f"INR {lakh / 100:,.2f} crore"


def bucket_for(overdue_days: float) -> str:
    if overdue_days <= 0:
        return "Current (not due)"
    if overdue_days <= 30:
        return "1 to 30 days overdue"
    if overdue_days <= 60:
        return "31 to 60 days overdue"
    if overdue_days <= 90:
        return "61 to 90 days overdue"
    return "Over 90 days overdue"


def generate(rng: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    countries = ["UAE", "USA", "Germany", "UK", "Kenya", "Singapore", "Bangladesh"]
    country_probs = [0.24, 0.20, 0.14, 0.12, 0.10, 0.10, 0.10]

    buyers = []
    for i in range(1, 29):
        tier = rng.choice(["A", "B", "C"], p=[0.55, 0.30, 0.15])
        buyers.append({
            "buyer_id": f"BUY-{i:02d}",
            "country": rng.choice(countries, p=country_probs),
            "hidden_tier": tier,
            "credit_limit_inr_lakh": float(rng.choice([120, 200, 300, 450, 650])),
            "terms_days": int(rng.choice([30, 45, 60, 90], p=[0.30, 0.30, 0.28, 0.12])),
        })
    buyer_df = pd.DataFrame(buyers)
    # Bigger buyers get more invoices, which is how concentration builds.
    weights = rng.lognormal(mean=0.0, sigma=0.7, size=len(buyer_df))
    weights = weights / weights.sum()

    delay_mean = {"A": 2, "B": 16, "C": 52}
    delay_sd = {"A": 6, "B": 14, "C": 30}
    dispute_prob = {"A": 0.03, "B": 0.10, "C": 0.24}
    # A small share of invoices get stuck for months. Without this, an ageing
    # snapshot would only show recent invoices and never an old bucket.
    stuck_prob = {"A": 0.01, "B": 0.06, "C": 0.22}

    rows = []
    start = pd.Timestamp("2025-01-05")
    for i in range(1, N_INVOICES + 1):
        buyer = buyer_df.iloc[rng.choice(len(buyer_df), p=weights)]
        issue = start + pd.Timedelta(days=int(rng.integers(0, 345)))
        due = issue + pd.Timedelta(days=int(buyer["terms_days"]))
        amount = float(np.clip(rng.lognormal(mean=3.45, sigma=0.62), 4, 240))
        delay = float(rng.normal(delay_mean[buyer["hidden_tier"]],
                                 delay_sd[buyer["hidden_tier"]]))
        paid_date = due + pd.Timedelta(days=int(round(delay)))
        dispute = bool(rng.random() < dispute_prob[buyer["hidden_tier"]])
        if dispute:
            paid_date = paid_date + pd.Timedelta(days=int(rng.integers(10, 45)))
        if rng.random() < stuck_prob[buyer["hidden_tier"]]:
            paid_date = due + pd.Timedelta(days=int(rng.integers(100, 280)))

        if paid_date <= AS_OF:
            status = "Paid"
            outstanding = 0.0
            days_to_pay = (paid_date - issue).days
            overdue_days = np.nan
        else:
            status = "Outstanding"
            outstanding = amount
            days_to_pay = np.nan
            overdue_days = (AS_OF - due).days

        rows.append({
            "invoice_id": f"INV-{i:04d}",
            "buyer_id": buyer["buyer_id"],
            "country": buyer["country"],
            "issue_date": issue.date().isoformat(),
            "due_date": due.date().isoformat(),
            "terms_days": int(buyer["terms_days"]),
            "invoice_value_inr_lakh": round(amount, 2),
            "status_as_of_2025_12_31": status,
            "paid_date": paid_date.date().isoformat() if status == "Paid" else "",
            "days_to_pay": days_to_pay,
            "payment_delay_vs_due_days": (paid_date - due).days if status == "Paid" else np.nan,
            "outstanding_inr_lakh": round(outstanding, 2),
            "overdue_days_as_of": overdue_days,
            "ageing_bucket": bucket_for(overdue_days) if status == "Outstanding" else "Paid",
            "dispute_flag": dispute,
        })
    return pd.DataFrame(rows), buyer_df


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    df, buyer_df = generate(rng)
    outstanding = df[df["status_as_of_2025_12_31"] == "Outstanding"].copy()
    paid = df[df["status_as_of_2025_12_31"] == "Paid"].copy()

    total_billed = df["invoice_value_inr_lakh"].sum()
    total_out = outstanding["outstanding_inr_lakh"].sum()
    overdue = outstanding[outstanding["overdue_days_as_of"] > 0]
    total_overdue = overdue["outstanding_inr_lakh"].sum()
    over90 = outstanding[outstanding["ageing_bucket"] == "Over 90 days overdue"]
    total_over90 = over90["outstanding_inr_lakh"].sum()

    ageing_rows = []
    for bucket in BUCKET_ORDER:
        g = outstanding[outstanding["ageing_bucket"] == bucket]
        amount = g["outstanding_inr_lakh"].sum()
        ageing_rows.append({
            "ageing_bucket": bucket,
            "invoices": len(g),
            "outstanding_inr_lakh": round(amount, 1),
            "share_of_outstanding_pct": round(100 * amount / total_out, 1) if total_out else 0,
            "provision_rate_pct": PROVISION_RATES[bucket] * 100,
            "provision_inr_lakh": round(amount * PROVISION_RATES[bucket], 2),
        })
    ageing = pd.DataFrame(ageing_rows)
    total_provision = ageing["provision_inr_lakh"].sum()

    # Buyer monitor: the SQL equivalent groups invoices by buyer, then joins
    # credit limits. Risk score is a transparent rule, not a black box model.
    buyer_rows = []
    for _, b in buyer_df.iterrows():
        g = df[df["buyer_id"] == b["buyer_id"]]
        if g.empty:
            continue
        g_out = g[g["status_as_of_2025_12_31"] == "Outstanding"]
        g_paid = g[g["status_as_of_2025_12_31"] == "Paid"]
        out_amt = g_out["outstanding_inr_lakh"].sum()
        overdue_amt = g_out.loc[g_out["overdue_days_as_of"] > 0,
                                "outstanding_inr_lakh"].sum()
        over90_amt = g_out.loc[g_out["ageing_bucket"] == "Over 90 days overdue",
                               "outstanding_inr_lakh"].sum()
        max_overdue = g_out["overdue_days_as_of"].max() if len(g_out) else 0
        utilisation = 100 * out_amt / b["credit_limit_inr_lakh"]
        overdue_share = 100 * overdue_amt / out_amt if out_amt else 0
        dispute_rate = 100 * g["dispute_flag"].mean()
        avg_delay_paid = (g_paid["payment_delay_vs_due_days"].mean()
                          if len(g_paid) else np.nan)
        dso_paid = (float((g_paid["days_to_pay"] * g_paid["invoice_value_inr_lakh"]).sum()
                          / g_paid["invoice_value_inr_lakh"].sum())
                    if len(g_paid) else np.nan)

        score = 0.0
        score += min(overdue_share, 100) * 0.35          # up to 35 points
        score += min(max(max_overdue, 0), 150) / 150 * 25  # up to 25 points
        score += min(utilisation, 150) / 150 * 20        # up to 20 points
        score += min(dispute_rate, 40) / 40 * 10         # up to 10 points
        score += (10 if over90_amt > 0 else 0)           # hard signal
        score = round(min(score, 100), 1)

        if score >= 60 or utilisation > 100:
            action = "Hold new open-credit shipments, escalate collection"
        elif score >= 40:
            action = "Watchlist, shorten terms or seek advance"
        elif score >= 25:
            action = "Monitor weekly"
        else:
            action = "Normal terms"

        buyer_rows.append({
            "buyer_id": b["buyer_id"],
            "country": b["country"],
            "terms_days": int(b["terms_days"]),
            "credit_limit_inr_lakh": b["credit_limit_inr_lakh"],
            "invoices": len(g),
            "billed_inr_lakh": round(g["invoice_value_inr_lakh"].sum(), 1),
            "outstanding_inr_lakh": round(out_amt, 1),
            "overdue_inr_lakh": round(overdue_amt, 1),
            "over_90_inr_lakh": round(over90_amt, 1),
            "limit_utilisation_pct": round(utilisation, 1),
            "overdue_share_of_outstanding_pct": round(overdue_share, 1),
            "max_overdue_days": int(max_overdue) if pd.notna(max_overdue) else 0,
            "dispute_rate_pct": round(dispute_rate, 1),
            "avg_delay_on_paid_invoices_days": round(avg_delay_paid, 1)
                if pd.notna(avg_delay_paid) else "",
            "dso_on_paid_invoices_days": round(dso_paid, 1) if pd.notna(dso_paid) else "",
            "buyer_risk_score_0_to_100": score,
            "recommended_action": action,
        })
    buyer_monitor = pd.DataFrame(buyer_rows).sort_values(
        "buyer_risk_score_0_to_100", ascending=False)

    country_summary = (
        outstanding.groupby("country")
        .apply(lambda g: pd.Series({
            "outstanding_invoices": len(g),
            "outstanding_inr_lakh": round(g["outstanding_inr_lakh"].sum(), 1),
            "overdue_inr_lakh": round(
                g.loc[g["overdue_days_as_of"] > 0, "outstanding_inr_lakh"].sum(), 1),
            "over_90_inr_lakh": round(
                g.loc[g["ageing_bucket"] == "Over 90 days overdue",
                      "outstanding_inr_lakh"].sum(), 1),
        }))
        .reset_index()
    )
    country_summary["overdue_share_pct"] = (
        100 * country_summary["overdue_inr_lakh"]
        / country_summary["outstanding_inr_lakh"]).round(1)
    country_summary = country_summary.sort_values("overdue_inr_lakh", ascending=False)

    dso_paid_all = float((paid["days_to_pay"] * paid["invoice_value_inr_lakh"]).sum()
                         / paid["invoice_value_inr_lakh"].sum())
    paid_late_share = 100 * (paid["payment_delay_vs_due_days"] > 7).mean()
    dispute_late = paid.groupby("dispute_flag")["payment_delay_vs_due_days"].mean()

    top5_out_share = (100 * buyer_monitor.nlargest(5, "outstanding_inr_lakh")
                      ["outstanding_inr_lakh"].sum() / total_out)
    top5_overdue = buyer_monitor.nlargest(5, "overdue_inr_lakh")
    top5_overdue_share = (100 * top5_overdue["overdue_inr_lakh"].sum() / total_overdue
                          if total_overdue else 0)
    watchlist = buyer_monitor[buyer_monitor["buyer_risk_score_0_to_100"] >= 40]
    breaches = buyer_monitor[buyer_monitor["limit_utilisation_pct"] > 100]
    # Extension: quantify the exposure the watchlist action actually targets,
    # so the recommended action carries a money impact, not just a buyer count.
    watchlist_ids = set(watchlist["buyer_id"])
    watchlist_out = watchlist["outstanding_inr_lakh"].sum()
    watchlist_overdue = watchlist["overdue_inr_lakh"].sum()
    watchlist_over90 = watchlist["over_90_inr_lakh"].sum()
    watchlist_overdue_share = (100 * watchlist_overdue / total_overdue
                               if total_overdue else 0)
    watchlist_invoices = outstanding[outstanding["buyer_id"].isin(watchlist_ids)]
    watchlist_provision = sum(
        row.outstanding_inr_lakh * PROVISION_RATES[row.ageing_bucket]
        for row in watchlist_invoices.itertuples())
    watchlist_provision_share = (100 * watchlist_provision / total_provision
                                 if total_provision else 0)
    top_risk = buyer_monitor.head(3)
    worst_country = country_summary.iloc[0]

    df.to_csv(OUT / "invoice_ageing.csv", index=False)
    ageing.to_csv(OUT / "ageing_summary.csv", index=False)
    buyer_monitor.to_csv(OUT / "buyer_risk_monitor.csv", index=False)
    country_summary.to_csv(OUT / "summary_by_country.csv", index=False)

    findings = f"""# Findings: Receivable Ageing and Buyer Risk Monitor for Export Orders

SIMULATED DATA: {len(df)} synthetic export invoices for {buyer_monitor['buyer_id'].nunique()}
buyers, fixed seed {SEED}, position as of 31 December 2025. Not Eximple data
and not client data. Provision rates by bucket are an illustrative policy
assumption stated in analysis.py, not a regulatory requirement.

## Headline numbers

- Billed in the year: {inr_crore(total_billed)}. Still outstanding at the cut-off:
  {inr_crore(total_out)} across {len(outstanding)} invoices.
- Overdue portion: {inr_crore(total_overdue)}, which is
  {100 * total_overdue / total_out:.1f}% of outstanding. Over 90 days overdue alone is
  {inr_crore(total_over90)}, or {100 * total_over90 / total_out:.1f}% of outstanding.
  Ageing quality, not just the outstanding total, is the risk story.
- Illustrative provision on the book: INR {total_provision:,.1f} lakh
  ({100 * total_provision / total_out:.1f}% of outstanding), driven mainly by the
  oldest bucket. Moving one large invoice from 61 to 90 days into over 90
  more than doubles its provision rate under this policy, so collection
  effort before the 90-day line has outsized value.
- Paid invoices took {dso_paid_all:.1f} value-weighted days from issue to cash
  (DSO on paid invoices), and {paid_late_share:.1f}% of paid invoices arrived more
  than 7 days after the due date. Terms on paper are not terms in cash.

## Where the risk concentrates

- The top 5 buyers by outstanding hold {top5_out_share:.1f}% of the book, and the
  top 5 by overdue amount hold {top5_overdue_share:.1f}% of all overdue value.
  Receivable risk here is a short list of names, not a broad-based problem,
  so buyer-level action beats a general reminder campaign.
- Highest risk scores: {", ".join(f"{r.buyer_id} ({r.country}) at {r.buyer_risk_score_0_to_100:.0f}" for r in top_risk.itertuples())}.
  The score is a transparent rule built from overdue share, maximum overdue
  days, credit limit utilisation, dispute rate and any over-90 balance, so a
  credit manager can see exactly why a buyer is flagged.
- {len(watchlist)} buyers score 40 or above and belong on a watchlist with
  shortened terms, part advance or a hold on new open-credit shipments.
  {len(breaches)} buyer(s) are already above 100% of credit limit utilisation,
  which means the limit is being treated as information rather than a control.
- By country, {worst_country['country']} carries the largest overdue amount at
  INR {worst_country['overdue_inr_lakh']:,.1f} lakh
  ({worst_country['overdue_share_pct']:.1f}% of its outstanding). Country is a useful
  reporting cut, but the buyer table shows the action sits with specific
  buyers inside the country, not with the country as a whole.
- Watchlist exposure (simulated): acting on the {len(watchlist)} watchlist
  buyers targets {inr_crore(watchlist_overdue)} of overdue value,
  {watchlist_overdue_share:.1f}% of all overdue, within
  {inr_crore(watchlist_out)} outstanding. That includes
  INR {watchlist_over90:,.1f} lakh over 90 days overdue and
  INR {watchlist_provision:,.1f} lakh of the illustrative provision,
  {watchlist_provision_share:.1f}% of the total provision. A short,
  named watchlist therefore covers almost the whole overdue and
  provision problem, so holds, shortened terms and escalated collection
  on these buyers are the highest-value action on this simulated book.
- Disputes are a payment signal, not an admin footnote. Paid invoices with a
  dispute flag settled on average
  {dispute_late.get(True, float('nan')):.0f} days after due date against
  {dispute_late.get(False, float('nan')):.0f} days without a dispute. Document or
  quality disputes should therefore trigger earlier collection contact, not
  a pause in follow-up.

## So what for a trade finance team

1. Approve the next shipment against the buyer risk score and live limit
   utilisation, not against the original credit approval.
2. Work the over-90 and 61 to 90 buckets first, buyer by buyer, because
   provision and loss risk step up sharply there.
3. Refresh this monitor weekly from invoice-level data. The CSV outputs are
   structured for Excel pivots or a SQL load, with ageing bucket and buyer
   as the two reporting dimensions a credit team actually uses.

## Limitations

Simulated payment behaviour, no partial payments, no credit insurance or
letter of credit cover split, no foreign exchange movement on receivables,
and a rule-based score that would need back-testing on real payment history
before any credit decision. I would present the score as a triage tool, not
as a probability of default.
"""
    (BASE / "findings.md").write_text(findings, encoding="utf-8")
    print(f"Invoices: {len(df)}  billed: {inr_crore(total_billed)}  "
          f"outstanding: {inr_crore(total_out)}")
    print(f"Overdue: {inr_crore(total_overdue)} ({100 * total_overdue / total_out:.1f}% of out)  "
          f"over90: {inr_crore(total_over90)}")
    print(ageing.to_string(index=False))
    print(buyer_monitor.head(8).to_string(index=False))
    print(f"DSO paid: {dso_paid_all:.1f} days  provision: INR {total_provision:.1f} lakh")
    print(f"Top5 outstanding share: {top5_out_share:.1f}%  "
          f"top5 overdue share: {top5_overdue_share:.1f}%  watchlist: {len(watchlist)}")
    print(f"Watchlist exposure: overdue {inr_crore(watchlist_overdue)} "
          f"({watchlist_overdue_share:.1f}% of overdue)  outstanding "
          f"{inr_crore(watchlist_out)}  over90 INR {watchlist_over90:.1f} lakh  "
          f"provision INR {watchlist_provision:.1f} lakh "
          f"({watchlist_provision_share:.1f}% of provision)")


if __name__ == "__main__":
    main()
