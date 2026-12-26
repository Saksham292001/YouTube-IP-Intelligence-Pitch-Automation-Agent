-- Google BigQuery DDL: Partitioned & Clustered YouTube IP Warehouse
-- Replace `your-project-id` with your free BigQuery Sandbox project ID.

CREATE SCHEMA IF NOT EXISTS `your-project-id.youtube_ip_analytics`
OPTIONS (location = "US");

CREATE OR REPLACE TABLE `your-project-id.youtube_ip_analytics.raw_trending_videos` (
    video_id STRING NOT NULL,
    trending_date STRING,
    title STRING,
    channel_title STRING,
    category_id INT64,
    publish_time TIMESTAMP,
    tags STRING,
    views INT64,
    likes INT64,
    dislikes INT64,
    comment_count INT64,
    thumbnail_link STRING,
    comments_disabled BOOL,
    ratings_disabled BOOL,
    video_error_or_removed BOOL,
    description STRING,
    region STRING,
    subscriber_estimate INT64,
    video_duration_sec INT64,
    thumbnail_style STRING,
    is_sponsored BOOL
)
PARTITION BY DATE(publish_time)
CLUSTER BY region, category_id, channel_title
OPTIONS (
    description = "Open-source YouTube trending snapshots partitioned by publish date for low-cost scans."
);

CREATE OR REPLACE TABLE `your-project-id.youtube_ip_analytics.dim_category` (
    category_id INT64 NOT NULL,
    category_name STRING NOT NULL,
    base_cpm_usd FLOAT64 NOT NULL
);

CREATE OR REPLACE TABLE `your-project-id.youtube_ip_analytics.fact_ip_intelligence` (
    video_id STRING NOT NULL,
    publish_date DATE NOT NULL,
    channel_title STRING NOT NULL,
    region STRING NOT NULL,
    category_id INT64 NOT NULL,
    views INT64,
    engagement_rate_pct FLOAT64,
    like_ratio_pct FLOAT64,
    predicted_cpm_usd FLOAT64,
    estimated_revenue_usd FLOAT64,
    ip_score FLOAT64,
    brand_safety_score FLOAT64,
    cnn_thumbnail_score FLOAT64,
    nlp_sentiment_score FLOAT64,
    predicted_tier STRING
)
PARTITION BY publish_date
CLUSTER BY region, predicted_tier, category_id;
