# Marketing Campaign Optimization Dashboard (A/B Testing + SQL + Pandas)

This project simulates **digital advertising campaign performance** and provides:

- A synthetic campaign performance dataset (impressions, clicks, conversions, cost)
- SQL-style queries (as .sql files) for KPI aggregation and A/B test analysis
- A Python analytics script (Pandas) for:
  - CTR, CVR, CPC, CPA, ROI
  - A/B test evaluation (T-test)
- A Streamlit dashboard that visualizes campaign metrics and A/B uplift

## 1. Setup Environment

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

pip install -r requirements.txt
```

## 2. Generate Synthetic Campaign Data

```bash
python src/generate_campaign_data.py --out data/campaign_performance.csv --days 30
```

This generates multiple campaigns with A/B variants.

## 3. Run Analysis Script (Pandas + "SQL-style" logic)

```bash
python src/analyze_campaigns.py   --data data/campaign_performance.csv   --summary outputs/summary.csv   --ab_report outputs/ab_report.json
```

## 4. Run Streamlit Dashboard

```bash
streamlit run app/dashboard.py
```

Dashboard features:

- Global metrics overview
- Campaign-level table with KPIs
- A/B test comparison for selected campaign
- Basic significance testing (t-test) for difference in conversion rate

## 5. SQL Examples

Check the `sql/` folder for example SQL queries that mirror the Pandas logic.
