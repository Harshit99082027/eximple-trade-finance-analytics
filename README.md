# Eximple Trade and Supply Chain Finance Projects

Three analysis projects built for Harsh application to Eximple, an AI
execution layer for global trade and trade finance, for a Trade and Supply
Chain Finance Intern role in Gurgaon.

SIMULATED DATA: every dataset here is synthetic, generated in Python with a
fixed seed. None of this is Eximple data, client data or real shipment
data. The projects demonstrate trade finance method and honest analysis.
Numbers quoted anywhere from these projects must be labelled simulated.

## The three projects

| Project | Folder | Question it answers |
| --- | --- | --- |
| 1. Trade Shipment Working-Capital Lockup Tracker | 01-trade-shipment-working-capital-lockup-tracker | Where does cash sit between order and buyer payment, and what releases it? |
| 2. Receivable Ageing and Buyer Risk Monitor for Export Orders | 02-receivable-ageing-and-buyer-risk-monitor-for-export-orders | How much is overdue, which buyers drive the risk, and who goes on a watchlist? |
| 3. Margin-by-Shipment and Freight Cost Variance Model | 03-margin-by-shipment-and-freight-cost-variance-model | Which shipments made money after freight variance, demurrage and currency movement? |

Each folder holds analysis.py, a README.md with method, findings and an
interview explanation, a findings.md written by the script with computed
numbers, and tidy CSV outputs in outputs/ built for Excel pivots or a SQL
load. That Excel and SQL style reporting is deliberate: it mirrors how a
trade operations or credit team would refresh these views weekly.

## How the three connect

Together they follow one export order through its cash life. Project 1
measures working capital lockup from order to cash across production,
documentation, transit, customs and buyer credit. Project 2 zooms into the
receivable stage, where ageing and buyer risk decide whether the next
shipment should go on open credit terms. Project 3 checks whether the
shipment was worth funding at all, after margin by shipment and freight
variance are counted. An execution layer for global trade needs all three
views before it approves, finances or expedites an order.

## Headline simulated findings

- Working capital: value-weighted lockup of 111.8 days on 240 simulated
  shipments, average locked balance INR 36.65 crore, buyer credit at 50.6%
  of value-days, and collecting on terms releasing about INR 2.58 crore,
  roughly three times the gain from capping documentation and customs
  delays.
- Receivable ageing and buyer risk: 53.0% of the INR 19.18 crore
  outstanding book overdue, top 5 buyers by overdue amount holding 86.7% of
  overdue value, and three buyers already above 100% of credit limit
  utilisation.
- Margin by shipment and freight variance: margin erosion from 19.40%
  planned to 17.98% actual, freight variance the largest bridge item at
  INR 136.6 lakh, and spot bookings paying 17.7% over quoted freight
  against 6.5% on contract bookings.

## Skills and keywords covered honestly

Trade finance, working capital, supply chain, receivable ageing, buyer
risk, margin by shipment, freight variance, DSO, credit limit utilisation,
incoterms, lane analysis, what-if analysis, sensitivity analysis, Python
with pandas, and Excel and SQL style reporting through tidy CSV tables
with GROUP BY style summaries.

## Run everything

From this folder:

    python3 01-trade-shipment-working-capital-lockup-tracker/analysis.py
    python3 02-receivable-ageing-and-buyer-risk-monitor-for-export-orders/analysis.py
    python3 03-margin-by-shipment-and-freight-cost-variance-model/analysis.py

Each script regenerates its CSV outputs and findings.md deterministically
from its fixed seed.
