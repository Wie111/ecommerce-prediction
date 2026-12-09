.bail on
.import --csv olist_orders_dataset.csv orders
.import --csv olist_customers_dataset.csv customers
.import --csv olist_order_items_dataset.csv order_items
.import --csv olist_products_dataset.csv products

SELECT COUNT(*) AS orders FROM orders;
SELECT COUNT(*) AS customer_rows FROM customers;
SELECT COUNT(DISTINCT customer_unique_id) AS distinct_shoppers FROM customers;
SELECT COUNT(*) AS item_rows FROM order_items;
SELECT COUNT(*) AS unmatched_orders
FROM orders AS o
LEFT JOIN customers AS c ON o.customer_id = c.customer_id
WHERE c.customer_id IS NULL;
