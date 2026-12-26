"""SQLite Star-Schema Warehouse loader & syllabus-grade analytical SQL runner."""

from __future__ import annotations

import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Sequence

from youtube_ip_agent.config import AppConfig, CATEGORY_BASE_CPM, REGION_METADATA, YOUTUBE_CATEGORIES


def _execute_query(conn: sqlite3.Connection, sql: str) -> List[Dict[str, object]]:
    cur = conn.execute(sql)
    cols = [d[0] for d in cur.description] if cur.description else []
    return [dict(zip(cols, row)) for row in cur.fetchall()]


def build_and_query_warehouse(
    config: AppConfig,
    video_scores: Sequence[Dict[str, object]],
    persona_key: str = "agency",
) -> Dict[str, object]:
    """Populate the normalized star-schema SQLite warehouse and run analytical queries."""
    config.ensure_dirs()
    db_path = config.db_path
    if db_path.exists():
        db_path.unlink()

    schema_sql = (config.project_root / "sql" / "01_schema.sql").read_text(encoding="utf-8")
    views_sql = (config.project_root / "sql" / "03_pitch_views.sql").read_text(encoding="utf-8")

    conn = sqlite3.connect(str(db_path))
    try:
        conn.executescript(schema_sql)

        # Populate dimensions
        conn.executemany(
            "INSERT INTO dim_category (category_id, category_name, base_cpm_usd) VALUES (?, ?, ?)",
            [(cid, cname, CATEGORY_BASE_CPM.get(cname, 14.0)) for cid, cname in YOUTUBE_CATEGORIES.items()],
        )
        conn.executemany(
            "INSERT INTO dim_region (region_code, region_name, cpm_multiplier, currency) VALUES (?, ?, ?, ?)",
            [(code, str(m["name"]), float(m["cpm_mult"]), str(m["currency"])) for code, m in REGION_METADATA.items()],
        )

        # Ensure any unknown regions in custom Kaggle CSVs are registered
        seen_regions = {str(r["region"]) for r in video_scores}
        for rc in seen_regions:
            if rc not in REGION_METADATA:
                conn.execute(
                    "INSERT OR IGNORE INTO dim_region VALUES (?, ?, ?, ?)",
                    (rc, rc, 1.0, "USD"),
                )

        # Populate dim_channel
        ch_best: Dict[str, tuple[int, int]] = {}
        for row in video_scores:
            ch = str(row["channel_title"])
            subs = int(row["subscriber_estimate"])
            cid = int(row["category_id"])
            if ch not in ch_best or subs > ch_best[ch][1]:
                ch_best[ch] = (cid, subs)

        channel_id_map: Dict[str, int] = {}
        for ch, (cid, subs) in ch_best.items():
            cur = conn.execute(
                "INSERT INTO dim_channel (channel_title, primary_category_id, subscriber_estimate) VALUES (?, ?, ?)",
                (ch, cid, subs),
            )
            channel_id_map[ch] = int(cur.lastrowid)

        # Populate facts
        for row in video_scores:
            cur = conn.execute(
                """
                INSERT INTO fact_video_trending (
                    video_id, trending_date, title, channel_id, category_id, region_code,
                    publish_hour, views, likes, dislikes, comment_count,
                    engagement_rate_pct, like_ratio_pct, is_sponsored, thumbnail_style, tags
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    str(row["video_id"]),
                    str(row["trending_date"]),
                    str(row["title"]),
                    channel_id_map[str(row["channel_title"])],
                    int(row["category_id"]),
                    str(row["region"]),
                    int(row["publish_hour"]),
                    int(row["views"]),
                    int(row["likes"]),
                    int(row["dislikes"]),
                    int(row["comment_count"]),
                    float(row["engagement_rate_pct"]),
                    float(row["like_ratio_pct"]),
                    1 if row["is_sponsored"] else 0,
                    str(row["thumbnail_style"]),
                    str(row.get("top_keywords", "")),
                ),
            )
            fact_id = int(cur.lastrowid)
            conn.execute(
                """
                INSERT INTO fact_ip_scores (
                    fact_id, video_id, channel_title, predicted_views, predicted_cpm_usd,
                    estimated_revenue_usd, actual_tier, predicted_tier, tier_confidence,
                    cnn_thumbnail_score, nlp_sentiment_score, nlp_sentiment_label,
                    brand_safety_score, title_hook_score, topic_label, ip_score
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    fact_id,
                    str(row["video_id"]),
                    str(row["channel_title"]),
                    int(row["predicted_views"]),
                    float(row["predicted_cpm_usd"]),
                    float(row["estimated_revenue_usd"]),
                    str(row["actual_tier"]),
                    str(row["predicted_tier"]),
                    float(row["tier_confidence"]),
                    float(row["cnn_thumbnail_score"]),
                    float(row["nlp_sentiment_score"]),
                    str(row["nlp_sentiment_label"]),
                    float(row["brand_safety_score"]),
                    float(row["title_hook_score"]),
                    str(row["topic_label"]),
                    float(row["ip_score"]),
                ),
            )

        conn.executescript(views_sql)

        conn.execute(
            "INSERT INTO pitch_generation_log (generated_at, persona, region_filter, category_filter, deliverables_json) VALUES (?, ?, ?, ?, ?)",
            (
                datetime.now(timezone.utc).isoformat(),
                persona_key,
                "ALL",
                "ALL",
                json.dumps(["docx", "xlsx", "pptx", "html"]),
            ),
        )
        conn.commit()

        # Run core analytical SQL queries
        category_stats = _execute_query(
            conn,
            """
            WITH cat_agg AS (
                SELECT
                    c.category_name,
                    COUNT(*) AS video_count,
                    SUM(f.views) AS total_views,
                    ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
                    ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
                    ROUND(SUM(s.estimated_revenue_usd), 2) AS est_revenue_usd,
                    ROUND(AVG(s.ip_score), 1) AS avg_ip_score,
                    ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety
                FROM fact_video_trending f
                JOIN dim_category c ON f.category_id = c.category_id
                JOIN fact_ip_scores s ON f.fact_id = s.fact_id
                GROUP BY c.category_name
            )
            SELECT
                category_name, video_count, total_views,
                ROUND(100.0 * total_views / SUM(total_views) OVER (), 2) AS view_share_pct,
                avg_engagement_pct, avg_cpm_usd, est_revenue_usd, avg_ip_score, avg_brand_safety,
                RANK() OVER (ORDER BY avg_ip_score DESC) AS ip_rank
            FROM cat_agg
            ORDER BY total_views DESC
            """,
        )

        region_stats = _execute_query(
            conn,
            """
            SELECT
                r.region_code, r.region_name, COUNT(*) AS video_count,
                SUM(f.views) AS total_views,
                ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
                ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
                ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety,
                ROUND(AVG(s.nlp_sentiment_score), 3) AS avg_sentiment,
                ROUND(SUM(s.estimated_revenue_usd), 2) AS est_revenue_usd,
                DENSE_RANK() OVER (ORDER BY AVG(s.predicted_cpm_usd) DESC) AS cpm_rank
            FROM fact_video_trending f
            JOIN dim_region r ON f.region_code = r.region_code
            JOIN fact_ip_scores s ON f.fact_id = s.fact_id
            GROUP BY r.region_code, r.region_name
            ORDER BY total_views DESC
            """,
        )

        publish_window = _execute_query(
            conn,
            """
            SELECT
                f.publish_hour,
                COUNT(*) AS uploads,
                ROUND(AVG(f.views), 0) AS avg_views,
                ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
                ROUND(AVG(s.ip_score), 1) AS avg_ip_score,
                NTILE(4) OVER (ORDER BY AVG(f.views) DESC) AS perf_quartile
            FROM fact_video_trending f
            JOIN fact_ip_scores s ON f.fact_id = s.fact_id
            GROUP BY f.publish_hour
            ORDER BY f.publish_hour ASC
            """,
        )

        thumbnail_stats = _execute_query(
            conn,
            """
            SELECT
                f.thumbnail_style,
                COUNT(*) AS videos,
                ROUND(AVG(f.views), 0) AS avg_views,
                ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
                ROUND(AVG(s.cnn_thumbnail_score), 1) AS avg_cnn_score
            FROM fact_video_trending f
            JOIN fact_ip_scores s ON f.fact_id = s.fact_id
            GROUP BY f.thumbnail_style
            ORDER BY avg_cnn_score DESC
            """,
        )

        sentiment_dist = _execute_query(
            conn,
            """
            SELECT
                s.nlp_sentiment_label,
                COUNT(*) AS videos,
                ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_share,
                ROUND(AVG(f.views), 0) AS avg_views,
                ROUND(AVG(s.brand_safety_score), 1) AS avg_safety
            FROM fact_video_trending f
            JOIN fact_ip_scores s ON f.fact_id = s.fact_id
            GROUP BY s.nlp_sentiment_label
            ORDER BY videos DESC
            """,
        )

        sponsor_lift = _execute_query(
            conn,
            """
            SELECT
                CASE WHEN f.is_sponsored = 1 THEN 'Sponsored' ELSE 'Organic' END AS deal_type,
                COUNT(*) AS videos,
                ROUND(AVG(f.views), 0) AS avg_views,
                ROUND(AVG(f.engagement_rate_pct), 2) AS avg_engagement_pct,
                ROUND(AVG(s.predicted_cpm_usd), 2) AS avg_cpm_usd,
                ROUND(AVG(s.brand_safety_score), 1) AS avg_brand_safety
            FROM fact_video_trending f
            JOIN fact_ip_scores s ON f.fact_id = s.fact_id
            GROUP BY deal_type
            """,
        )

        top_per_category = _execute_query(
            conn,
            """
            WITH ch_stats AS (
                SELECT
                    c.category_name, ch.channel_title, COUNT(*) AS videos,
                    SUM(f.views) AS total_views,
                    ROUND(AVG(s.ip_score), 1) AS avg_ip_score,
                    ROW_NUMBER() OVER (PARTITION BY c.category_name ORDER BY AVG(s.ip_score) DESC) AS rn
                FROM fact_video_trending f
                JOIN dim_category c ON f.category_id = c.category_id
                JOIN dim_channel ch ON f.channel_id = ch.channel_id
                JOIN fact_ip_scores s ON f.fact_id = s.fact_id
                GROUP BY c.category_name, ch.channel_title
            )
            SELECT category_name, channel_title, videos, total_views, avg_ip_score
            FROM ch_stats
            WHERE rn = 1
            ORDER BY avg_ip_score DESC
            """,
        )

        safe_inv_count = _execute_query(conn, "SELECT COUNT(*) AS cnt FROM vw_brand_safe_inventory")[0]["cnt"]
    finally:
        conn.close()

    return {
        "db_path": str(db_path),
        "category_stats": category_stats,
        "region_stats": region_stats,
        "publish_window": publish_window,
        "thumbnail_stats": thumbnail_stats,
        "sentiment_dist": sentiment_dist,
        "sponsor_lift": sponsor_lift,
        "top_per_category": top_per_category,
        "brand_safe_video_count": int(safe_inv_count),
    }
