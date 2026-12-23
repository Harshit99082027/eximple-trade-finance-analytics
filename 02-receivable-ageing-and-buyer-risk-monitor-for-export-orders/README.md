# Receivable Ageing and Buyer Risk Monitor for Export Orders

SIMULATED DATA: 340 synthetic export invoices for 28 buyers, generated in
Python with a fixed seed (7), position as of 31 December 2025. This is not
Eximple data, not client data and not real receivable data. It demonstrates
method for a trade finance and supply chain finance analyst role. Every
number below comes from running analysis.py.

## Why this project

Exporters often approve the next shipment on the strength of the original
credit approval, while the receivable book has quietly aged. Receivable
ageing and buyer risk monitoring answer three operational questions: how
much is overdue, which buyers drive the risk, and who should not receive
new open-credit shipments until they pay. That is core trade finance
hygiene for any platform sitting between exporters, buyers and financiers.

## Method

1. Generate 340 simulated invoices across seven buyer countries, with buyer
   credit limits, terms of 30, 45, 60 or 90 days, dispute flags and payment
   behaviour that varies by buyer quality. A small share of invoices get
   stuck for months, which is how an old ageing bucket forms in real life.
2. Age every outstanding invoice at the cut-off into current, 1 to 30,
   31 to 60, 61 to 90 and over 90 days overdue.
3. Apply an illustrative provisioning policy by bucket (0.5%, 2%, 5%, 12%
   and 30%). This is a stated assumption for triage, not a regulatory
   claim.
4. Build a buyer risk monitor joining outstanding, overdue and over-90
   amounts to credit limit utilisation, dispute rate, average delay on paid
   invoices and DSO on paid invoices.
5. Score each buyer 0 to 100 with a transparent rule: overdue share up to
   35 points, maximum overdue days up to 25, limit utilisation up to 20,
   dispute rate up to 10, plus 10 if any balance is over 90 days overdue.
   Every point can be explained to a credit manager.
6. Write tidy CSV tables for Excel pivots or a SQL load, with ageing bucket
   and buyer as the reporting dimensions. That is the Excel and SQL style
   reporting a credit team refreshes weekly.

## Key findings (simulated)

- Billed INR 127.72 crore in the year. Outstanding at the cut-off is
  INR 19.18 crore across 54 invoices, of which INR 10.16 crore (53.0%) is
  overdue and INR 1.13 crore (5.9% of outstanding) is over 90 days overdue.
  Ageing quality is the risk story, not the outstanding total alone.
- Illustrative provision is INR 70.6 lakh, or 3.7% of outstanding, driven
  mainly by the oldest bucket. Collection effort before an invoice crosses
  90 days has outsized value because the provision rate steps up sharply.
- Paid invoices took 57.4 value-weighted days from issue to cash, and 34.3%
  of paid invoices arrived more than 7 days after the due date. Terms on
  paper are not terms in cash, so DSO belongs next to ageing in every
  review.
- Risk concentrates in names, not in the whole book. The top 5 buyers by
  outstanding hold 62.2% of the book, and the top 5 by overdue amount hold
  86.7% of all overdue value. Buyer-level action beats a general reminder
  campaign.
- Seven buyers score 40 or above and belong on a watchlist with shortened
  terms, part advance or a hold on new open-credit shipments. Three buyers
  are already above 100% of credit limit utilisation, which means the limit
  is being treated as information rather than a control.
- Watchlist exposure (simulated): acting on the 7 watchlist buyers targets
  INR 9.21 crore of overdue value, 90.7% of all overdue, within
  INR 11.42 crore outstanding, including INR 113.2 lakh over 90 days
  overdue and INR 65.4 lakh of the illustrative provision, 92.5% of the
  total provision. Holds, shortened terms and escalated collection on
  these named buyers are therefore the highest-value action on this
  simulated book.
- Germany carries the largest overdue amount at INR 561.4 lakh, 62.5% of
  its outstanding, but the buyer table shows two German buyers drive most
  of it. Country is a reporting cut. The action sits with specific buyers.
- Disputes predict delay. Paid invoices with a dispute flag settled on
  average 44 days after the due date against 11 days without a dispute, so
  a document or quality dispute should trigger earlier collection contact,
  not a pause in follow-up.

## Outputs

| File | What it holds |
| --- | --- |
| analysis.py | Seeded simulated data generation and full analysis |
| findings.md | Computed findings with numbers, written by the script |
| outputs/invoice_ageing.csv | One row per invoice with status, ageing bucket and dispute flag |
| outputs/ageing_summary.csv | Outstanding, share and provision by ageing bucket |
| outputs/buyer_risk_monitor.csv | Buyer risk score, limit utilisation, DSO and recommended action |
| outputs/summary_by_country.csv | Outstanding and overdue by buyer country |

Run it with: python3 analysis.py

## How Harsh would explain it in an interview

Sixty-second version: "I built a simulated receivable ageing and buyer risk
monitor because in trade finance the next shipment decision should depend
on how the buyer is paying today, not on the original credit approval. I
generated 340 export invoices for 28 buyers, aged the outstanding book,
applied a stated provisioning policy and scored each buyer with a
transparent rule using overdue share, maximum overdue days, limit
utilisation and disputes. The key insight was concentration: the top 5
buyers by overdue amount held 86.7% of all overdue value, and three buyers
were already above their credit limits. So the output is a short watchlist
with a recommended action per buyer, which is what an execution platform
needs before approving the next order."

Likely follow-up questions and honest answers:

- Is the risk score a probability of default? No. It is a triage rule with
  stated weights. With real payment history I would back-test it against
  actual late payment and default outcomes before using it for credit
  decisions.
- Why provision by bucket? To translate ageing into a money number that
  finance understands. The rates are an assumption I would replace with the
  company policy and historical recovery rates.
- What is missing? Partial payments, letter of credit and credit insurance
  cover, foreign exchange movement on receivables and buyer financials. In
  live work I would split covered and uncovered exposure before scoring.

## Limitations

Simulated payment behaviour, no partial payments, no cover split between
open credit, letter of credit and insured receivables, and a rule-based
score that needs back-testing. I would present it as a monitoring and
escalation tool, never as a default model.
