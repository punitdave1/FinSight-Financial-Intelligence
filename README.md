# FinSight — Financial Intelligence
Independent corporate finance analytics demonstration by Punit Dave. A fictional diversified business grows revenue while margins decline. Analyze synthetic transactions, P&L, budget variances, profitability, break-even and scenarios.

## Run locally
Python 3.11 recommended.
```bash
pip install -r requirements.txt
python -m src.engine
python -m pytest -q
streamlit run app.py
```
The generator creates 50,000 deterministic transactions across 36 months and five divisions. SQLite is generated locally; the dashboard uses the same deterministic generator. Export CSV from the dashboard for Power BI. SQL examples are in `sql/financial_queries.sql`.

## Methodology and limitations
INR; 2023–2025 synthetic revenue totals of 120, 145 and 180 crore. Costs are simulated; actual margins differ slightly from illustrative planning targets. EBITDA excludes depreciation and interest. Net profit assumes 25% tax on positive aggregated pretax profit, not statutory tax accounting. Budget figures are synthetic transaction-level proxies. Break-even assumes constant contribution ratio. Scenario costs scale with volume and inflation except fixed costs, which scale only with inflation. Forecast is a simple linear trend without out-of-sample validation. No actual employer data, savings or deployment claimed. Working capital, native Power BI reports and advanced forecast validation are future work.

## Verification
Seven automated tests passed locally covering data integrity, revenue targets, accounting identities, duplicate rejection, scenarios, forecast and database creation. Dashboard browser execution has not been verified.
