# Olist e-commerce: business analysis with SQL and Python

[![CI](https://github.com/jonathantorresdata/olist-sql-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/jonathantorresdata/olist-sql-analytics/actions/workflows/ci.yml)

Six business questions about a real Brazilian marketplace (Olist, ~100k orders, 2016-2018),
answered with SQL on DuckDB, checked with tests and turned into charts and recommendations.

**Stack:** SQL (DuckDB) · Python (pandas, matplotlib) · pytest

## Key findings

| # | Question | Answer | What I would do |
|---|---|---|---|
| 1 | How is revenue evolving? | Grew ~7x during 2017 (120k → ~1M BRL/month), then **flat in 2018** | Growth now has to come from existing customers, not only new ones |
| 2 | Do new customers come back? | **Less than 1 %** buy again in any of the next 6 months; only 3 % ever repeat | Post-purchase emails and a second-order coupon |
| 3 | Who are the valuable customers? | **14,010 "big spenders at risk"** (15 % of customers) made **29 % of revenue** and have not bought for ~400 days | First target for a win-back campaign |
| 4 | Is revenue concentrated in a few categories? | No: it takes **18 of 74 categories** to reach 80 % | Category managers per group, not a single "hero" category |
| 5 | Do late deliveries hurt reviews? | Early: 9 % bad reviews · 1-7 days late: **49 %** · 8+ days late: **80 %** | Delivery promise is the cheapest lever on reviews (see below) |
| 6 | Where is logistics weakest? | Northern states wait up to **2.7x longer** than São Paulo (23.7 vs 8.7 days) and pay up to 26 % of the price in freight | Regional carriers or a warehouse in the Northeast |

Extra insight from question 5: **74 % of deliveries arrive 8+ days before the promised date**,
so the promise is very conservative. That protects reviews, but a long promised date can also
cost sales at checkout: worth an A/B test.

![Monthly revenue](docs/img/01_monthly_revenue.png)
![Cohort retention](docs/img/02_cohort_retention.png)
![RFM segments](docs/img/03_rfm_segments.png)
![Category Pareto](docs/img/04_category_pareto.png)
![Delays vs reviews](docs/img/05_delay_vs_reviews.png)
![Delivery days by state](docs/img/06_state_logistics.png)

## How each question is answered

| File | SQL techniques |
|---|---|
| [sql/01_monthly_revenue.sql](sql/01_monthly_revenue.sql) | CTE, `date_trunc`, `LAG` for month-over-month growth, moving average with a window frame |
| [sql/02_cohort_retention.sql](sql/02_cohort_retention.sql) | Chained CTEs, first purchase with `MIN`, `date_diff` in months, distinct counts |
| [sql/03_rfm_segments.sql](sql/03_rfm_segments.sql) | `NTILE(5)` scores, `CASE WHEN` segments, share of total with `SUM(...) OVER ()` |
| [sql/04_category_pareto.sql](sql/04_category_pareto.sql) | `LEFT JOIN` + `COALESCE` for missing translations, `RANK`, running total |
| [sql/05_delay_vs_reviews.sql](sql/05_delay_vs_reviews.sql) | Aggregate **before** joining (orders with 2 reviews must not be counted twice), `CASE` buckets |
| [sql/06_state_logistics.sql](sql/06_state_logistics.sql) | `HAVING` to keep only samples of 500+ orders, ratios of sums (not averages of ratios) |

## Data decisions

- **A customer is `customer_unique_id`.** Olist creates a new `customer_id` for every order, so counting
  `customer_id` would make every customer look new and retention would be 0 %.
- **Canceled and unavailable orders are excluded** from revenue; delivery analyses use only delivered
  orders with a delivery date.
- **Complete months only** (2017-01 to 2018-08) for trends: the first and last months of the dataset
  have almost no orders and would fake a rise and a crash.
- **Revenue = product price** (freight excluded), so it measures what customers buy, not shipping.

## Quality checks

`tests/test_analyses.py` checks that the numbers obey the rules of the business: month 0 of every
cohort is 100 %, RFM segments add up to 100 % of customers and revenue, the Pareto curve ends at
100 %, and the delay buckets contain exactly one row per delivered order (no JOIN duplicates).

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_data.py      # 9 CSV files into data/raw/
python analysis/build_db.py          # load them into data/olist.duckdb
python analysis/run_analysis.py      # results to outputs/, charts to docs/img/
pytest -q
```

Data: [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (CC BY-NC-SA 4.0).
