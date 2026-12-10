WITH category_purchases AS (
    SELECT c.customer_unique_id AS shopper,
           o.order_purchase_timestamp AS purchased_at,
           p.product_category_name AS category
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    JOIN order_items AS oi ON oi.order_id = o.order_id
    JOIN products AS p ON p.product_id = oi.product_id
    WHERE p.product_category_name IS NOT NULL AND p.product_category_name <> ''
),
popular AS (
    SELECT category, COUNT(*) AS items_bought
    FROM category_purchases
    WHERE purchased_at < '2018-07-01'
    GROUP BY category
    ORDER BY items_bought DESC, category
    LIMIT 5
),
actual AS (
    SELECT DISTINCT cp.shopper, cp.category
    FROM category_purchases AS cp
    JOIN july_snapshot AS s ON s.customer_unique_id = cp.shopper
    WHERE s.repurchased = 1 AND cp.purchased_at >= '2018-07-01'
      AND cp.purchased_at < date('2018-07-01', '+30 days')
),
shoppers AS (
    SELECT shopper, COUNT(*) AS categories_bought FROM actual GROUP BY shopper
),
history AS (
    SELECT cp.shopper, cp.category, COUNT(*) AS items_bought
    FROM category_purchases AS cp
    JOIN shoppers AS s ON s.shopper = cp.shopper
    WHERE cp.purchased_at >= date('2018-07-01', '-90 days')
      AND cp.purchased_at < '2018-07-01'
    GROUP BY cp.shopper, cp.category
),
candidates AS (
    SELECT shopper, category, items_bought, 1 AS from_history FROM history
    UNION ALL
    SELECT s.shopper, p.category, p.items_bought, 0 AS from_history
    FROM shoppers AS s CROSS JOIN popular AS p
    WHERE NOT EXISTS (
        SELECT 1 FROM history AS h WHERE h.shopper = s.shopper AND h.category = p.category
    )
),
ranked AS (
    SELECT shopper, category, ROW_NUMBER() OVER (
        PARTITION BY shopper ORDER BY from_history DESC, items_bought DESC, category
    ) AS rank
    FROM candidates
),
recommendations AS (
    SELECT 'Shared' AS method, s.shopper, p.category
    FROM shoppers AS s
    CROSS JOIN popular AS p
    UNION ALL
    SELECT 'Personalized', shopper, category
    FROM ranked
    WHERE rank <= 5
), shopper_scores AS (
    SELECT r.method, r.shopper, s.categories_bought, COUNT(a.category) AS matches
    FROM recommendations AS r
    JOIN shoppers AS s ON s.shopper = r.shopper
    LEFT JOIN actual AS a ON a.shopper = r.shopper AND a.category = r.category
    GROUP BY r.method, r.shopper, s.categories_bought
)
SELECT method, COUNT(*) AS shoppers_evaluated,
       ROUND(AVG(matches / 5.0), 4) AS precision_at_5,
       ROUND(AVG(1.0 * matches / categories_bought), 4) AS recall_at_5
FROM shopper_scores
GROUP BY method
ORDER BY method DESC;
