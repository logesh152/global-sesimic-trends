-- Global Seismic Trends: analyst queries
-- Table: earthquakes (136,861 rows, USGS FDSN API, Sep 2021 - Sep 2026)
--
-- `country`       is the raw suffix parsed from `place` (states, ridges, seas).
-- `country_name`  is the normalised country, NULL for oceanic features.
-- `time`          is UTC.
-- `tsunami`       is the USGS flag, not proof that a tsunami happened.
-- No casualty or economic-loss columns exist in the USGS feed. Q11 uses the
-- `felt` report count and Q13 uses `sig` (significance) as impact proxies.
--
-- Four questions are intentionally not answered here:
--   Q4  average depth per continent   (no continent column)
--   Q12 economic loss per continent   (no economic-loss column)
--   Q17 RMS and gap per continent     (no continent column)
--   Q29 consecutive events within 50 km / 1 hour (left for the student)


-- ---------------------------------------------------------------------------
-- Magnitude & depth
-- ---------------------------------------------------------------------------

-- 1. Top 10 strongest earthquakes
SELECT place, mag, depth_km, year, time
FROM earthquakes
ORDER BY mag DESC, time
LIMIT 10;

-- 2. Top 10 deepest earthquakes
SELECT place, depth_km, mag, year, time
FROM earthquakes
ORDER BY depth_km DESC, time
LIMIT 10;

-- 3. Shallow earthquakes (< 50 km) with magnitude above 7.5
SELECT place, mag, depth_km, year, time
FROM earthquakes
WHERE depth_km < 50 AND mag > 7.5
ORDER BY mag DESC;

-- 5. Average magnitude per magnitude type (types with at least 20 events)
SELECT magType,
       COUNT(*)          AS events,
       ROUND(AVG(mag), 3) AS avg_mag
FROM earthquakes
GROUP BY magType
HAVING COUNT(*) >= 20
ORDER BY avg_mag DESC;


-- ---------------------------------------------------------------------------
-- Time analysis
-- ---------------------------------------------------------------------------

-- 6. Year with the most earthquakes
SELECT year, COUNT(*) AS events
FROM earthquakes
GROUP BY year
ORDER BY events DESC
LIMIT 1;

-- 7. Month with the highest number of earthquakes (all years combined)
SELECT month, COUNT(*) AS events
FROM earthquakes
GROUP BY month
ORDER BY events DESC
LIMIT 1;

-- 8. Day of week with the most earthquakes
SELECT day_of_week, COUNT(*) AS events
FROM earthquakes
GROUP BY day_of_week
ORDER BY events DESC;

-- 9. Count of earthquakes per hour of day (UTC)
SELECT hour, COUNT(*) AS events
FROM earthquakes
GROUP BY hour
ORDER BY hour;

-- 10. Most active reporting network
SELECT net, COUNT(*) AS events
FROM earthquakes
GROUP BY net
ORDER BY events DESC
LIMIT 5;


-- ---------------------------------------------------------------------------
-- Impact, alerts and quality
-- ---------------------------------------------------------------------------

-- 11. Top 5 places by casualties
-- The USGS feed has no casualty field. `felt` is the number of people who
-- submitted a "Did You Feel It?" report, so this ranks places by felt reports.
SELECT place,
       country_name,
       SUM(felt)   AS total_felt_reports,
       COUNT(*)    AS events,
       MAX(mag)    AS max_mag
FROM earthquakes
WHERE felt IS NOT NULL
GROUP BY place, country_name
ORDER BY total_felt_reports DESC
LIMIT 5;

-- 13. Average economic loss by alert level
-- There is no economic-loss field. `sig` is the USGS significance score
-- (0-3000) and is used here as the impact proxy.
SELECT alert,
       COUNT(*)            AS events,
       ROUND(AVG(sig), 2)  AS avg_significance,
       ROUND(AVG(mag), 3)  AS avg_mag
FROM earthquakes
WHERE alert IS NOT NULL
GROUP BY alert
ORDER BY avg_significance DESC;

-- 14. Reviewed vs automatic records
SELECT status,
       COUNT(*) AS events,
       ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) AS pct
FROM earthquakes
GROUP BY status
ORDER BY events DESC;

-- 15. Count by earthquake type
SELECT type, COUNT(*) AS events
FROM earthquakes
GROUP BY type
ORDER BY events DESC;

-- 16. Number of earthquakes by data type
-- `types` is a comma-separated list such as ",dyfi,origin,phase-data,".
-- JSON_TABLE turns each list into rows so an event can count in several types.
SELECT TRIM(jt.data_type) AS data_type, COUNT(*) AS events
FROM earthquakes e
JOIN JSON_TABLE(
    CONCAT('["', REPLACE(TRIM(BOTH ',' FROM e.types), ',', '","'), '"]'),
    '$[*]' COLUMNS (data_type VARCHAR(64) PATH '$')
) AS jt
WHERE e.types IS NOT NULL AND e.types <> ''
GROUP BY data_type
ORDER BY events DESC;

-- 18. Events with high station coverage (nst > 100)
SELECT place, nst, mag, gap, rms, year
FROM earthquakes
WHERE nst > 100
ORDER BY nst DESC
LIMIT 20;

-- 19. Tsunami-flagged events per year (flag, not confirmed tsunamis)
SELECT year, SUM(tsunami) AS tsunami_flagged
FROM earthquakes
GROUP BY year
ORDER BY year;

-- 20. Count of earthquakes by alert level
SELECT COALESCE(alert, 'none') AS alert_level, COUNT(*) AS events
FROM earthquakes
GROUP BY alert
ORDER BY events DESC;


