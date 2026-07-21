-- 3_annual_launch_cohorts.sql
-- Analyzes market saturation by comparing launch cohorts over time.

SELECT 
    SUBSTR(release_date, 1, 4) AS release_year,
    COUNT(app_id) AS games_launched,
    ROUND(AVG(price_usd), 2) AS avg_launch_price,
    ROUND(AVG(total_reviews), 0) AS mean_review_volume
FROM games
WHERE release_date IS NOT NULL
GROUP BY SUBSTR(release_date, 1, 4)
ORDER BY release_year DESC;