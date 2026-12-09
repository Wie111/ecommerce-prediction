CREATE TABLE ${month}_snapshot AS
WITH order_totals AS (
    SELECT order_id, SUM(CAST(price AS REAL)) AS item_total
    FROM order_items
    GROUP BY order_id
),
repeat_buyers AS (
    SELECT DISTINCT c.customer_unique_id
    FROM orders AS o
    JOIN customers AS c ON o.customer_id = c.customer_id
    WHERE o.order_purchase_timestamp >= '2018-06-01'
      AND o.order_purchase_timestamp < date('2018-06-01', '+30 days')
)
SELECT c.customer_unique_id,
       CAST(julianday('2018-06-01') -
            julianday(date(MAX(o.order_purchase_timestamp))) AS INTEGER)
           AS days_since_last_order,
       COUNT(DISTINCT o.order_id) AS orders_in_last_90_days,
       ROUND(SUM(t.item_total), 2) AS item_spending,
       CASE WHEN r.customer_unique_id IS NULL THEN 0 ELSE 1 END AS repurchased
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
LEFT JOIN order_totals AS t ON o.order_id = t.order_id
LEFT JOIN repeat_buyers AS r ON c.customer_unique_id = r.customer_unique_id
WHERE o.order_purchase_timestamp >= date('2018-06-01', '-90 days')
  AND o.order_purchase_timestamp < '2018-06-01'
GROUP BY c.customer_unique_id, r.customer_unique_id;

SELECT COUNT(*) AS shoppers, SUM(repurchased) AS repeat_buyers
FROM ${month}_snapshot;

CREATE TABLE ${month}_snapshot AS
WITH order_totals AS (
    SELECT order_id, SUM(CAST(price AS REAL)) AS item_total
    FROM order_items
    GROUP BY order_id
),
repeat_buyers AS (
    SELECT DISTINCT c.customer_unique_id
    FROM orders AS o
    JOIN customers AS c ON o.customer_id = c.customer_id
    WHERE o.order_purchase_timestamp >= '2018-07-01'
      AND o.order_purchase_timestamp < date('2018-07-01', '+30 days')
)
SELECT c.customer_unique_id,
       CAST(julianday('2018-07-01') -
            julianday(date(MAX(o.order_purchase_timestamp))) AS INTEGER)
           AS days_since_last_order,
       COUNT(DISTINCT o.order_id) AS orders_in_last_90_days,
       ROUND(SUM(t.item_total), 2) AS item_spending,
       CASE WHEN r.customer_unique_id IS NULL THEN 0 ELSE 1 END AS repurchased
FROM orders AS o
JOIN customers AS c ON o.customer_id = c.customer_id
LEFT JOIN order_totals AS t ON o.order_id = t.order_id
LEFT JOIN repeat_buyers AS r ON c.customer_unique_id = r.customer_unique_id
WHERE o.order_purchase_timestamp >= date('2018-07-01', '-90 days')
  AND o.order_purchase_timestamp < '2018-07-01'
GROUP BY c.customer_unique_id, r.customer_unique_id;

SELECT COUNT(*) AS shoppers, SUM(repurchased) AS repeat_buyers
FROM ${month}_snapshot;
