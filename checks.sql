-- When did each table last get a row, and how many rows does it have?
SELECT 'daily_weather' AS table_name, 
       MAX(last_written) AS last_written, 
       COUNT(*) AS row_count 
FROM daily_weather
UNION ALL
SELECT 'commodity_prices', 
       MAX(last_written), 
       COUNT(*) 
FROM commodity_prices
UNION ALL
SELECT 'books', 
       NULL, 
       COUNT(*) 
FROM books;

--Weather per location: first and last day stored, how many days, and how many are missing in between
SELECT 
    location_name,
    MIN(date) AS first_day,
    MAX(date) AS last_day,
    COUNT(DISTINCT date) AS days_stored,
    (MAX(date) - MIN(date) + 1) - COUNT(DISTINCT date) AS days_missing
FROM daily_weather
GROUP BY location_name
ORDER BY location_name;

--The latest price per series that isn't NULL, and how many are NULL
SELECT 
    series_id,
    (SELECT value FROM commodity_prices cp2 
     WHERE cp2.series_id = cp.series_id AND cp2.value IS NOT NULL 
     ORDER BY date DESC LIMIT 1) AS latest_non_null_value,
    COUNT(*) FILTER (WHERE value IS NULL) AS null_count
FROM commodity_prices cp
GROUP BY series_id
ORDER BY series_id;

--Counts of rows that should never exist (expected to be 0)
--Weather rows where high < low
SELECT 'weather_high_below_low' AS check_name, COUNT(*) AS bad_rows
FROM daily_weather
WHERE temperature_2m_max < temperature_2m_min
UNION ALL
--Weather rows with negative precipitation
SELECT 'weather_negative_precip', COUNT(*)
FROM daily_weather
WHERE precipitation_mm < 0
UNION ALL
--Weather rows with impossible temperatures
SELECT 'weather_impossible_temp', COUNT(*)
FROM daily_weather
WHERE temperature_2m_max > 57 OR temperature_2m_max < -90
   OR temperature_2m_min > 57 OR temperature_2m_min < -90;

-- The last 7 days side by side (per location)
SELECT 
    date,
    MAX(CASE WHEN location_name = 'Des Moines' THEN temperature_2m_max END) AS des_moines_high,
    MAX(CASE WHEN location_name = 'Des Moines' THEN temperature_2m_min END) AS des_moines_low, 
    MAX(CASE WHEN location_name = 'Des Moines' THEN precipitation_mm END) AS des_moines_precip, 
    MAX(CASE WHEN location_name = 'Midland' THEN temperature_2m_max END) AS midland_high,
    MAX(CASE WHEN location_name = 'Midland' THEN temperature_2m_min END) AS midland_low, 
    MAX(CASE WHEN location_name = 'Midland' THEN precipitation_mm END) AS midland_precip,
    MAX(CASE WHEN location_name = 'Wichita' THEN temperature_2m_max END) AS wichita_high,
    MAX(CASE WHEN location_name = 'Wichita' THEN temperature_2m_min END) AS wichita_low, 
    MAX(CASE WHEN location_name = 'Wichita' THEN precipitation_mm END) AS wichita_precip
FROM daily_weather
WHERE date >= CURRENT_DATE - INTERVAL '7 days'
GROUP BY date
ORDER BY date;

-- The latest date with a value and total row count per series
SELECT 
    series_id,
    MAX(date) FILTER (WHERE value IS NOT NULL) AS latest_value_date,
    COUNT(*) AS total_rows
FROM commodity_prices
GROUP BY series_id
ORDER BY series_id;

-- CURRENT_DATE is the database server's "today" (Postgres's time zone, usually UTC or the system's local time zone).
-- For future-date checks, it doesn't matter much: a row dated "tomorrow" in any time zone is still a future date.
-- Weather in the future
SELECT COUNT(*) AS future_weather_rows
FROM daily_weather
WHERE date > CURRENT_DATE;

-- Weather for today or later
SELECT COUNT(*) AS today_or_later_weather_rows
FROM daily_weather
WHERE date >= CURRENT_DATE;

-- Prices in the future
SELECT COUNT(*) AS future_price_rows
FROM commodity_prices
WHERE date > CURRENT_DATE;