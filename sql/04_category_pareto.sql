-- Pareto: how many product categories make 80 % of revenue?
-- Categories are translated to English; missing ones become 'unknown'.
WITH category_revenue AS (
    SELECT
        COALESCE(t.product_category_name_english, p.product_category_name, 'unknown') AS category,
        SUM(i.price) AS revenue
    FROM order_items i
    JOIN orders o   ON o.order_id = i.order_id
    JOIN products p ON p.product_id = i.product_id
    LEFT JOIN category_translation t ON t.product_category_name = p.product_category_name
    WHERE o.order_status NOT IN ('canceled', 'unavailable')
    GROUP BY 1
)
SELECT
    RANK() OVER (ORDER BY revenue DESC)                                       AS rank,
    category,
    ROUND(revenue, 2)                                                         AS revenue,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 2)                          AS revenue_pct,
    ROUND(100.0 * SUM(revenue) OVER (ORDER BY revenue DESC
                                     ROWS UNBOUNDED PRECEDING)
                / SUM(revenue) OVER (), 2)                                    AS cumulative_pct
FROM category_revenue
ORDER BY revenue DESC;
