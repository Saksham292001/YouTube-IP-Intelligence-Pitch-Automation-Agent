-- BigQuery Incremental ETL & Feature Engineering Transformation

CREATE OR REPLACE TABLE `your-project-id.youtube_ip_analytics.stg_deduped_videos`
PARTITION BY publish_date
CLUSTER BY region, category_id AS
SELECT
    video_id,
    DATE(publish_time) AS publish_date,
    EXTRACT(HOUR FROM publish_time) AS publish_hour,
    title,
    channel_title,
    category_id,
    COALESCE(UPPER(region), 'US') AS region,
    views,
    likes,
    dislikes,
    comment_count,
    subscriber_estimate,
    video_duration_sec,
    thumbnail_style,
    COALESCE(is_sponsored, FALSE) AS is_sponsored,
    SAFE_DIVIDE(likes + comment_count, NULLIF(views, 0)) * 100 AS engagement_rate_pct,
    COALESCE(SAFE_DIVIDE(likes, NULLIF(likes + dislikes, 0)), 0.90) * 100 AS like_ratio_pct,
    ARRAY_LENGTH(SPLIT(IF(tags = '[none]', '', tags), '|')) AS tag_count,
    LENGTH(title) AS title_len,
    REGEXP_CONTAINS(title, r'[0-9]') AS title_has_number
FROM (
    SELECT *,
        ROW_NUMBER() OVER (PARTITION BY video_id, region ORDER BY views DESC, publish_time DESC) AS rn
    FROM `your-project-id.youtube_ip_analytics.raw_trending_videos`
    WHERE video_error_or_removed = FALSE
)
WHERE rn = 1;
