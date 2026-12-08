-- Cohort retention: of the people who bought for the first time in month X,
-- what share bought again 1, 2, ... 6 months later?
-- A person is customer_unique_id (customer_id changes with every order).
WITH purchases AS (
    SELECT DISTINCT
        c.customer_unique_id,
        date_trunc('month', o.order_purchase_timestamp)::DATE AS month
    FROM orders o
    JOIN customers c ON c.customer_id = o.customer_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
),
first_purchase AS (
    SELECT customer_unique_id, MIN(month) AS cohort_month
    FROM purchases
    GROUP BY customer_unique_id
),
activity AS (
    SELECT
        f.cohort_month,
        date_diff('month', f.cohort_month, p.month) AS month_number,
        p.customer_unique_id
    FROM purchases p
    JOIN first_purchase f USING (customer_unique_id)
),
cohort_size AS (
    SELECT cohort_month, COUNT(*) AS customers
    FROM first_purchase
    GROUP BY cohort_month
)
SELECT
    a.cohort_month,
    a.month_number,
    s.customers                                             AS cohort_customers,
    COUNT(DISTINCT a.customer_unique_id)                    AS active_customers,
    ROUND(100.0 * COUNT(DISTINCT a.customer_unique_id) / s.customers, 2) AS retention_pct
FROM activity a
JOIN cohort_size s USING (cohort_month)
WHERE a.cohort_month BETWEEN DATE '2017-01-01' AND DATE '2018-02-01'
  AND a.month_number BETWEEN 0 AND 6
GROUP BY a.cohort_month, a.month_number, s.customers
ORDER BY a.cohort_month, a.month_number;
