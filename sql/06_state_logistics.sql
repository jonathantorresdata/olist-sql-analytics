-- Logistics by customer state: delivery time, late rate and freight as a share of the product price.
-- Only states with at least 500 delivered orders, to avoid conclusions from tiny samples.
WITH order_totals AS (
    SELECT order_id, SUM(price) AS price, SUM(freight_value) AS freight
    FROM order_items
    GROUP BY order_id
)
SELECT
    c.customer_state                                                          AS state,
    COUNT(*)                                                                  AS orders,
    ROUND(AVG(date_diff('day', o.order_purchase_timestamp::DATE,
                               o.order_delivered_customer_date::DATE)), 1)    AS avg_delivery_days,
    ROUND(100.0 * AVG(CASE WHEN o.order_delivered_customer_date::DATE
                               > o.order_estimated_delivery_date::DATE THEN 1 ELSE 0 END), 1) AS late_pct,
    ROUND(100.0 * SUM(t.freight) / SUM(t.price), 1)                           AS freight_pct_of_price
FROM orders o
JOIN customers c    ON c.customer_id = o.customer_id
JOIN order_totals t ON t.order_id = o.order_id
WHERE o.order_status = 'delivered'
  AND o.order_delivered_customer_date IS NOT NULL
GROUP BY c.customer_state
HAVING COUNT(*) >= 500
ORDER BY avg_delivery_days DESC;
