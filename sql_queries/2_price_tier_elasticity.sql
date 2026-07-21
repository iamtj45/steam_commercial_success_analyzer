-- 2_price_tier_elasticity.sql
-- Segments games into price tiers and analyzes review volume and sentiment.
-- Micro-Fix #4 Applied: Strict separation of volume (total_reviews) and sentiment (positive_rate).

SELECT 
    CASE 
        WHEN price_usd BETWEEN 0.01 AND 10.00 THEN 'Budget ($0.01-$10.00)'
        WHEN price_usd BETWEEN 10.01 AND 20.00 THEN 'Standard ($10.01-$20.00)'
        WHEN price_usd BETWEEN 20.01 AND 40.00 THEN 'Premium ($20.01-$40.00)'
        WHEN price_usd > 40.01 THEN 'Ultra ($40.01+)'
        ELSE 'Unknown'
    END AS price_tier,
    COUNT(g.app_id) AS game_count,
    ROUND(AVG(g.total_reviews), 0) AS avg_total_reviews,
    ROUND(AVG(r.positive_rate) * 100, 2) AS avg_positive_rate_pct
FROM games g
LEFT JOIN reviews r ON g.app_id = r.app_id
GROUP BY price_tier
ORDER BY 
    CASE price_tier
        WHEN 'Budget ($0.01-$10.00)' THEN 1
        WHEN 'Standard ($10.01-$20.00)' THEN 2
        WHEN 'Premium ($20.01-$40.00)' THEN 3
        WHEN 'Ultra ($40.01+)' THEN 4
    END;