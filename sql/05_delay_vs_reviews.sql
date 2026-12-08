-- Does late delivery hurt review scores? Delivered orders grouped by delay against the promised date.
-- Reviews are averaged per order first (some orders have 2 reviews) so the JOIN cannot duplicate orders.
WITH order_review AS (
    SELECT order_id, AVG(review_score) AS review_score
    FROM reviews
    GROUP BY order_id
),
delivered AS (
    SELECT
        o.order_id,
        date_diff('day', o.order_estimated_delivery_date::DATE,
                         o.order_delivered_customer_date::DATE) AS delay_days,
        r.review_score
    FROM orders o
    JOIN order_review r ON r.order_id = o.order_id
    WHERE o.order_status = 'delivered'
      AND o.order_delivered_customer_date IS NOT NULL
)
SELECT
    CASE
        WHEN delay_days <= -8 THEN '1. 8+ days early'
        WHEN delay_days <= -1 THEN '2. 1-7 days early'
        WHEN delay_days =  0  THEN '3. On the promised day'
        WHEN delay_days <=  7 THEN '4. 1-7 days late'
        WHEN delay_days <= 14 THEN '5. 8-14 days late'
        ELSE                       '6. 15+ days late'
    END                                                         AS delay_bucket,
    COUNT(*)                                                    AS orders,
    ROUND(AVG(review_score), 2)                                 AS avg_review,
    ROUND(100.0 * AVG(CASE WHEN review_score <= 2 THEN 1 ELSE 0 END), 1) AS bad_review_pct
FROM delivered
GROUP BY 1
ORDER BY 1;
