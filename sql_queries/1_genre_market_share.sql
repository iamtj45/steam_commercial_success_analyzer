-- 1_genre_market_share.sql
-- Calculates each genre's market share of total review volume.
-- Micro-Fix #2 Applied: COALESCE prevents NULL poisoning in window functions.

WITH GenreVolumes AS (
    SELECT 
        g.genre_name,
        SUM(COALESCE(gm.total_reviews, 0)) AS genre_total_reviews
    FROM genres g
    JOIN game_genres_junction ggj ON g.genre_id = ggj.genre_id
    JOIN games gm ON ggj.app_id = gm.app_id
    GROUP BY g.genre_name
)
SELECT 
    genre_name,
    genre_total_reviews,
    ROUND(
        (genre_total_reviews * 100.0) / SUM(COALESCE(genre_total_reviews, 0)) OVER (), 
        2
    ) AS market_share_percentage
FROM GenreVolumes
ORDER BY market_share_percentage DESC;