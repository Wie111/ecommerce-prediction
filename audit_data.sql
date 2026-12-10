-- Checks use the same all-status scope as the existing experiments.
SELECT COUNT(*) AS orders,
       COUNT(*) - COUNT(DISTINCT order_id) AS duplicate_or_missing_order_ids,
       SUM(datetime(order_purchase_timestamp) IS NULL) AS invalid_purchase_times
FROM orders;

SELECT COUNT(*) AS orders_without_customer
FROM orders AS o
LEFT JOIN customers AS c ON c.customer_id = o.customer_id
WHERE c.customer_id IS NULL;

SELECT COUNT(*) AS products,
       SUM(NULLIF(TRIM(product_category_name), '') IS NULL) AS missing_categories
FROM products;

SELECT COUNT(*) AS item_rows,
       SUM(p.product_id IS NULL) AS items_without_product,
       SUM(NULLIF(TRIM(p.product_category_name), '') IS NULL) AS items_without_category
FROM order_items AS i
LEFT JOIN products AS p ON p.product_id = i.product_id;

SELECT COUNT(*) AS duplicate_item_key_groups
FROM (
    SELECT order_id, order_item_id
    FROM order_items
    GROUP BY order_id, order_item_id
    HAVING COUNT(*) > 1
);

SELECT COUNT(*) AS shoppers,
       SUM(order_count = 1) AS shoppers_with_one_order,
       SUM(order_count > 1) AS shoppers_with_multiple_orders
FROM (
    SELECT c.customer_unique_id, COUNT(DISTINCT o.order_id) AS order_count
    FROM orders AS o
    JOIN customers AS c ON c.customer_id = o.customer_id
    GROUP BY c.customer_unique_id
);

SELECT order_status, COUNT(*) AS orders
FROM orders
GROUP BY order_status
ORDER BY orders DESC;

SELECT 'June' AS snapshot, COUNT(*) AS shoppers, SUM(repurchased) AS repeat_buyers
FROM june_snapshot
UNION ALL
SELECT 'July', COUNT(*), SUM(repurchased)
FROM july_snapshot;
