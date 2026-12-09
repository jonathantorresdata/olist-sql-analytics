-- RFM segmentation: Recency (days since last order), Frequency (orders), Monetary (spend).
-- Most people buy only once, so frequency splits "repeat" vs "one-time" and
-- recency/monetary are scored 1-5 with NTILE (5 = best).
-- customer_unique_id breaks ties so every run puts the same customers in the same bucket.
WITH customer_orders AS (
    SELECT
        c.customer_unique_id,
        o.order_id,
        o.order_purchase_timestamp::DATE AS order_date,
        SUM(i.price)                     AS order_value
    FROM orders o
    JOIN customers c   ON c.customer_id = o.customer_id
    JOIN order_items i ON i.order_id = o.order_id
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1, 2, 3
),
rfm AS (
    SELECT
        customer_unique_id,
        date_diff('day', MAX(order_date), (SELECT MAX(order_date) FROM customer_orders)) AS recency_days,
        COUNT(*)          AS frequency,
        SUM(order_value)  AS monetary
    FROM customer_orders
    GROUP BY customer_unique_id
),
scored AS (
    SELECT
        *,
        NTILE(5) OVER (ORDER BY recency_days DESC, customer_unique_id) AS r_score,
        NTILE(5) OVER (ORDER BY monetary, customer_unique_id)          AS m_score
    FROM rfm
),
segmented AS (
    SELECT
        *,
        CASE
            WHEN frequency >= 2                   THEN '1. Repeat customers'
            WHEN r_score >= 4 AND m_score >= 4    THEN '2. Recent big spenders'
            WHEN r_score <= 2 AND m_score >= 4    THEN '3. Big spenders at risk'
            WHEN r_score >= 4                     THEN '4. Recent small spenders'
            ELSE                                       '5. Lapsed small spenders'
        END AS segment
    FROM scored
)
SELECT
    segment,
    COUNT(*)                                                  AS customers,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1)        AS customers_pct,
    ROUND(SUM(monetary), 2)                                   AS revenue,
    ROUND(100.0 * SUM(monetary) / SUM(SUM(monetary)) OVER (), 1) AS revenue_pct,
    ROUND(AVG(monetary), 2)                                   AS avg_spend,
    ROUND(AVG(recency_days), 0)                               AS avg_recency_days
FROM segmented
GROUP BY segment
ORDER BY segment;
