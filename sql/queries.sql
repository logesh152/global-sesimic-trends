-- 1. Top 10 strongest earthquakes
SELECT place, mag, time
FROM earthquakes
ORDER BY mag DESC
LIMIT 10;

-- 2. Top 10 deepest earthquakes
SELECT place, depth_km, time
FROM earthquakes
ORDER BY depth_km DESC
LIMIT 10;

-- 3. Shallow earthquakes < 50 km and mag > 7.5
SELECT place, mag, depth_km, time
FROM earthquakes
WHERE depth_km < 50 AND mag > 7.5;

-- 6. Year with most earthquakes
SELECT year, COUNT(*) AS total
FROM earthquakes
GROUP BY year
ORDER BY total DESC
LIMIT 1;

-- 19. Number of tsunamis triggered per year
SELECT year, SUM(tsunami) AS tsunami_count
FROM earthquakes
GROUP BY year
ORDER BY year;