-- ---------------------------------------------------------------------------
-- Seismic patterns and trends
-- ---------------------------------------------------------------------------

-- 21. Top 5 countries by average magnitude (minimum 50 events)
-- Remote regions only record larger events, so this is biased by detection.
SELECT country_name,
       COUNT(*)           AS events,
       ROUND(AVG(mag), 3) AS avg_mag
FROM earthquakes
WHERE country_name IS NOT NULL
GROUP BY country_name
HAVING COUNT(*) >= 50
ORDER BY avg_mag DESC
LIMIT 5;

-- 22. Countries that had shallow and deep earthquakes in the same month
WITH monthly AS (
    SELECT country_name,
           year,
           month,
           SUM(depth_category = 'Shallow') AS shallow_events,
           SUM(depth_category = 'Deep')    AS deep_events,
           COUNT(*)                        AS total_events
    FROM earthquakes
    WHERE country_name IS NOT NULL
    GROUP BY country_name, year, month
    HAVING SUM(depth_category = 'Shallow') > 0
       AND SUM(depth_category = 'Deep') > 0
)
SELECT country_name,
       COUNT(*)          AS months_with_both,
       SUM(shallow_events) AS shallow_events,
       SUM(deep_events)    AS deep_events,
       SUM(total_events)   AS total_events
FROM monthly
GROUP BY country_name
ORDER BY months_with_both DESC, total_events DESC;

-- 23. Year-over-year growth in the global number of earthquakes
WITH yearly AS (
    SELECT year, COUNT(*) AS total
    FROM earthquakes
    GROUP BY year
),
growth AS (
    SELECT year,
           total,
           LAG(total) OVER (ORDER BY year) AS previous_total
    FROM yearly
)
SELECT year,
       total,
       previous_total,
       ROUND((total - previous_total) / previous_total * 100, 2) AS yoy_growth_pct
FROM growth
ORDER BY year;

-- 24. Three most seismically active regions
-- Regions are the parsed place suffix, so Alaska stays separate from the US.
-- Score: 60% normalised event count + 40% normalised average magnitude.
WITH region_stats AS (
    SELECT country AS region,
           COUNT(*)  AS events,
           AVG(mag)  AS avg_mag
    FROM earthquakes
    GROUP BY country
    HAVING COUNT(*) >= 50
),
scored AS (
    SELECT region,
           events,
           ROUND(avg_mag, 3) AS avg_mag,
           ROUND(0.6 * events / MAX(events) OVER ()
               + 0.4 * avg_mag / MAX(avg_mag) OVER (), 4) AS activity_score
    FROM region_stats
)
SELECT region, events, avg_mag, activity_score
FROM scored
ORDER BY activity_score DESC
LIMIT 3;


-- ---------------------------------------------------------------------------
-- Depth, location and distance-based analysis
-- ---------------------------------------------------------------------------

-- 25. Average depth per country for events within 5 degrees of the equator
SELECT country_name,
       COUNT(*)              AS events,
       ROUND(AVG(depth_km), 2) AS avg_depth_km
FROM earthquakes
WHERE latitude BETWEEN -5 AND 5
  AND country_name IS NOT NULL
GROUP BY country_name
HAVING COUNT(*) >= 10
ORDER BY avg_depth_km DESC;

-- 26. Highest ratio of shallow to deep earthquakes (minimum 20 events, 5 deep)
SELECT country_name,
       COUNT(*)                        AS events,
       SUM(depth_category = 'Shallow') AS shallow_events,
       SUM(depth_category = 'Deep')    AS deep_events,
       ROUND(SUM(depth_category = 'Shallow')
             / NULLIF(SUM(depth_category = 'Deep'), 0), 2) AS shallow_deep_ratio
FROM earthquakes
WHERE country_name IS NOT NULL
GROUP BY country_name
HAVING COUNT(*) >= 20
   AND SUM(depth_category = 'Deep') >= 5
ORDER BY shallow_deep_ratio DESC
LIMIT 10;

-- 27. Average magnitude with and without the tsunami flag
SELECT ROUND(AVG(CASE WHEN tsunami = 1 THEN mag END), 3) AS avg_mag_tsunami,
       ROUND(AVG(CASE WHEN tsunami = 0 THEN mag END), 3) AS avg_mag_no_tsunami,
       ROUND(AVG(CASE WHEN tsunami = 1 THEN mag END)
           - AVG(CASE WHEN tsunami = 0 THEN mag END), 3) AS magnitude_difference
FROM earthquakes;

-- 28. Events with the weakest data reliability
-- gap is 0-360 degrees and rms is in seconds. Each is scaled to 0-1 and the
-- two are averaged, so the score is an interpretable mean error margin.
WITH reliability AS (
    SELECT place,
           country_name,
           gap,
           rms,
           nst,
           mag,
           year,
           ROUND(0.5 * gap / 360 + 0.5 * rms / MAX(rms) OVER (), 4) AS error_score
    FROM earthquakes
)
SELECT place, country_name, gap, rms, nst, mag, year, error_score
FROM reliability
ORDER BY error_score DESC
LIMIT 20;

-- 30. Regions with the most deep-focus earthquakes (depth > 300 km)
SELECT country_name AS region,
       COUNT(*)               AS deep_events,
       ROUND(AVG(depth_km), 1) AS avg_depth_km,
       ROUND(AVG(mag), 2)      AS avg_mag
FROM earthquakes
WHERE depth_km > 300
  AND country_name IS NOT NULL
GROUP BY country_name
ORDER BY deep_events DESC
LIMIT 10;
