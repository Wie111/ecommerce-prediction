CREATE TEMP TABLE top_categories AS
SELECT p.product_category_name AS category, COUNT(*) AS items_purchased
FROM order_items AS oi
JOIN products AS p ON oi.product_id = p.product_id
JOIN orders AS o ON oi.order_id = o.order_id
WHERE p.product_category_name IS NOT NULL
  AND p.product_category_name <> ''
  AND o.order_purchase_timestamp < '2018-07-01'
GROUP BY p.product_category_name
ORDER BY items_purchased DESC, category
LIMIT 5;

SELECT category, items_purchased
FROM top_categories
ORDER BY items_purchased DESC, category;

WITH july_categories AS (
    SELECT DISTINCT s.customer_unique_id, p.product_category_name AS category
    FROM july_snapshot AS s
    JOIN customers AS c ON c.customer_unique_id = s.customer_unique_id
    JOIN orders AS o ON o.customer_id = c.customer_id
    JOIN order_items AS oi ON oi.order_id = o.order_id
    JOIN products AS p ON oi.product_id = p.product_id
    WHERE s.repurchased = 1
      AND o.order_purchase_timestamp >= '2018-07-01'
      AND o.order_purchase_timestamp < date('2018-07-01', '+30 days')
      AND p.product_category_name IS NOT NULL
      AND p.product_category_name <> ''
),
shopper_scores AS (
    SELECT customer_unique_id,
           COUNT(*) AS categories_bought,
           SUM(category IN (SELECT category FROM top_categories)) AS matches
    FROM july_categories
    GROUP BY customer_unique_id
)
SELECT COUNT(*) AS shoppers_evaluated,
       ROUND(AVG(matches / 5.0), 4) AS precision_at_5,
       ROUND(AVG(1.0 * matches / categories_bought), 4) AS recall_at_5
FROM shopper_scores;
