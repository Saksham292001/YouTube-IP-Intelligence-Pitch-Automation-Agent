-- Reusable Executive Views for Pitch Automation Agent

DROP VIEW IF EXISTS vw_pitch_channel_summary;
CREATE VIEW vw_pitch_channel_summary AS
SELECT
    ch.channel_title,
    c.category_name,
    COUNT(*) AS video_count,
    COUNT(DISTINCT f.region_code) AS regions_reached,
    MAX(ch.subscriber_estimate) AS subscriber_estimate,
    SUM(f.views) AS total_views,
    ROUND(AVG(f.views), 0) AS avg_views,
    ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
    ROUND(SUM(s.estimated_revenue_usd), 2) AS est_total_revenue_usd,
    ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety,
    ROUND(AVG(s.cnn_thumbnail_score), 1) AS avg_cnn_thumbnail,
    ROUND(AVG(s.nlp_sentiment_score), 3) AS avg_sentiment,
    ROUND(AVG(s.ip_score), 1) AS ip_score
FROM fact_video_trending f
JOIN dim_channel ch ON f.channel_id = ch.channel_id
JOIN dim_category c ON f.category_id = c.category_id
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
GROUP BY ch.channel_title, c.category_name;

DROP VIEW IF EXISTS vw_brand_safe_inventory;
CREATE VIEW vw_brand_safe_inventory AS
SELECT
    f.video_id,
    f.title,
    ch.channel_title,
    c.category_name,
    f.region_code,
    f.views,
    s.brand_safety_score,
    s.predicted_cpm_usd,
    s.ip_score
FROM fact_video_trending f
JOIN dim_channel ch ON f.channel_id = ch.channel_id
JOIN dim_category c ON f.category_id = c.category_id
JOIN fact_ip_scores s ON f.fact_id = s.fact_id
WHERE s.brand_safety_score >= 82.0 AND s.nlp_sentiment_label != 'Caution';
