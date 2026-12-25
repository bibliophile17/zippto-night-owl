-- Timestamps: legacy_pos is UTC (trailing Z), app is already IST.
CREATE TABLE typed AS SELECT *,
  replace(rtrim(created_at,'Z'),'T',' ')::TIMESTAMP
    + CASE WHEN created_at LIKE '%Z' THEN INTERVAL '330 minutes' ELSE INTERVAL 0 MINUTE END AS ist,
  CASE lower(trim(city)) WHEN 'bangalore' THEN 'Bengaluru' WHEN 'blr' THEN 'Bengaluru' WHEN 'bengaluru' THEN 'Bengaluru'
    WHEN 'bombay' THEN 'Mumbai' WHEN 'mumbai' THEN 'Mumbai' WHEN 'gurgaon' THEN 'Gurugram' WHEN 'gurugram' THEN 'Gurugram'
    WHEN 'hyd' THEN 'Hyderabad' WHEN 'hyderabad' THEN 'Hyderabad' END AS city_clean
FROM read_csv(getvariable('raw'), types={'created_at':'VARCHAR'});
-- One row per order_id (duplicate pairs agree on every field once time and city are normalised).
CREATE TABLE dedup AS SELECT * FROM typed
  QUALIFY row_number() OVER (PARTITION BY order_id ORDER BY source_system)=1;
-- Refund ids are <order_id>-R. Refunds take the PARENT order's time (they are stamped 6h later).
CREATE TABLE refunds AS SELECT regexp_replace(order_id,'-R$','') AS order_id, -sum(gmv) AS refund
  FROM dedup WHERE status='REFUNDED' AND NOT is_test GROUP BY 1;
CREATE TABLE orders AS SELECT o.order_id, o.customer_id, o.store_id, o.city_clean AS city, o.ist,
  hour(o.ist) AS hr, hour(o.ist)<4 AS night, o.ist>=getvariable('launch')::TIMESTAMP AS post,
  date_trunc('week',o.ist)::DATE AS week, o.gmv, o.discount, o.delivery_fee,
  coalesce(r.refund,0) AS refund, o.delivered_minutes<=o.promised_minutes AS on_time,
  e.experiment_group AS grp
FROM dedup o LEFT JOIN refunds r USING(order_id)
LEFT JOIN 'data/experiment_assignment.csv' e USING(customer_id)
WHERE o.status='DELIVERED' AND NOT o.is_test;
-- Night store cost: every night-enabled store x every night from launch to the last order date
-- (incl. store-nights with no orders). All costs come from data/cost_sheet.json.
CREATE TABLE store_nights AS SELECT s.store_id, s.city, d::DATE AS night_date, getvariable('store_cost') AS cost
FROM 'data/stores.csv' s,
  range(getvariable('launch'), (SELECT max(ist)::DATE FROM orders) + 1, INTERVAL 1 DAY) t(d)
WHERE s.night_enabled;
-- Order-level margin. Store cost is spread over that store-night's orders (night-enabled stores only).
CREATE TABLE econ AS SELECT o.*, c.rider_cost_per_order AS rider, getvariable('packaging') AS packaging,
  (getvariable('gross_margin')*(gmv-discount)+delivery_fee)::DOUBLE AS net_rev,
  CASE WHEN night AND post AND s.night_enabled
    THEN getvariable('store_cost')/count(*) OVER (PARTITION BY o.store_id, ist::DATE, night) ELSE 0 END AS store_cost
FROM orders o JOIN 'data/cost_rider_by_hour.csv' c ON c.hour=o.hr
JOIN 'data/stores.csv' s ON s.store_id=o.store_id;
