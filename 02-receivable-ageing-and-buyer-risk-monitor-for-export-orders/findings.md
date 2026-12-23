# Findings: Receivable Ageing and Buyer Risk Monitor for Export Orders

SIMULATED DATA: 340 synthetic export invoices for 28
buyers, fixed seed 7, position as of 31 December 2025. Not Eximple data
and not client data. Provision rates by bucket are an illustrative policy
assumption stated in analysis.py, not a regulatory requirement.

## Headline numbers

- Billed in the year: INR 127.72 crore. Still outstanding at the cut-off:
  INR 19.18 crore across 54 invoices.
- Overdue portion: INR 10.16 crore, which is
  53.0% of outstanding. Over 90 days overdue alone is
  INR 1.13 crore, or 5.9% of outstanding.
  Ageing quality, not just the outstanding total, is the risk story.
- Illustrative provision on the book: INR 70.6 lakh
  (3.7% of outstanding), driven mainly by the
  oldest bucket. Moving one large invoice from 61 to 90 days into over 90
  more than doubles its provision rate under this policy, so collection
  effort before the 90-day line has outsized value.
- Paid invoices took 57.4 value-weighted days from issue to cash
  (DSO on paid invoices), and 34.3% of paid invoices arrived more
  than 7 days after the due date. Terms on paper are not terms in cash.

## Where the risk concentrates

- The top 5 buyers by outstanding hold 62.2% of the book, and the
  top 5 by overdue amount hold 86.7% of all overdue value.
  Receivable risk here is a short list of names, not a broad-based problem,
  so buyer-level action beats a general reminder campaign.
- Highest risk scores: BUY-24 (Germany) at 98, BUY-23 (Germany) at 80, BUY-15 (USA) at 68.
  The score is a transparent rule built from overdue share, maximum overdue
  days, credit limit utilisation, dispute rate and any over-90 balance, so a
  credit manager can see exactly why a buyer is flagged.
- 7 buyers score 40 or above and belong on a watchlist with
  shortened terms, part advance or a hold on new open-credit shipments.
  3 buyer(s) are already above 100% of credit limit utilisation,
  which means the limit is being treated as information rather than a control.
- By country, Germany carries the largest overdue amount at
  INR 561.4 lakh
  (62.5% of its outstanding). Country is a useful
  reporting cut, but the buyer table shows the action sits with specific
  buyers inside the country, not with the country as a whole.
- Watchlist exposure (simulated): acting on the 7 watchlist
  buyers targets INR 9.21 crore of overdue value,
  90.7% of all overdue, within
  INR 11.42 crore outstanding. That includes
  INR 113.2 lakh over 90 days overdue and
  INR 65.4 lakh of the illustrative provision,
  92.5% of the total provision. A short,
  named watchlist therefore covers almost the whole overdue and
  provision problem, so holds, shortened terms and escalated collection
  on these buyers are the highest-value action on this simulated book.
- Disputes are a payment signal, not an admin footnote. Paid invoices with a
  dispute flag settled on average
  44 days after due date against
  11 days without a dispute. Document or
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
