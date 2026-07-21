-- 5_hidden_gems_index.sql
-- Surfaces highly rated, under-exposed titles using a custom weighted index.
-- Micro-Fix #4 Applied: Uses positive_rate for sentiment, total_reviews for volume filtering.

SELECT 
    g.title,
    g.price_usd,
    g.total_reviews,
    ROUND(r.positive_rate * 100, 2) AS positive_rate_pct,
    ROUND((r.positive_rate * 100) - (500.0 / g.total_reviews), 2) AS hidden_gem_index
FROM games g
JOIN reviews r ON g.app_id = r.app_id
WHERE g.total_reviews BETWEEN 100 AND 1500
ORDER BY hidden_gem_index DESC
LIMIT 20;