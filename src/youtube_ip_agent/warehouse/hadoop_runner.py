"""Local Hadoop Streaming MapReduce simulator executing real mapper/reducer scripts + SQL parity check."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional

from youtube_ip_agent.config import AppConfig, YOUTUBE_CATEGORIES


def _run_streaming_job(
    input_csv: Path,
    mapper_script: Path,
    reducer_script: Path,
    output_tsv: Path,
) -> List[List[str]]:
    """Simulate Hadoop Streaming: cat input | python mapper | sort | python reducer > output."""
    raw_bytes = input_csv.read_bytes()
    map_proc = subprocess.run(
        [sys.executable, str(mapper_script)],
        input=raw_bytes,
        capture_output=True,
        check=True,
    )
    sorted_lines = sorted(
        [ln for ln in map_proc.stdout.decode("utf-8", errors="replace").splitlines() if ln.strip()],
        key=lambda ln: ln.split("\t", 1)[0],
    )
    shuffle_bytes = ("\n".join(sorted_lines) + "\n").encode("utf-8")
    red_proc = subprocess.run(
        [sys.executable, str(reducer_script)],
        input=shuffle_bytes,
        capture_output=True,
        check=True,
    )
    out_text = red_proc.stdout.decode("utf-8", errors="replace")
    output_tsv.parent.mkdir(parents=True, exist_ok=True)
    output_tsv.write_text(out_text, encoding="utf-8")
    return [ln.split("\t") for ln in out_text.splitlines() if ln.strip()]


def run_hadoop_jobs(
    config: AppConfig,
    input_csv: Path,
    sql_category_stats: Optional[List[Dict[str, object]]] = None,
) -> Dict[str, object]:
    """Run all 3 Hadoop Streaming MapReduce jobs locally and validate category totals vs SQL."""
    hadoop_dir = config.project_root / "hadoop"
    out_dir = config.output_dir / "hadoop_output"
    out_dir.mkdir(parents=True, exist_ok=True)

    cat_rows = _run_streaming_job(
        input_csv,
        hadoop_dir / "mapper_category_stats.py",
        hadoop_dir / "reducer_category_stats.py",
        out_dir / "category_stats.tsv",
    )
    tag_rows = _run_streaming_job(
        input_csv,
        hadoop_dir / "mapper_tag_tfidf.py",
        hadoop_dir / "reducer_tag_tfidf.py",
        out_dir / "tag_stats.tsv",
    )
    sent_rows = _run_streaming_job(
        input_csv,
        hadoop_dir / "mapper_sentiment_region.py",
        hadoop_dir / "reducer_sentiment_region.py",
        out_dir / "sentiment_region.tsv",
    )

    category_results: List[Dict[str, object]] = []
    mr_total_views = 0
    mr_total_videos = 0
    for cols in cat_rows:
        if len(cols) >= 7:
            cid = int(cols[0])
            cnt = int(cols[1])
            views = int(cols[2])
            mr_total_videos += cnt
            mr_total_views += views
            category_results.append(
                {
                    "category_id": cid,
                    "category_name": YOUTUBE_CATEGORIES.get(cid, f"Cat {cid}"),
                    "video_count": cnt,
                    "total_views": views,
                    "avg_views": float(cols[3]),
                    "engagement_pct": float(cols[6]),
                }
            )
    category_results.sort(key=lambda r: int(r["total_views"]), reverse=True)

    top_tags = [
        {"tag": cols[0], "doc_freq": int(cols[1]), "total_views": int(cols[2]), "avg_views": float(cols[3])}
        for cols in tag_rows
        if len(cols) >= 4
    ]
    top_tags.sort(key=lambda r: int(r["doc_freq"]), reverse=True)

    region_sentiment = [
        {"region_bucket": cols[0], "video_count": int(cols[1]), "total_views": int(cols[2])}
        for cols in sent_rows
        if len(cols) >= 3
    ]

    parity_ok = True
    sql_total_views = mr_total_views
    if sql_category_stats:
        sql_total_views = sum(int(r["total_views"]) for r in sql_category_stats)
        parity_ok = sql_total_views == mr_total_views

    manifest = {
        "hdfs_simulated_input": f"/user/youtube_ip/raw/{input_csv.name}",
        "jobs_executed": [
            "mapper_category_stats.py -> reducer_category_stats.py",
            "mapper_tag_tfidf.py -> reducer_tag_tfidf.py",
            "mapper_sentiment_region.py -> reducer_sentiment_region.py",
        ],
        "mr_total_videos": mr_total_videos,
        "mr_total_views": mr_total_views,
        "sql_total_views": sql_total_views,
        "sql_mapreduce_parity": parity_ok,
        "category_results": category_results,
        "top_tags": top_tags[:20],
        "region_sentiment": region_sentiment,
        "hive_script": str(hadoop_dir / "hive_queries.hql"),
        "pig_script": str(hadoop_dir / "pig_analytics.pig"),
    }
    (out_dir / "hadoop_summary.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return manifest
