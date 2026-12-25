-- name: hour_band
SELECT CASE WHEN hr<2 THEN '00-02' WHEN hr<4 THEN '02-04' WHEN hr<12 THEN '06-12' WHEN hr<17 THEN '12-17'
  WHEN hr<22 THEN '17-22' ELSE '22-24' END AS band,
  avg(gmv) AS gmv, avg(discount) AS discount, avg(net_rev) AS net_revenue, avg(rider) AS rider,
  avg(packaging) AS packaging, avg(store_cost) AS store, avg(net_rev-rider-packaging-store_cost) AS margin
FROM econ WHERE post GROUP BY 1 ORDER BY 1;
-- name: city_band
SELECT city, CASE WHEN hr<2 THEN '00-02' WHEN hr<4 THEN '02-04' WHEN hr<12 THEN '06-12' WHEN hr<17 THEN '12-17'
  WHEN hr<22 THEN '17-22' ELSE '22-24' END AS band, avg(net_rev-rider-packaging-store_cost) AS margin
FROM econ WHERE post GROUP BY 1,2 ORDER BY 1,2;
-- name: refund_sensitivity
-- Share of each refunded rupee treated as lost: none, the goods margin, or all of it.
WITH t(treatment, share) AS (VALUES ('excluded',0.0), ('lose goods margin',getvariable('gross_margin')), ('lose full refund',1.0)),
g AS (
  SELECT 'night' AS segment, sum(net_rev-rider-packaging) - (SELECT sum(cost) FROM store_nights) AS m,
    sum(refund) AS r, count(*) AS n FROM econ WHERE post AND night
  UNION ALL SELECT 'day', sum(net_rev-rider-packaging), sum(refund), count(*) FROM econ WHERE post AND NOT night
  UNION ALL SELECT e.city, sum(net_rev-rider-packaging) - any_value(s.c), sum(refund), count(*)
    FROM econ e JOIN (SELECT city, sum(cost) c FROM store_nights GROUP BY 1) s ON s.city=e.city
    WHERE post AND night GROUP BY e.city)
SELECT treatment, segment, (m-share*r)/n AS margin FROM t, g ORDER BY share, segment;
