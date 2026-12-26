-- Apache Pig Latin ETL Script for YouTube Trending IP Analysis

raw_videos = LOAD '/user/youtube_ip/raw/youtube_trending_benchmark.csv'
    USING PigStorage(',')
    AS (
        video_id:chararray, trending_date:chararray, title:chararray,
        channel_title:chararray, category_id:int, publish_time:chararray,
        tags:chararray, views:long, likes:long, dislikes:long,
        comment_count:long, thumbnail_link:chararray, comments_disabled:chararray,
        ratings_disabled:chararray, video_error_or_removed:chararray,
        description:chararray, region:chararray
    );

valid_videos = FILTER raw_videos BY video_id != 'video_id' AND views > 0;

by_region = GROUP valid_videos BY region;
region_metrics = FOREACH by_region GENERATE
    group AS region,
    COUNT(valid_videos) AS video_count,
    SUM(valid_videos.views) AS total_views,
    AVG(valid_videos.views) AS avg_views,
    SUM(valid_videos.likes) AS total_likes;

ordered_regions = ORDER region_metrics BY total_views DESC;
STORE ordered_regions INTO '/user/youtube_ip/output/pig_region_summary' USING PigStorage('\t');
