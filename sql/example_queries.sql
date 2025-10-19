
-- 1) Total trips per day
SELECT date(pickup_ts) AS day, COUNT(*) AS trips
FROM trips
GROUP BY day
ORDER BY day;

-- 2) Top 10 pickup zones (by ID) in a month
SELECT pu_location_id, COUNT(*) AS trips
FROM trips
WHERE batch_month = '2019-01'
GROUP BY pu_location_id
ORDER BY trips DESC
LIMIT 10;

-- 3) Average tip % by payment type
SELECT payment_type,
       AVG(CASE WHEN total_amount > 0 THEN (tip_amount / total_amount) * 100 END) AS avg_tip_pct
FROM trips
GROUP BY payment_type
ORDER BY avg_tip_pct DESC;

-- 4) Distance vs fare sanity check
SELECT
  ROUND(trip_distance) AS dist_bucket,
  COUNT(*) AS n,
  AVG(fare_amount) AS avg_fare
FROM trips
WHERE trip_distance BETWEEN 0 AND 30
GROUP BY dist_bucket
ORDER BY dist_bucket;
