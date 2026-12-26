-- BigQuery ML (BQML) Models — Runnable in Free BigQuery Sandbox

-- 1. Linear Regression Baseline for log(views)
CREATE OR REPLACE MODEL `your-project-id.youtube_ip_analytics.bqml_views_linreg`
OPTIONS (
    model_type = 'LINEAR_REG',
    input_label_cols = ['log_views']
) AS
SELECT
    LOG1P(views) AS log_views,
    LOG1P(subscriber_estimate) AS log_subs,
    category_id,
    region,
    publish_hour,
    tag_count,
    title_len,
    CAST(title_has_number AS INT64) AS title_has_number,
    engagement_rate_pct,
    thumbnail_style,
    CAST(is_sponsored AS INT64) AS is_sponsored
FROM `your-project-id.youtube_ip_analytics.stg_deduped_videos`
WHERE views > 0;

-- 2. Deep Neural Network Regressor (DNN) in BigQuery ML
CREATE OR REPLACE MODEL `your-project-id.youtube_ip_analytics.bqml_views_dnn`
OPTIONS (
    model_type = 'DNN_REGRESSOR',
    hidden_units = [64, 32, 16],
    dropout = 0.15,
    max_iterations = 25,
    input_label_cols = ['log_views']
) AS
SELECT
    LOG1P(views) AS log_views,
    LOG1P(subscriber_estimate) AS log_subs,
    category_id,
    region,
    publish_hour,
    tag_count,
    title_len,
    engagement_rate_pct,
    like_ratio_pct,
    thumbnail_style
FROM `your-project-id.youtube_ip_analytics.stg_deduped_videos`
WHERE views > 0;

-- 3. K-Means Creator Clustering (Peer Lookalikes at Warehouse Scale)
CREATE OR REPLACE MODEL `your-project-id.youtube_ip_analytics.bqml_creator_clusters`
OPTIONS (
    model_type = 'KMEANS',
    num_clusters = 6,
    standardize_features = TRUE
) AS
SELECT
    LOG1P(AVG(views)) AS avg_log_views,
    AVG(engagement_rate_pct) AS avg_engagement_pct,
    AVG(like_ratio_pct) AS avg_like_ratio_pct,
    AVG(tag_count) AS avg_tag_count,
    AVG(video_duration_sec) AS avg_duration_sec
FROM `your-project-id.youtube_ip_analytics.stg_deduped_videos`
GROUP BY channel_title;

-- 4. Evaluate Models
SELECT 'LINEAR_REG' AS model, * FROM ML.EVALUATE(MODEL `your-project-id.youtube_ip_analytics.bqml_views_linreg`)
UNION ALL
SELECT 'DNN_REGRESSOR' AS model, * FROM ML.EVALUATE(MODEL `your-project-id.youtube_ip_analytics.bqml_views_dnn`);
