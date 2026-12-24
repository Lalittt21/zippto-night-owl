-- Queries run against the local database created by src/build_answer_db.py.
-- Dates and hours use IST. Only delivered, cleaned orders enter orders.
-- Q1
SELECT COUNT(*) AS delivered_orders FROM orders;

-- Q2
SELECT city, ROUND(SUM(net_gmv), 2) AS net_gmv_inr
FROM orders WHERE since_launch = 1
GROUP BY city ORDER BY net_gmv_inr DESC;

-- Q3
SELECT ROUND(100.0 * SUM(night) / COUNT(*), 4) AS night_share_pct
FROM orders WHERE since_launch = 1;

-- Q4
SELECT CASE WHEN night = 1 THEN 'Night' ELSE 'Day' END AS band,
       COUNT(*) AS orders, ROUND(AVG(gmv), 2) AS aov_inr
FROM orders WHERE since_launch = 1 GROUP BY night ORDER BY night DESC;

-- Q5
SELECT CASE WHEN night = 1 THEN 'Night' ELSE 'Day' END AS band,
       ROUND(100.0 * AVG(on_time), 4) AS on_time_pct
FROM orders WHERE since_launch = 1 GROUP BY night ORDER BY night DESC;

-- Q6
SELECT 'Night' AS band,
       ROUND((SUM(variable_cm) - (SELECT SUM(cost) FROM store_nights)) / COUNT(*), 2) AS cm_per_order
FROM orders WHERE since_launch = 1 AND night = 1
UNION ALL
SELECT 'Day', ROUND(AVG(variable_cm), 2)
FROM orders WHERE since_launch = 1 AND night = 0;

-- Q7
WITH operating AS (
  SELECT city, COUNT(*) AS orders, SUM(variable_cm) AS variable_cm
  FROM orders WHERE since_launch = 1 AND night = 1 GROUP BY city
), fixed AS (
  SELECT city, SUM(cost) AS cost FROM store_nights GROUP BY city
)
SELECT o.city, o.orders, ROUND((o.variable_cm - COALESCE(f.cost, 0)) / o.orders, 2) AS cm_per_order
FROM operating o LEFT JOIN fixed f ON o.city = f.city
ORDER BY cm_per_order ASC LIMIT 1;

-- Q8
WITH customers AS (
  SELECT customer_id, COUNT(*) AS night_orders FROM orders
  WHERE since_launch = 1 AND night = 1 GROUP BY customer_id
)
SELECT COUNT(*) AS night_customers, SUM(CASE WHEN night_orders >= 2 THEN 1 ELSE 0 END) AS repeat_customers,
       ROUND(100.0 * AVG(CASE WHEN night_orders >= 2 THEN 1.0 ELSE 0.0 END), 4) AS repeat_pct
FROM customers;

-- Q9
SELECT CASE WHEN night = 1 THEN 'Night' ELSE 'Day' END AS band,
       ROUND(-100.0 * SUM(refund_gmv) / SUM(gmv), 4) AS refund_pct
FROM orders WHERE since_launch = 1 GROUP BY night ORDER BY night DESC;

-- Q10
SELECT value AS duplicate_rows_removed FROM audit WHERE metric = 'total_duplicate_rows_removed';

-- Q11
SELECT value AS raw_utc_rows FROM audit WHERE metric = 'raw_utc_stamped_rows';

-- Q12
WITH counts AS (
  SELECT customer_id, COUNT(*) AS night_orders FROM orders
  WHERE since_launch = 1 AND night = 1 GROUP BY customer_id
), rates AS (
  SELECT a.experiment_group, AVG(COALESCE(c.night_orders, 0) * 1.0) AS orders_per_user
  FROM assignments a LEFT JOIN counts c ON a.customer_id = c.customer_id
  GROUP BY a.experiment_group
)
SELECT (SELECT orders_per_user FROM rates WHERE experiment_group = 'free_delivery') AS free_delivery,
       (SELECT orders_per_user FROM rates WHERE experiment_group = 'control') AS control,
       100.0 * ((SELECT orders_per_user FROM rates WHERE experiment_group = 'free_delivery') /
                (SELECT orders_per_user FROM rates WHERE experiment_group = 'control') - 1) AS lift_pct;
