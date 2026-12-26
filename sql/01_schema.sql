-- Star-Schema Data Warehouse for YouTube IP Intelligence & Pitch Automation
-- Compatible with SQLite 3.25+ (window functions + CTEs) and adaptable to Postgres / BigQuery.

DROP TABLE IF EXISTS fact_ip_scores;
DROP TABLE IF EXISTS fact_video_trending;
DROP TABLE IF EXISTS dim_channel;
DROP TABLE IF EXISTS dim_category;
DROP TABLE IF EXISTS dim_region;
DROP TABLE IF EXISTS pitch_generation_log;

CREATE TABLE dim_category (
    category_id INTEGER PRIMARY KEY,
    category_name TEXT NOT NULL,
    base_cpm_usd REAL NOT NULL
);

CREATE TABLE dim_region (
    region_code TEXT PRIMARY KEY,
    region_name TEXT NOT NULL,
    cpm_multiplier REAL NOT NULL,
    currency TEXT NOT NULL
);

CREATE TABLE dim_channel (
    channel_id INTEGER PRIMARY KEY AUTOINCREMENT,
    channel_title TEXT UNIQUE NOT NULL,
    primary_category_id INTEGER NOT NULL,
    subscriber_estimate INTEGER NOT NULL,
    FOREIGN KEY (primary_category_id) REFERENCES dim_category(category_id)
);

CREATE TABLE fact_video_trending (
    fact_id INTEGER PRIMARY KEY AUTOINCREMENT,
    video_id TEXT NOT NULL,
    trending_date TEXT NOT NULL,
    title TEXT NOT NULL,
    channel_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    region_code TEXT NOT NULL,
    publish_hour INTEGER NOT NULL,
    views INTEGER NOT NULL,
    likes INTEGER NOT NULL,
    dislikes INTEGER NOT NULL,
    comment_count INTEGER NOT NULL,
    engagement_rate_pct REAL NOT NULL,
    like_ratio_pct REAL NOT NULL,
    is_sponsored INTEGER NOT NULL,
    thumbnail_style TEXT NOT NULL,
    tags TEXT,
    FOREIGN KEY (channel_id) REFERENCES dim_channel(channel_id),
    FOREIGN KEY (category_id) REFERENCES dim_category(category_id),
    FOREIGN KEY (region_code) REFERENCES dim_region(region_code)
);

CREATE TABLE fact_ip_scores (
    score_id INTEGER PRIMARY KEY AUTOINCREMENT,
    fact_id INTEGER NOT NULL,
    video_id TEXT NOT NULL,
    channel_title TEXT NOT NULL,
    predicted_views INTEGER NOT NULL,
    predicted_cpm_usd REAL NOT NULL,
    estimated_revenue_usd REAL NOT NULL,
    actual_tier TEXT NOT NULL,
    predicted_tier TEXT NOT NULL,
    tier_confidence REAL NOT NULL,
    cnn_thumbnail_score REAL NOT NULL,
    nlp_sentiment_score REAL NOT NULL,
    nlp_sentiment_label TEXT NOT NULL,
    brand_safety_score REAL NOT NULL,
    title_hook_score REAL NOT NULL,
    topic_label TEXT NOT NULL,
    ip_score REAL NOT NULL,
    FOREIGN KEY (fact_id) REFERENCES fact_video_trending(fact_id)
);

CREATE TABLE pitch_generation_log (
    pitch_id INTEGER PRIMARY KEY AUTOINCREMENT,
    generated_at TEXT NOT NULL,
    persona TEXT NOT NULL,
    region_filter TEXT,
    category_filter TEXT,
    deliverables_json TEXT NOT NULL
);

CREATE INDEX idx_fact_video_cat ON fact_video_trending(category_id);
CREATE INDEX idx_fact_video_reg ON fact_video_trending(region_code);
CREATE INDEX idx_fact_video_ch ON fact_video_trending(channel_id);
CREATE INDEX idx_ip_scores_channel ON fact_ip_scores(channel_title);
CREATE INDEX idx_ip_scores_score ON fact_ip_scores(ip_score DESC);
