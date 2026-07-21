-- 4_early_access_sentiment.sql
-- Compares Early Access titles against standard commercial releases.
-- Uses the is_early_access flag from the games table.

SELECT 
    CASE 
        WHEN g.is_early_access = 1 THEN 'Early Access'
        ELSE 'Full Release'
    END AS release_status,
    COUNT(g.app_id) AS game_count,
    ROUND(AVG(g.total_reviews), 0) AS avg_total_reviews,
    ROUND(AVG(g.price_usd), 2) AS avg_price,
    ROUND(AVG(r.positive_rate) * 100, 2) AS avg_positive_rate_pct
FROM games g
LEFT JOIN reviews r ON g.app_id = r.app_id
GROUP BY g.is_early_access
ORDER BY release_status;