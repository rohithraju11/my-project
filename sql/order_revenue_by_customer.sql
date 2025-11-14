WITH order_totals AS (
    SELECT
        order_id,
        SUM(quantity) AS total_items,
        SUM(line_total) AS items_total
    FROM order_items
    GROUP BY order_id
),
payment_totals AS (
    SELECT
        order_id,
        SUM(amount) AS paid_total
    FROM payments
    GROUP BY order_id
)
SELECT
    u.id AS user_id,
    u.first_name || ' ' || u.last_name AS customer_name,
    COUNT(DISTINCT o.id) AS total_orders,
    COALESCE(SUM(ot.total_items), 0) AS total_items_purchased,
    COALESCE(SUM(pt.paid_total), 0.0) AS total_amount_spent
FROM users u
LEFT JOIN orders o ON o.user_id = u.id
LEFT JOIN order_totals ot ON ot.order_id = o.id
LEFT JOIN payment_totals pt ON pt.order_id = o.id
GROUP BY u.id
ORDER BY total_amount_spent DESC, customer_name ASC;
