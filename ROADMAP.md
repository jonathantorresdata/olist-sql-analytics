# Roadmap

Two tracks keep this analysis growing. Each item is one small, self-contained piece of work.

## Track A · Business questions (SQL)

Each question gets `sql/NN_<slug>.sql`, a chart in `docs/img/`, a sanity test in `tests/` and a row in
the README "Key findings" table (question → answer with real numbers → what I would do).

| # | Question | Status |
|---|---|---|
| 07 | How long until a customer's second order? (`LAG` between purchases) | planned |
| 08 | Which product categories cancel most, and does price play a role? | planned |
| 09 | Do instalments raise the ticket? (payments vs order value) | planned |
| 10 | When do customers buy? (weekday × hour heatmap) | planned |
| 11 | How concentrated are sales across sellers? (top 10 % share) | planned |
| 12 | Freight as a share of price by category and state | planned |
| 13 | How big was Black Friday 2017 versus a normal week? | planned |
| 14 | Basket size: how many items and sellers per order? | planned |
| 15 | Which categories get the worst reviews once delays are removed? | planned |
| 16 | Price bands versus review score | planned |
| 17 | Revenue per customer by state (where is each customer worth more?) | planned |
| 18 | Do customers who wait longer come back less? | planned |

## Track B · Automated reporting

Turn the analysis into a report that builds itself, so nobody has to copy numbers by hand.

| Stage | Deliverable | Status |
|---|---|---|
| B1 | `report/kpis.py`: one function per KPI (revenue, orders, average ticket, late rate, review score) with tests | planned |
| B2 | `report/build_report.py --month YYYY-MM`: monthly report in Markdown with KPIs versus the previous month | planned |
| B3 | Excel export: formatted workbook (one sheet per KPI table, totals, number formats, conditional colours) | planned |
| B4 | HTML version of the report with charts, published with GitHub Pages | planned |
| B5 | Scheduled GitHub Actions workflow that rebuilds the report and fails if a KPI check breaks | planned |
| B6 | Automatic "what changed" summary: biggest movers explained in plain sentences | planned |
| B7 | Data-quality alerts before the report is built (row counts, nulls, ranges) | planned |

## Progress log

| Date | Track | Item | Summary |
|---|---|---|---|
