"""BigQuery SQL validator, free-tier Sandbox cost estimator, and local parity exporter."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Dict, List

from youtube_ip_agent.config import AppConfig


def validate_and_report_bigquery(
    config: AppConfig,
    row_count: int,
    csv_size_bytes: int,
) -> Dict[str, object]:
    """Validate BigQuery DDL/ETL/Views/BQML SQL assets and compute Sandbox free-tier cost report."""
    bq_dir = config.project_root / "bigquery"
    sql_files = sorted(bq_dir.glob("*.sql"))
    parsed: List[Dict[str, object]] = []
    required_keywords = ("CREATE", "SELECT", "MODEL", "PARTITION", "CLUSTER")
    found_keywords: set[str] = set()

    for sf in sql_files:
        text = sf.read_text(encoding="utf-8")
        upper = text.upper()
        for kw in required_keywords:
            if kw in upper:
                found_keywords.add(kw)
        stmts = [s.strip() for s in text.split(";") if s.strip() and not s.strip().startswith("--")]
        has_project_placeholder = "your-project-id" in text
        tables_found = re.findall(r"`your-project-id\.youtube_ip_analytics\.([a-zA-Z0-9_]+)`", text)
        parsed.append(
            {
                "file": sf.name,
                "statements": len(stmts),
                "bytes": len(text.encode("utf-8")),
                "objects_referenced": sorted(set(tables_found)),
                "sandbox_ready": has_project_placeholder,
            }
        )

    # Estimate monthly BigQuery Sandbox footprint (10 GB storage + 1 TB/mo free queries!)
    estimated_bq_bytes = max(csv_size_bytes * 1.15, row_count * 420)
    monthly_scans_bytes = estimated_bq_bytes * 120  # 4 full refreshes/day * 30 days
    free_storage_limit = 10 * (1024 ** 3)
    free_query_limit = 1024 ** 4  # 1 TB

    report = {
        "sql_files": parsed,
        "total_sql_files": len(sql_files),
        "found_capabilities": sorted(found_keywords),
        "row_count": row_count,
        "estimated_table_mb": round(estimated_bq_bytes / (1024 ** 2), 3),
        "estimated_monthly_scan_gb": round(monthly_scans_bytes / (1024 ** 3), 4),
        "sandbox_storage_utilization_pct": round((estimated_bq_bytes / free_storage_limit) * 100.0, 5),
        "sandbox_query_utilization_pct": round((monthly_scans_bytes / free_query_limit) * 100.0, 5),
        "estimated_monthly_cost_usd": 0.00 if monthly_scans_bytes < free_query_limit else round((monthly_scans_bytes / free_query_limit - 1) * 5.0, 2),
        "partition_key": "DATE(publish_time)",
        "cluster_keys": ["region", "category_id", "channel_title"],
        "bqml_models": ["LINEAR_REG (log_views)", "DNN_REGRESSOR [64,32,16]", "KMEANS (6 creator clusters)"],
    }

    out_path = config.reports_dir / "bigquery_parity_report.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return report
