WITH views AS (
    SELECT session_id, device, MIN(event_time) AS viewed_at
    FROM events
    WHERE event_name = 'product_view'
    GROUP BY session_id, device
),
carts AS (
    SELECT v.*, MIN(e.event_time) AS cart_at
    FROM views AS v
    LEFT JOIN events AS e
        ON e.session_id = v.session_id AND e.device = v.device
        AND e.event_name = 'add_to_cart' AND e.event_time > v.viewed_at
    GROUP BY v.session_id, v.device
),
checkouts AS (
    SELECT c.*, MIN(e.event_time) AS checkout_at
    FROM carts AS c
    LEFT JOIN events AS e
        ON e.session_id = c.session_id AND e.device = c.device
        AND e.event_name = 'checkout' AND e.event_time > c.cart_at
    GROUP BY c.session_id, c.device
),
purchases AS (
    SELECT c.*, MIN(e.event_time) AS purchased_at
    FROM checkouts AS c
    LEFT JOIN events AS e
        ON e.session_id = c.session_id AND e.device = c.device
        AND e.event_name = 'purchase' AND e.event_time > c.checkout_at
    GROUP BY c.session_id, c.device
)
SELECT device,
       COUNT(*) AS views,
       COUNT(cart_at) AS carts,
       COUNT(checkout_at) AS checkouts,
       COUNT(purchased_at) AS purchases,
       ROUND(100.0 * COUNT(cart_at) / COUNT(*), 2) AS view_to_cart_pct,
       ROUND(100.0 * COUNT(checkout_at) / NULLIF(COUNT(cart_at), 0), 2) AS cart_to_checkout_pct,
       ROUND(100.0 * COUNT(purchased_at) / NULLIF(COUNT(checkout_at), 0), 2) AS checkout_to_purchase_pct,
       ROUND(100.0 * COUNT(purchased_at) / COUNT(*), 2) AS view_to_purchase_pct
FROM purchases
GROUP BY device
ORDER BY device;
