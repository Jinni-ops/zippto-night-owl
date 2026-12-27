-- Q1: Cleaned delivered orders
SELECT COUNT(*) AS delivered_orders
FROM delivered;

-- Q2: Ranked net GMV by city
SELECT city,
       ROUND(SUM(net_gmv), 2) AS net_gmv,
       RANK() OVER (
           ORDER BY SUM(net_gmv) DESC
       ) AS city_rank
FROM period
GROUP BY city
ORDER BY city_rank;

-- Q3: Night order share
SELECT ROUND(
    100.0 * COUNT(CASE WHEN hour_band = 'Night'
                       THEN 1 END) / COUNT(*), 2
) AS night_order_percentage
FROM period;

-- Q4: Day and night AOV
SELECT hour_band,
       ROUND(AVG(gmv), 2) AS average_order_value
FROM period
GROUP BY hour_band
ORDER BY hour_band;

-- Q5: Day and night on-time percentage
SELECT hour_band,
       ROUND(100.0 * AVG(
           CAST(on_time AS INTEGER)
       ), 2) AS on_time_percentage
FROM period
GROUP BY hour_band
ORDER BY hour_band;

-- Q6: Contribution margin per order
SELECT hour_band,
       ROUND(
           (SUM(variable_margin) -
            CASE WHEN hour_band = 'Night'
                 THEN (SELECT SUM(fixed_cost)
                       FROM store_nights)
                 ELSE 0 END)
           / COUNT(*), 2
       ) AS margin_per_order
FROM period
GROUP BY hour_band
ORDER BY hour_band;

-- Q7: Worst-performing night city
WITH fixed_costs AS (
    SELECT city, SUM(fixed_cost) AS fixed_cost
    FROM store_nights
    GROUP BY city
)
SELECT p.city,
       ROUND(
           (SUM(p.variable_margin) -
            MAX(f.fixed_cost)) / COUNT(*), 2
       ) AS night_margin_per_order
FROM period p
JOIN fixed_costs f ON p.city = f.city
WHERE p.hour_band = 'Night'
GROUP BY p.city
ORDER BY night_margin_per_order
LIMIT 1;

-- Q8: Night customer repeat rate
WITH customer_orders AS (
    SELECT customer_id, COUNT(*) AS orders
    FROM period
    WHERE hour_band = 'Night'
    GROUP BY customer_id
)
SELECT ROUND(
    100.0 * COUNT(CASE WHEN orders >= 2
                       THEN 1 END) / COUNT(*), 2
) AS night_repeat_rate
FROM customer_orders;

-- Q9: Day and night refund rate
SELECT hour_band,
       ROUND(
           100.0 * SUM(refund_amount) / SUM(gmv),
           2
       ) AS refund_rate
FROM period
GROUP BY hour_band
ORDER BY hour_band;

-- Q10: Duplicate rows removed
SELECT COUNT(*) - COUNT(DISTINCT order_id)
       AS duplicate_rows_removed
FROM raw_orders;

-- Q11: Raw UTC timestamp rows
SELECT COUNT(*) AS utc_rows
FROM raw_orders
WHERE created_at LIKE '%Z';

-- Q12: Experiment orders per user and lift
WITH user_orders AS (
    SELECT a.customer_id,
           a.experiment_group,
           COUNT(p.order_id) AS night_orders
    FROM assignment a
    LEFT JOIN period p
      ON a.customer_id = p.customer_id
      AND p.hour_band = 'Night'
    GROUP BY a.customer_id, a.experiment_group
),
group_stats AS (
    SELECT experiment_group,
           AVG(night_orders) AS orders_per_user
    FROM user_orders
    GROUP BY experiment_group
),
comparison AS (
    SELECT
        MAX(CASE WHEN experiment_group = 'control'
            THEN orders_per_user END) AS control,
        MAX(CASE WHEN experiment_group = 'free_delivery'
            THEN orders_per_user END) AS free_delivery
    FROM group_stats
)
SELECT ROUND(control, 4) AS control_orders_per_user,
       ROUND(free_delivery, 4) AS free_orders_per_user,
       ROUND(100.0 * (free_delivery / control - 1), 2)
           AS percentage_lift
FROM comparison;

