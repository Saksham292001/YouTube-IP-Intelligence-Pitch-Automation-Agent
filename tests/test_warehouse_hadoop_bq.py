"""Tests for SQL Star Warehouse, Hadoop MapReduce Streaming parity, and BigQuery validation."""

import tempfile
import unittest
from pathlib import Path

from youtube_ip_agent.config import AppConfig
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.downloader import load_dataset
from youtube_ip_agent.data.features import engineer_features
from youtube_ip_agent.models.ensemble import run_intelligence_suite
from youtube_ip_agent.warehouse.bigquery_parity import validate_and_report_bigquery
from youtube_ip_agent.warehouse.hadoop_runner import run_hadoop_jobs
from youtube_ip_agent.warehouse.sql_warehouse import build_and_query_warehouse


class TestWarehouseHadoopBigQuery(unittest.TestCase):
    def test_sql_hadoop_parity_and_bigquery_report(self) -> None:
        cfg = AppConfig(dnn_epochs=8, cnn_epochs=6, knn_k=5)
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "mr_bench.csv"
            generate_benchmark_csv(csv_path, num_rows=220, seed=19)
            records, _ = load_dataset(cfg, csv_path=csv_path)
            samples, _, _ = engineer_features(records)
            suite = run_intelligence_suite(samples, cfg)

            sql_res = build_and_query_warehouse(cfg, suite.video_scores)
            self.assertGreater(len(sql_res["category_stats"]), 5)
            self.assertGreater(len(sql_res["region_stats"]), 5)
            self.assertEqual(len(sql_res["publish_window"]), 24)

            mr = run_hadoop_jobs(cfg, input_csv=csv_path, sql_category_stats=sql_res["category_stats"])
            self.assertTrue(mr["sql_mapreduce_parity"], f"Mismatch: MR={mr['mr_total_views']} vs SQL={mr['sql_total_views']}")
            self.assertEqual(mr["mr_total_videos"], 220)
            self.assertGreater(len(mr["top_tags"]), 5)

            bq = validate_and_report_bigquery(cfg, row_count=220, csv_size_bytes=csv_path.stat().st_size)
            self.assertEqual(bq["total_sql_files"], 4)
            self.assertEqual(bq["estimated_monthly_cost_usd"], 0.0)


if __name__ == "__main__":
    unittest.main()
