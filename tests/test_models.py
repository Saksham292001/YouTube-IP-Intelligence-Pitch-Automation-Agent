"""Tests for NLP, 1D-CNN, 2D-CNN, KNN, Multi-Task DNN, and Ensemble pipeline."""

import tempfile
import unittest
from pathlib import Path

from youtube_ip_agent.config import AppConfig
from youtube_ip_agent.data.benchmark_generator import generate_benchmark_csv
from youtube_ip_agent.data.downloader import load_dataset
from youtube_ip_agent.data.features import engineer_features
from youtube_ip_agent.models.ensemble import run_intelligence_suite


class TestModels(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._tmp = tempfile.TemporaryDirectory()
        csv_path = Path(cls._tmp.name) / "train_bench.csv"
        generate_benchmark_csv(csv_path, num_rows=450, seed=11)
        cfg = AppConfig(dnn_epochs=18, cnn_epochs=10, knn_k=5)
        records, _ = load_dataset(cfg, csv_path=csv_path)
        cls.samples, _, _ = engineer_features(records)
        cls.suite = run_intelligence_suite(cls.samples, cfg, persona_key="brand")

    @classmethod
    def tearDownClass(cls) -> None:
        cls._tmp.cleanup()

    def test_nlp_outputs_and_topics(self) -> None:
        self.assertGreater(len(self.suite.nlp_engine.vocab), 30)
        self.assertGreaterEqual(len(self.suite.topic_summary), 2)
        out = self.suite.nlp_engine.analyze_sample(self.samples[0])
        self.assertIn(out.sentiment_label, {"Positive", "Neutral", "Caution"})
        self.assertTrue(15.0 <= out.brand_safety_score <= 100.0)
        self.assertTrue(20.0 <= out.hook_score <= 100.0)

    def test_cnn_and_dnn_converge(self) -> None:
        c1_loss = self.suite.cnn1d.loss_history
        c2_loss = self.suite.cnn2d.loss_history
        d_loss = self.suite.dnn.loss_history
        self.assertGreater(c1_loss[0], c1_loss[-1])
        self.assertGreater(c2_loss[0], c2_loss[-1])
        self.assertGreater(d_loss[0], d_loss[-1])

    def test_knn_comps_and_ensemble_scores(self) -> None:
        first_ch = self.suite.channel_leaderboard[0]["channel_title"]
        comps = self.suite.knn.find_lookalike_channels(str(first_ch), top_n=3)
        self.assertEqual(len(comps), 3)
        for v in self.suite.video_scores[:25]:
            self.assertTrue(10.0 <= float(v["ip_score"]) <= 99.5)
        self.assertIn("Ensemble (DNN+KNN+CNN1D)", self.suite.model_metrics)


if __name__ == "__main__":
    unittest.main()
