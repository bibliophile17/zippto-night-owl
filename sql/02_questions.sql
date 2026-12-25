-- Q1
SELECT count(*) AS delivered_orders FROM orders;
-- Q2
SELECT city, round(sum(gmv-refund),2) AS net_gmv FROM orders WHERE post GROUP BY 1 ORDER BY 2 DESC;
-- Q3
SELECT round(100*avg(night::INT),2) AS night_share_pct FROM orders WHERE post;
-- Q4
SELECT night, round(avg(gmv),2) AS aov FROM orders WHERE post GROUP BY 1 ORDER BY 1;
-- Q5
SELECT night, round(100*avg(on_time::INT),2) AS on_time_pct FROM orders WHERE post GROUP BY 1 ORDER BY 1;
-- Q6 (store-night cost taken from the calendar, so empty store-nights are included)
SELECT night, round((sum(net_rev-rider-packaging) - CASE WHEN night THEN (SELECT sum(cost) FROM store_nights) ELSE 0 END)/count(*),2) AS cm_per_order
FROM econ WHERE post GROUP BY night ORDER BY night;
-- Q7
WITH v AS (SELECT city, sum(net_rev-rider-packaging) m, count(*) n FROM econ WHERE post AND night GROUP BY 1),
s AS (SELECT city, sum(cost) c FROM store_nights GROUP BY 1)
SELECT city, round((m-c)/n,2) AS night_cm_per_order FROM v JOIN s USING(city) ORDER BY 2;
-- Q8
SELECT round(100*avg((n>=2)::INT),2) AS night_repeat_pct FROM
  (SELECT customer_id, count(*) n FROM orders WHERE post AND night GROUP BY 1);
-- Q9
SELECT night, round(100*sum(refund)/sum(gmv),3) AS refund_rate_pct FROM orders WHERE post GROUP BY 1 ORDER BY 1;
-- Q10
SELECT (SELECT count(*) FROM typed)-(SELECT count(*) FROM dedup) AS duplicate_rows_removed;
-- Q11
SELECT count(*) AS utc_rows FROM typed WHERE created_at LIKE '%Z';
-- Q12
WITH a AS (SELECT experiment_group grp, count(*) users FROM 'data/experiment_assignment.csv' GROUP BY 1),
n AS (SELECT grp, count(*) orders FROM orders WHERE post AND night GROUP BY 1),
x AS (SELECT grp, orders, users, orders*1.0/users AS per_user FROM a JOIN n USING(grp))
SELECT *, round(100*(per_user/(SELECT per_user FROM x WHERE grp='control')-1),2) AS lift_pct FROM x ORDER BY grp;
