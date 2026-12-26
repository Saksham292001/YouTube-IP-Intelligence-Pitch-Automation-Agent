-- Apache Hive HQL: External Table, Partitioned Analytics & Top Channels on HDFS

CREATE DATABASE IF NOT EXISTS youtube_ip_db;
USE youtube_ip_db;

CREATE EXTERNAL TABLE IF NOT EXISTS youtube_trending_raw (
    video_id STRING,
    trending_date STRING,
    title STRING,
    channel_title STRING,
    category_id INT,
    publish_time STRING,
    tags STRING,
    views BIGINT,
    likes BIGINT,
    dislikes BIGINT,
    comment_count BIGINT,
    thumbnail_link STRING,
    comments_disabled BOOLEAN,
    ratings_disabled BOOLEAN,
    video_error_or_removed BOOLEAN,
    description STRING,
    region STRING,
    subscriber_estimate BIGINT,
    video_duration_sec INT,
    thumbnail_style STRING,
    is_sponsored BOOLEAN
)
ROW FORMAT SERDE 'org.apache.hadoop.hive.serde2.OpenCSVSerde'
WITH SERDEPROPERTIES (
    "separatorChar" = ",",
    "quoteChar"     = "\""
)
STORED AS TEXTFILE
LOCATION '/user/youtube_ip/raw/'
TBLPROPERTIES ("skip.header.line.count"="1");

-- Partitioned ORC table for high-speed analytical scans
SET hive.exec.dynamic.partition=true;
SET hive.exec.dynamic.partition.mode=nonstrict;

CREATE TABLE IF NOT EXISTS youtube_trending_orc (
    video_id STRING,
    trending_date STRING,
    title STRING,
    channel_title STRING,
    category_id INT,
    views BIGINT,
    likes BIGINT,
    dislikes BIGINT,
    comment_count BIGINT,
    is_sponsored BOOLEAN
)
PARTITIONED BY (region STRING)
CLUSTERED BY (category_id) INTO 8 BUCKETS
STORED AS ORC;

INSERT OVERWRITE TABLE youtube_trending_orc PARTITION (region)
SELECT
    video_id, trending_date, title, channel_title, category_id,
    views, likes, dislikes, comment_count, is_sponsored, region
FROM youtube_trending_raw
WHERE video_error_or_removed = FALSE;

-- Regional & Category Reach Query
SELECT
    region,
    category_id,
    COUNT(*) AS video_count,
    SUM(views) AS total_views,
    ROUND(AVG((likes + comment_count) / NULLIF(views, 0)) * 100, 2) AS avg_engagement_pct
FROM youtube_trending_orc
GROUP BY region, category_id
ORDER BY total_views DESC
LIMIT 25;
