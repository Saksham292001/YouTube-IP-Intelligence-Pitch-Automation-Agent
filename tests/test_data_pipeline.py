"""Tests for dataset schema normalization, benchmark generator, and feature engineering."""

import tempfile
import unittest
from pathlib import Path

from youtube_ip_agent.config import AppConfig
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.downloader import load_dataset
from youtube_ip_agent.data.features import FEATURE_NAMES, engineer_features, train_test_split
from youtube_ip_agent.data.schema import normalize_row


class TestDataPipeline(unittest.TestCase):
    def test_schema_normalizes_modern_kaggle_aliases(self) -> None:
        raw = {
            "video_id": "abc123",
            "title": "Top 5 AI Tips!",
            "channelTitle": "TechLab",
            "categoryId": "28",
            "publishedAt": "2026-01-10T15:30:00Z",
            "tags": "ai|python|ml",
            "view_count": "250000",
            "likes": "14000",
            "dislikes": "300",
            "commentCount": "950",
            "comments_disabled": "False",
            "ratings_disabled": "False",
            "description": "Helpful tutorial",
        }
        rec = normalize_row(raw, {28: "Science & Technology"}, default_region="IN")
        self.assertEqual(rec.channel_title, "TechLab")
        self.assertEqual(rec.views, 250000)
        self.assertEqual(rec.category_name, "Science & Technology")
        self.assertEqual(rec.region, "IN")
        self.assertEqual(len(rec.tag_list), 3)

    def test_benchmark_and_features(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csv_path = Path(tmp) / "bench.csv"
            generate_benchmark_csv(csv_path, num_rows=200, seed=7)
            cfg = AppConfig()
            records, src = load_dataset(cfg, csv_path=csv_path)
            self.assertEqual(len(records), 200)
            self.assertIn("custom_csv", src)

            samples, means, stds = engineer_features(records)
            self.assertEqual(len(samples), 200)
            self.assertEqual(len(means), len(FEATURE_NAMES))
            self.assertEqual(len(stds), len(FEATURE_NAMES))
            self.assertEqual(len(samples[0].sequence_1d), 12)
            self.assertEqual(len(samples[0].thumbnail_grid_2d), 6)
            self.assertEqual(len(samples[0].thumbnail_grid_2d[0]), 6)

            tr, te = train_test_split(samples, train_ratio=0.8, seed=7)
            self.assertEqual(len(tr), 160)
            self.assertEqual(len(te), 40)


if __name__ == "__main__":
    unittest.main()
