"""Tests for dual data source (dummy CSV + YouTube API v3 client) and selective outputs."""

import json
import unittest
from pathlib import Path
from unittest.mock import patch

from youtube_ip_agent.config import AppConfig
from youtube_ip_agent.data.youtube_api import _parse_iso_duration, fetch_youtube_api_videos
from youtube_ip_agent.pitch.agent import parse_requested_outputs
from youtube_ip_agent.pipeline import run_full_pipeline


class TestApiAndSelectiveOutputs(unittest.TestCase):
    def test_iso_duration_parser(self) -> None:
        self.assertEqual(_parse_iso_duration("PT12M34S"), 754)
        self.assertEqual(_parse_iso_duration("PT1H02M05S"), 3725)
        self.assertEqual(_parse_iso_duration("PT45S"), 45)

    def test_missing_api_key_fails_cleanly(self) -> None:
        with patch.dict("os.environ", {"YOUTUBE_API_KEY": ""}, clear=False):
            with self.assertRaises(ValueError) as ctx:
                fetch_youtube_api_videos(region="IN", api_key=None)
            self.assertIn("YOUTUBE_API_KEY", str(ctx.exception))

    def test_mocked_youtube_api_fetch_normalizes(self) -> None:
        fake_videos = {
            "items": [
                {
                    "id": "vid001",
                    "snippet": {
                        "title": "Top 5 Free AI Apps",
                        "channelId": "ch001",
                        "channelTitle": "StudySpark",
                        "categoryId": "27",
                        "publishedAt": "2026-02-01T14:00:00Z",
                        "tags": ["ai", "students"],
                        "description": "Helpful guide with partner link.",
                        "thumbnails": {"high": {"url": "https://example.com/t.jpg"}},
                    },
                    "statistics": {"viewCount": "120000", "likeCount": "6500", "commentCount": "420"},
                    "contentDetails": {"duration": "PT8M15S"},
                }
            ]
        }
        fake_channels = {"items": [{"id": "ch001", "statistics": {"subscriberCount": "85000"}}]}

        with patch("youtube_ip_agent.data.youtube_api._fetch_json", side_effect=[fake_videos, fake_channels]):
            recs, _ = fetch_youtube_api_videos(region="IN", max_results=5, api_key="test-key")
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0].channel_title, "StudySpark")
        self.assertEqual(recs[0].subscriber_estimate, 85000)
        self.assertEqual(recs[0].video_duration_sec, 495)
        self.assertTrue(recs[0].is_sponsored)
        self.assertEqual(recs[0].region, "IN")

    def test_parse_requested_outputs(self) -> None:
        self.assertEqual(parse_requested_outputs("docs,slides"), {"docs", "slides"})
        self.assertEqual(parse_requested_outputs("doc,xlsx"), {"docs", "sheets"})
        self.assertEqual(parse_requested_outputs("all"), {"docs", "sheets", "slides", "html"})

    def test_dummy_csv_and_selective_outputs(self) -> None:
        dummy_csv = AppConfig().data_dir / "dummy_youtube_data.csv"
        self.assertTrue(dummy_csv.exists(), "data/dummy_youtube_data.csv must exist")
        cfg = AppConfig(dnn_epochs=6, cnn_epochs=6, knn_k=5)
        res = run_full_pipeline(config=cfg, source="dummy", persona_key="creator", max_rows=150, outputs="docs,slides")
        self.assertEqual(set(res["deliverables"].keys()), {"docx", "pptx"})
        self.assertTrue(Path(res["deliverables"]["docx"]).exists())
        self.assertTrue(Path(res["deliverables"]["pptx"]).exists())
        self.assertTrue(res["hadoop_manifest"]["sql_mapreduce_parity"])


if __name__ == "__main__":
    unittest.main()
