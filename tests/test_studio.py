"""Tests for everyday Quick Studio tools (title analyzer, rate card, pitch email, CLI)."""

import unittest

from youtube_ip_agent.studio import analyze_video_idea, calculate_sponsor_rate


class TestEverydayStudio(unittest.TestCase):
    def test_analyze_video_idea_positive_and_risky(self) -> None:
        good = analyze_video_idea(
            title="Top 5 Free AI Tools for Students in 2026 — Full Guide",
            description="Helpful step-by-step tutorial loved by viewers.",
            category="Education",
            region="IN",
            subscribers=50_000,
            channel_name="StudySpark",
            brand_name="Notion",
        )
        self.assertGreaterEqual(good["hook_score"], 75.0)
        self.assertEqual(good["sentiment_label"], "Positive")
        self.assertIn("StudySpark x Notion", good["pitch_email"])
        self.assertIn("INR", good["pitch_email"])
        self.assertIn("local time", good["best_upload_window"])

        risky = analyze_video_idea(
            title="Shocking scandal and boycott backlash",
            description="Controversy crisis disaster",
            category="News & Politics",
            region="US",
        )
        self.assertEqual(risky["sentiment_label"], "Caution")
        self.assertLess(risky["brand_safety_score"], 70.0)
        self.assertGreaterEqual(len(risky["risk_flags"]), 2)

    def test_sponsor_rate_calculator_scaling(self) -> None:
        base = calculate_sponsor_rate(50_000, category="Science & Technology", region="US", deal_type="midroll_60s")
        ded = calculate_sponsor_rate(50_000, category="Science & Technology", region="US", deal_type="dedicated_video")
        rights = calculate_sponsor_rate(50_000, category="Science & Technology", region="US", deal_type="midroll_60s", usage_rights="paid_ads_90d")
        self.assertLess(base["rate_low_usd"], base["rate_fair_usd"])
        self.assertLess(base["rate_fair_usd"], base["rate_stretch_usd"])
        self.assertGreater(ded["rate_fair_usd"], base["rate_fair_usd"] * 2.0)
        self.assertGreater(rights["rate_fair_usd"], base["rate_fair_usd"] * 1.4)


if __name__ == "__main__":
    unittest.main()
