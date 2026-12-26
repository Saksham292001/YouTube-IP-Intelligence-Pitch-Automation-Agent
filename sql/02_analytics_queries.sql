-- 10 Syllabus-Grade Analytical SQL Queries (CTEs, Window Functions, RANK, NTILE, LAG/LEAD)

-- Q1: Category Performance & Revenue Share (Window SUM)
WITH cat_agg AS (
    SELECT
        c.category_name,
        COUNT(*) AS video_count,
        SUM(f.views) AS total_views,
        ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
        ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
        ROUND(SUM(s.estimated_revenue_usd), 2) AS est_revenue_usd,
        ROUND(AVG(s.ip_score), 1) AS avg_ip_score
    FROM fact_video_trending f
    JOIN dim_category c ON f.category_id = c.category_id
    JOIN fact_ip_scores s ON f.fact_id = s.fact_id
    GROUP BY c.category_name
)
SELECT
    category_name,
    video_count,
    total_views,
    ROUND(100.0 * total_views / SUM(total_views) OVER (), 2) AS view_share_pct,
    avg_engagement_pct,
    avg_cpm_usd,
    est_revenue_usd,
    avg_ip_score,
    RANK() OVER (ORDER BY avg_ip_score DESC) AS ip_rank
FROM cat_agg
ORDER BY total_views DESC;

-- Q2: Regional CPM Arbitrage & Brand Safety Matrix
SELECT
    r.region_code,
    r.region_name,
    COUNT(*) AS video_count,
    SUM(f.views) AS total_views,
    ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
    ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety,
    ROUND(AVG(s.nlp_sentiment_score), 3) AS avg_sentiment,
    ROUND(SUM(s.estimated_revenue_usd), 2) AS est_revenue_usd,
    DENSE_RANK() OVER (ORDER BY AVG(s.predicted_cpm_usd) DESC) AS cpm_tier_rank
FROM fact_video_trending f
JOIN dim_region r ON f.region_code = r.region_code
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY r.region_code, r.region_name
ORDER BY total_views DESC;

-- Q3: Optimal Publish Window Analysis (UTC Hour Buckets)
SELECT
    f.publish_hour,
    COUNT(*) AS uploads,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(s.ip_score), 1) AS avg_ip_score,
    NTILE(4) OVER (ORDER BY AVG(f.views) DESC) AS performance_quartile
FROM fact_video_trending f
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY f.publish_hour
ORDER BY avg_views DESC;

-- Q4: Top 3 Creator IP Champions Per Category (PARTITION BY + ROW_NUMBER)
WITH ch_stats AS (
    SELECT
        c.category_name,
        ch.channel_title,
        COUNT(*) AS videos,
        SUM(f.views) AS total_views,
        ROUND(AVG(s.ip_score), 1) AS avg_ip_score,
        ROUND(AVG(s.brand_safety_score), 1) AS avg_safety,
        ROW_NUMBER() OVER (PARTITION BY c.category_name ORDER BY AVG(s.ip_score) DESC) AS rn
    FROM fact_video_trending f
    JOIN dim_category c ON f.category_id = c.category_id
    JOIN dim_channel ch ON f.channel_id = ch.channel_id
    JOIN fact_ip_scores s ON f.fact_id = s.fact_id
    GROUP BY c.category_name, ch.channel_title
)
SELECT category_name, channel_title, videos, total_views, avg_ip_score, avg_safety
FROM ch_stats
WHERE rn <= 3
ORDER BY category_name, rn;

-- Q5: Thumbnail Style Impact (2D-CNN Score vs Actual Views)
SELECT
    f.thumbnail_style,
    COUNT(*) AS videos,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(s.cnn_thumbnail_score), 1) AS avg_cnn_score
FROM fact_video_trending f
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY f.thumbnail_style
ORDER BY avg_cnn_score DESC;

-- Q6: Sponsored vs Organic Lift Comparison
SELECT
    CASE WHEN f.is_sponsored = 1 THEN 'Sponsored' ELSE 'Organic' END AS deal_type,
    COUNT(*) AS videos,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
    ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety
FROM fact_video_trending f
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY deal_type;

-- Q7: Sentiment Tier Distribution & Risk Exposure
SELECT
    s.nlp_sentiment_label,
    COUNT(*) AS videos,
    ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_share,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(s.brand_safety_score), 1) AS avg_safety,
    ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd
FROM fact_video_trending f
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY s.nlp_sentiment_label
ORDER BY videos DESC;
