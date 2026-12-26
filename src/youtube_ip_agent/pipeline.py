"""End-to-end orchestrator connecting Ingestion -> AI/ML/DL -> SQL -> Hadoop -> BigQuery -> Pitch Pack."""

from __future__ import annotations

import time
from pathlib import Path
from typing import Dict, Optional

from youtube_ip_agent.config import AppConfig, PERSONA_PROFILES
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.downloader import load_dataset
from youtube_ip_agent.data.features import engineer_features
from youtube_ip_agent.data.youtube_api import fetch_youtube_api_videos
from youtube_ip_agent.models.ensemble import run_intelligence_suite
from youtube_ip_agent.pitch.agent import generate_pitch_pack
from youtube_ip_agent.warehouse.bigquery_parity import validate_and_report_bigquery
from youtube_ip_agent.warehouse.hadoop_runner import run_hadoop_jobs
from youtube_ip_agent.warehouse.sql_warehouse import build_and_query_warehouse


def run_full_pipeline(
    config: Optional[AppConfig] = None,
    persona_key: str = "agency",
    source: str = "csv",
    api_key: Optional[str] = None,
    region: str = "US",
    api_max_results: int = 100,
    csv_path: Optional[Path] = None,
    max_rows: Optional[int] = None,
    download_open_data: bool = False,
    outputs: str = "all",
) -> Dict[str, object]:
    """Execute the YouTube IP Intelligence & Pitch Automation workflow (Local CSV or live YouTube API)."""
    t0 = time.perf_counter()
    cfg = config or AppConfig()
    cfg.ensure_dirs()
    if persona_key not in PERSONA_PROFILES:
        raise ValueError(f"Unknown persona '{persona_key}'. Valid options: {list(PERSONA_PROFILES)}")

    src_mode = source.strip().lower()
    if src_mode not in {"csv", "dummy", "youtube-api"}:
        raise ValueError(f"Unknown source '{source}'. Choose 'csv', 'dummy', or 'youtube-api'.")

    mr_csv: Optional[Path] = None
    if src_mode == "youtube-api":
        print(f"[1/6] Fetching live data from YouTube Data API v3 (region={region.upper()}, max={api_max_results})...")
        api_csv = cfg.raw_data_dir / f"youtube_api_{region.upper()}.csv"
        cat_json = cfg.sample_data_dir / "US_category_id.json"
        records, mr_csv = fetch_youtube_api_videos(
            region=region,
            max_results=api_max_results,
            api_key=api_key,
            save_csv_path=api_csv,
            category_json_path=cat_json if cat_json.exists() else None,
        )
        source_label = f"youtube_api_v3:{region.upper()}"
    else:
        if src_mode == "dummy" and csv_path is None:
            dummy_file = cfg.data_dir / "dummy_youtube_data.csv"
            if not dummy_file.exists():
                generate_benchmark_csv(dummy_file, num_rows=500, seed=123)
            csv_path = dummy_file
        print(f"[1/6] Loading local CSV dataset (source={src_mode}, persona={persona_key})...")
        records, source_label = load_dataset(
            cfg,
            csv_path=csv_path,
            max_rows=max_rows,
            download_open_data=download_open_data,
        )
    print(f"      Loaded {len(records):,} records from {source_label}")

    # Determine CSV path for Hadoop MapReduce streaming (respecting max_rows so SQL==MR parity always holds!)
    if mr_csv is None:
        if csv_path and csv_path.exists():
            mr_csv = csv_path
        else:
            raw_csvs = sorted(cfg.raw_data_dir.glob("*.csv"))
            if raw_csvs:
                mr_csv = raw_csvs[0]
            else:
                mr_csv = cfg.sample_data_dir / "youtube_trending_benchmark.csv"
                if not mr_csv.exists():
                    generate_benchmark_csv(mr_csv, num_rows=cfg.benchmark_rows, seed=cfg.random_seed)

    if max_rows is not None and src_mode != "youtube-api" and mr_csv.exists():
        sliced_csv = cfg.processed_dir / "hadoop_input_slice.csv"
        with mr_csv.open("r", encoding="utf-8", errors="replace") as src_f, sliced_csv.open("w", encoding="utf-8", newline="") as dst_f:
            header = src_f.readline()
            dst_f.write(header)
            for _ in range(len(records)):
                ln = src_f.readline()
                if not ln:
                    break
                dst_f.write(ln)
        mr_csv = sliced_csv

    print("[2/6] Engineering tabular, NLP text, 1D sequence, and 2D thumbnail proxy features...")
    samples, _, _ = engineer_features(records)

    print("[3/6] Training AI/ML/DL suite (NLP, 1D-CNN, 2D-CNN, KNN, Multi-Task DNN)...")
    suite = run_intelligence_suite(samples, cfg, persona_key=persona_key)
    ens = suite.model_metrics["Ensemble (DNN+KNN+CNN1D)"]
    dnn_m = suite.model_metrics["DNN (Multi-Task MLP)"]
    print(
        f"      Train={suite.train_count:,} Test={suite.test_count:,} | "
        f"Ensemble R2={ens['r2']} RMSE={ens['rmse']} | DNN Tier Acc={dnn_m['accuracy']}"
    )

    print("[4/6] Populating SQL Star-Schema Warehouse & running CTE/Window analytics...")
    sql_results = build_and_query_warehouse(cfg, suite.video_scores, persona_key=persona_key)

    print("[5/6] Executing Hadoop MapReduce Streaming jobs & BigQuery Sandbox parity checks...")
    hadoop_manifest = run_hadoop_jobs(
        cfg,
        input_csv=mr_csv,
        sql_category_stats=sql_results["category_stats"],  # type: ignore[arg-type]
    )
    bq_report = validate_and_report_bigquery(
        cfg,
        row_count=len(records),
        csv_size_bytes=mr_csv.stat().st_size if mr_csv.exists() else 0,
    )
    print(
        f"      Hadoop SQL Parity={hadoop_manifest['sql_mapreduce_parity']} | "
        f"BigQuery Sandbox Est. Cost=${bq_report['estimated_monthly_cost_usd']:.2f}/mo"
    )

    print(f"[6/6] Generating requested pitch deliverables (outputs={outputs})...")
    deliverables = generate_pitch_pack(
        cfg,
        suite=suite,
        sql_results=sql_results,
        hadoop_manifest=hadoop_manifest,
        bq_report=bq_report,
        source_label=source_label,
        persona_key=persona_key,
        outputs=outputs,
    )

    elapsed = round(time.perf_counter() - t0, 2)
    print(f"[DONE] Completed full pipeline in {elapsed:.2f}s.")
    for kind, path in deliverables.items():
        print(f"       -> {kind.upper():4s}: {path}")

    return {
        "elapsed_sec": elapsed,
        "source_label": source_label,
        "record_count": len(records),
        "model_metrics": suite.model_metrics,
        "sql_db_path": sql_results["db_path"],
        "hadoop_manifest": hadoop_manifest,
        "bigquery_report": bq_report,
        "deliverables": deliverables,
    }
