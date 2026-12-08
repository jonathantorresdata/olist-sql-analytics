-- Monthly revenue, order count, month-over-month growth and 3-month moving average.
-- Scope: complete months only (2017-01 to 2018-08); canceled and unavailable orders excluded.
WITH monthly AS (
    SELECT
        date_trunc('month', o.order_purchase_timestamp)::DATE AS month,
        COUNT(DISTINCT o.order_id)                            AS orders,
        SUM(i.price)                                          AS revenue
    FROM orders o
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
      AND o.order_purchase_timestamp >= DATE '2017-01-01'
      AND o.order_purchase_timestamp <  DATE '2018-09-01'
    GROUP BY 1
)
SELECT
    month,
    orders,
    ROUND(revenue, 2)                                                        AS revenue,
    ROUND(revenue / orders, 2)                                               AS avg_order_value,
    ROUND(100.0 * (revenue / LAG(revenue) OVER (ORDER BY month) - 1), 1)     AS mom_growth_pct,
    ROUND(AVG(revenue) OVER (ORDER BY month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS revenue_3m_avg
FROM monthly
ORDER BY month;
