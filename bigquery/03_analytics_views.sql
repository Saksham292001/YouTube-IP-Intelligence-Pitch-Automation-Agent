-- BigQuery Executive Analytical Views (Partition-friendly & BI/Looker-ready)

CREATE OR REPLACE VIEW `your-project-id.youtube_ip_analytics.vw_category_executive_kpi` AS
SELECT
    c.category_name,
    v.region,
    COUNT(*) AS video_count,
    SUM(v.views) AS total_views,
    ROUND(AVG(v.engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(v.like_ratio_pct), 2) AS avg_like_ratio_pct,
    ROUND(100.0 * SUM(v.views) / SUM(SUM(v.views)) OVER (PARTITION BY v.region), 2) AS regional_view_share_pct,
    RANK() OVER (PARTITION BY v.region ORDER BY SUM(v.views) DESC) AS region_rank
FROM `your-project-id.youtube_ip_analytics.stg_deduped_videos` v
LEFT JOIN `your-project-id.youtube_ip_analytics.dim_category` c
    ON v.category_id = c.category_id
GROUP BY c.category_name, v.region;

CREATE OR REPLACE VIEW `your-project-id.youtube_ip_analytics.vw_pitch_creator_shortlist` AS
SELECT
    channel_title,
    ANY_VALUE(region) AS primary_region,
    COUNT(*) AS trending_hits,
    SUM(views) AS total_views,
    ROUND(AVG(engagement_rate_pct), 2) AS avg_engagement_pct,
    ROUND(AVG(like_ratio_pct), 2) AS brand_safety_proxy_pct,
    COUNTIF(is_sponsored) AS sponsored_hits
FROM `your-project-id.youtube_ip_analytics.stg_deduped_videos`
GROUP BY channel_title
HAVING COUNT(*) >= 3
ORDER BY total_views DESC;
