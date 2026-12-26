"""Command-line interface for YouTube IP Intelligence & Pitch Automation Agent."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import List, Optional

from youtube_ip_agent.config import AppConfig, OPEN_SOURCE_DATASETS, PERSONA_PROFILES
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.downloader import download_open_source_csv
from youtube_ip_agent.pipeline import run_full_pipeline
from youtube_ip_agent.studio import (
    INTEGRATION_MULTIPLIERS,
    USAGE_RIGHTS_MULTIPLIERS,
    analyze_video_idea,
    calculate_sponsor_rate,
)
from youtube_ip_agent.warehouse.bigquery_parity import validate_and_report_bigquery
from youtube_ip_agent.warehouse.hadoop_runner import run_hadoop_jobs


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="yt-ip-agent",
        description="Zero-API YouTube IP Intelligence & Pitch Automation Agent",
    )
    sub = p.add_subparsers(dest="command", required=True)

    p_run = sub.add_parser("run-all", help="Execute pipeline using Local CSV / Dummy Data OR YouTube Data API v3")
    p_run.add_argument("--source", default="csv", choices=["csv", "dummy", "youtube-api"], help="Data source: 'csv' (offline), 'dummy' (data/dummy_youtube_data.csv), or 'youtube-api' (live)")
    p_run.add_argument("--api-key", default=None, help="YouTube Data API v3 key (or set YOUTUBE_API_KEY env var)")
    p_run.add_argument("--region", default="US", help="Region code for YouTube API mode (e.g. US, IN, GB)")
    p_run.add_argument("--api-max-results", type=int, default=100, help="Max trending videos to fetch in YouTube API mode")
    p_run.add_argument("--outputs", default="all", help="Comma-separated deliverables to generate: all, docs, sheets, slides, html (e.g. --outputs docs,slides)")
    p_run.add_argument("--persona", default="agency", choices=list(PERSONA_PROFILES.keys()))
    p_run.add_argument("--csv", type=Path, default=None, help="Path to custom Kaggle/YouTube CSV file")
    p_run.add_argument("--max-rows", type=int, default=None, help="Optional cap on rows to process")
    p_run.add_argument("--download-open-data", action="store_true", help="Attempt free GitHub raw CSV download")
    p_run.add_argument("--epochs", type=int, default=None, help="Override DNN epoch count")

    p_ing = sub.add_parser("ingest", help="Generate reproducible benchmark CSV or download open-source GitHub CSV")
    p_ing.add_argument("--rows", type=int, default=3000)
    p_ing.add_argument("--download-open-data", action="store_true")

    sub.add_parser("hadoop", help="Run local Hadoop Streaming MapReduce jobs (category, tags, region sentiment)")
    sub.add_parser("bigquery", help="Validate BigQuery DDL/ETL/BQML SQL & estimate free Sandbox cost")
    sub.add_parser("personas", help="List all 7 supported stakeholder personas")
    sub.add_parser("datasets", help="List supported free open-source YouTube datasets")

    p_srv = sub.add_parser("serve", help="Run Cloud Run / local HTTP server (binds 0.0.0.0:$PORT)")
    p_srv.add_argument("--host", default=None, help="Bind host (default: HOST env var or 0.0.0.0)")
    p_srv.add_argument("--port", type=int, default=None, help="Bind port (default: PORT env var or 8080)")

    p_idea = sub.add_parser("analyze-idea", help="Instant everyday title/hook, safety, timing & pitch email generator")
    p_idea.add_argument("--title", required=True, help="Video idea or draft YouTube title")
    p_idea.add_argument("--description", default="", help="Draft video description")
    p_idea.add_argument("--tags", default="", help="Pipe-separated tags (optional)")
    p_idea.add_argument("--category", default="Education", help="YouTube category name")
    p_idea.add_argument("--region", default="US", help="Target region code (US, IN, GB, CA, DE, FR, JP, KR, BR, MX)")
    p_idea.add_argument("--subs", type=int, default=50000, help="Current channel subscriber count")
    p_idea.add_argument("--thumb", default="bold_contrast_tech", help="Thumbnail style preset")
    p_idea.add_argument("--channel", default="Your Channel", help="Your channel or creator name")
    p_idea.add_argument("--brand", default="Brand Partner", help="Target sponsor/brand name")

    p_rate = sub.add_parser("rate-card", help="Instant sponsor pricing & negotiation script calculator")
    p_rate.add_argument("--views", type=int, required=True, help="Expected views per video")
    p_rate.add_argument("--category", default="Science & Technology")
    p_rate.add_argument("--region", default="US")
    p_rate.add_argument("--engagement", type=float, default=5.0, help="Expected engagement rate (percent)")
    p_rate.add_argument("--deal-type", default="midroll_60s", choices=list(INTEGRATION_MULTIPLIERS.keys()))
    p_rate.add_argument("--rights", default="organic_only", choices=list(USAGE_RIGHTS_MULTIPLIERS.keys()))
    return p


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    cfg = AppConfig()
    cfg.ensure_dirs()

    if args.command == "run-all":
        if args.epochs is not None:
            cfg.dnn_epochs = args.epochs
        run_full_pipeline(
            config=cfg,
            persona_key=args.persona,
            source=args.source,
            api_key=args.api_key,
            region=args.region,
            api_max_results=args.api_max_results,
            csv_path=args.csv,
            max_rows=args.max_rows,
            download_open_data=args.download_open_data,
            outputs=args.outputs,
        )
        return 0

    if args.command == "ingest":
        if args.download_open_data:
            out = download_open_source_csv(cfg.raw_data_dir)
            print(f"Downloaded open-source CSV to {out}")
        else:
            out = generate_benchmark_csv(cfg.sample_data_dir / "youtube_trending_benchmark.csv", num_rows=args.rows, seed=cfg.random_seed)
            print(f"Generated deterministic open-schema benchmark CSV ({args.rows} rows) at {out}")
        return 0

    if args.command == "hadoop":
        csv_file = cfg.sample_data_dir / "youtube_trending_benchmark.csv"
        if not csv_file.exists():
            generate_benchmark_csv(csv_file, num_rows=cfg.benchmark_rows, seed=cfg.random_seed)
        manifest = run_hadoop_jobs(cfg, input_csv=csv_file)
        print(json.dumps({"mr_total_videos": manifest["mr_total_videos"], "mr_total_views": manifest["mr_total_views"], "top_5_tags": manifest["top_tags"][:5]}, indent=2))
        return 0

    if args.command == "bigquery":
        csv_file = cfg.sample_data_dir / "youtube_trending_benchmark.csv"
        size = csv_file.stat().st_size if csv_file.exists() else 900_000
        report = validate_and_report_bigquery(cfg, row_count=cfg.benchmark_rows, csv_size_bytes=size)
        print(json.dumps(report, indent=2))
        return 0

    if args.command == "personas":
        for k, p in PERSONA_PROFILES.items():
            print(f"- {k:12s} | {p.title}: {p.primary_goal}")
        return 0

    if args.command == "datasets":
        for k, meta in OPEN_SOURCE_DATASETS.items():
            print(f"- {k}: {meta['name']} ({meta['license']})\n  {meta['url']}")
        return 0

    if args.command == "serve":
        from youtube_ip_agent.cloud.serverless_handler import run_local_server
        run_local_server(port=args.port, host=args.host)
        return 0

    if args.command == "analyze-idea":
        res = analyze_video_idea(
            title=args.title,
            description=args.description,
            tags=args.tags,
            category=args.category,
            region=args.region,
            subscribers=args.subs,
            thumbnail_style=args.thumb,
            channel_name=args.channel,
            brand_name=args.brand,
        )
        print(json.dumps(res, indent=2))
        return 0

    if args.command == "rate-card":
        res = calculate_sponsor_rate(
            expected_views=args.views,
            category=args.category,
            region=args.region,
            engagement_pct=args.engagement,
            deal_type=args.deal_type,
            usage_rights=args.rights,
        )
        print(json.dumps(res, indent=2))
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
