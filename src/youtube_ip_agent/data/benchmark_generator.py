"""Deterministic multi-region, multi-spectrum benchmark dataset generator.

Generates realistic open-schema YouTube Trending CSV rows (matching the exact
16-column Kaggle Trending YouTube Video Statistics schema plus enrichment
metadata) so the entire AI/ML/DL, SQL, Hadoop, BigQuery, and Pitch Automation
pipeline runs 100% offline with zero API keys.
"""

from __future__ import annotations

import csv
import datetime as dt
import math
import random
from pathlib import Path
from typing import Dict, List, Tuple

from youtube_ip_agent.config import REGION_METADATA, YOUTUBE_CATEGORIES
from youtube_ip_agent.data.schema import EXTENDED_COLUMNS

# 60 Creator IP archetypes spanning 15 categories (4 creators per category)
CREATOR_ARCHETYPES: Dict[int, List[Tuple[str, int, str, float]]] = {
    28: [  # Science & Technology
        ("QuantumByte Labs", 2_800_000, "bold_contrast_tech", 1.35),
        ("CircuitCraft AI", 1_450_000, "clean_editorial", 1.18),
        ("SiliconScope Daily", 920_000, "minimal_product", 1.05),
        ("DeepStack Explained", 3_600_000, "diagram_overlay", 1.48),
    ],
    27: [  # Education
        ("DataMind Academy", 2_100_000, "diagram_overlay", 1.28),
        ("ConceptForge", 1_750_000, "clean_editorial", 1.22),
        ("Atlas of Ideas", 880_000, "minimal_product", 0.96),
        ("BrightPath Learning", 1_240_000, "face_reaction_bright", 1.10),
    ],
    20: [  # Gaming
        ("PixelApex", 4_900_000, "neon_gaming", 1.55),
        ("VortexArena", 2_650_000, "face_reaction_bright", 1.30),
        ("RetroQuest Studio", 1_120_000, "bold_contrast_tech", 1.08),
        ("FrameRate Legends", 3_200_000, "neon_gaming", 1.42),
    ],
    10: [  # Music
        ("Soundwave Collective", 6_500_000, "cinematic_dark", 1.72),
        ("EchoPulse Records", 3_800_000, "bold_contrast_tech", 1.44),
        ("IndieChord Sessions", 1_050_000, "clean_editorial", 0.98),
        ("BassLine Horizon", 4_200_000, "neon_gaming", 1.50),
    ],
    24: [  # Entertainment
        ("PeakChallenge TV", 7_100_000, "face_reaction_bright", 1.85),
        ("CinemaPulse Media", 2_900_000, "cinematic_dark", 1.32),
        ("MidnightPop Network", 1_850_000, "bold_contrast_tech", 1.16),
        ("ViralStory Studio", 5_400_000, "face_reaction_bright", 1.62),
    ],
    23: [  # Comedy
        ("Punchline Factory", 3_300_000, "face_reaction_bright", 1.38),
        ("SarcasmDept", 1_650_000, "clean_editorial", 1.12),
        ("SketchGrid", 2_400_000, "face_reaction_bright", 1.26),
        ("DailyBanter Club", 950_000, "minimal_product", 0.94),
    ],
    26: [  # Howto & Style
        ("MinimalAtelier", 1_900_000, "minimal_product", 1.20),
        ("ChefTable Craft", 2_750_000, "clean_editorial", 1.34),
        ("StudioGlow Guide", 1_400_000, "face_reaction_bright", 1.15),
        ("HomeBuild Blueprint", 1_100_000, "diagram_overlay", 1.06),
    ],
    17: [  # Sports
        ("PitchSide Analytics", 2_250_000, "bold_contrast_tech", 1.28),
        ("ApexTrack Official", 3_900_000, "face_reaction_bright", 1.46),
        ("CourtVision Pro", 1_520_000, "diagram_overlay", 1.14),
        ("Endurance Lab", 980_000, "cinematic_dark", 1.02),
    ],
    19: [  # Travel & Events
        ("NomadLens 4K", 2_600_000, "cinematic_dark", 1.33),
        ("HorizonPass", 1_320_000, "clean_editorial", 1.11),
        ("StreetFood Atlas", 3_150_000, "face_reaction_bright", 1.40),
        ("SoloTrail Journal", 860_000, "cinematic_dark", 0.95),
    ],
    2: [  # Autos & Vehicles
        ("TorqueLine Garage", 2_450_000, "minimal_product", 1.29),
        ("EV Benchmark Lab", 1_680_000, "bold_contrast_tech", 1.21),
        ("TrackDay Diaries", 1_220_000, "cinematic_dark", 1.09),
        ("AeroMotor Review", 890_000, "minimal_product", 0.98),
    ],
    25: [  # News & Politics
        ("GlobalBrief Wire", 3_400_000, "clean_editorial", 1.36),
        ("PolicyLens Today", 1_180_000, "diagram_overlay", 1.05),
        ("MarketPulse Desk", 2_050_000, "bold_contrast_tech", 1.24),
        ("CivicSignal", 790_000, "clean_editorial", 0.90),
    ],
    22: [  # People & Blogs
        ("CreatorFoundry", 1_850_000, "face_reaction_bright", 1.20),
        ("DayOne Founders", 1_150_000, "clean_editorial", 1.07),
        ("EverydayCraft", 2_300_000, "face_reaction_bright", 1.25),
        ("QuietRoutine", 920_000, "minimal_product", 0.96),
    ],
    1: [  # Film & Animation
        ("FrameShift Cinema", 3_100_000, "cinematic_dark", 1.41),
        ("ToonForge Originals", 4_400_000, "neon_gaming", 1.54),
        ("VFX Breakdown Hub", 1_550_000, "bold_contrast_tech", 1.19),
        ("ShortReel Collective", 960_000, "cinematic_dark", 1.01),
    ],
    15: [  # Pets & Animals
        ("PawsAndWonder", 2_500_000, "face_reaction_bright", 1.30),
        ("WildEarth Notes", 1_720_000, "cinematic_dark", 1.18),
        ("RescueTales HD", 1_300_000, "clean_editorial", 1.12),
        ("Aquascape Zen", 780_000, "minimal_product", 0.93),
    ],
    29: [  # Nonprofits & Activism
        ("GreenGrid Initiative", 940_000, "clean_editorial", 1.00),
        ("OpenHealth Alliance", 1_260_000, "diagram_overlay", 1.08),
        ("CleanWater Stories", 1_480_000, "cinematic_dark", 1.14),
        ("FutureCivic Lab", 680_000, "clean_editorial", 0.88),
    ],
}

TITLE_TEMPLATES: Dict[int, List[str]] = {
    28: [
        "I Built a {adj} AI Agent in {num} Minutes — Full Benchmark",
        "{topic} Explained: Why {year} Changes Everything",
        "Inside the New {topic} Chip: Real-World Speed Test",
        "Top {num} {topic} Tools That Actually Save Hours",
        "Honest Review: Is {topic} Worth the Hype in {year}?",
    ],
    27: [
        "Master {topic} in {num} Steps (Zero Experience Needed)",
        "The Science Behind {topic}: Visual Deep Dive",
        "Why Most Students Fail {topic} — And How to Fix It",
        "Complete {year} Roadmap for {topic} Careers",
        "{num} Mental Models That Make {topic} Effortless",
    ],
    20: [
        "{num}-Hour {topic} Challenge: Can We Beat the World Record?",
        "The {adj} Meta Update Broke {topic} Completely",
        "Pro Players Reveal {num} Secret {topic} Tactics",
        "Zero-to-Hero {topic} Ranked Climb Finale",
        "First Look: Next-Gen {topic} Gameplay in 4K",
    ],
    10: [
        "{adj} Live Session: {topic} Acoustic Premiere",
        "Official Music Video: {topic} ({year} Mix)",
        "Behind the Beat: Producing a Hit {topic} Track",
        "Top {num} {topic} Remixes of the Season",
        "Studio Breakdown: Layering Vocals for {topic}",
    ],
    24: [
        "We Tested {num} {adj} Viral Myths So You Don't Have To",
        "Extreme {topic} Showdown: Amateur vs Pro",
        "24 Hours Inside a Secret {topic} Production",
        "I Tried the Most {adj} {topic} Experience on Earth",
        "Mystery Box {topic} Finale — Massive Surprise!",
    ],
    23: [
        "Every {topic} Meeting in {num} Seconds",
        "When {topic} Goes Hilariously Wrong (Full Sketch)",
        "Types of People at a {topic} Conference",
        "We Let AI Write Our {topic} Stand-Up Set",
        "Unfiltered {topic} Debate With Zero Preparation",
    ],
    26: [
        "{num} Effortless {topic} Upgrades Under $50",
        "The Complete {year} Guide to {topic}",
        "Before & After: {adj} {topic} Studio Makeover",
        "Stop Making These {num} {topic} Mistakes",
        "Pro Chef Reveals the {adj} Secret to {topic}",
    ],
    17: [
        "Tactical Breakdown: How {topic} Dominated the Final",
        "Training Like a Pro {topic} Athlete for {num} Days",
        "Top {num} Unbelievable {topic} Moments of {year}",
        "Data Proof: Why {topic} Strategy Is Changing Forever",
        "Behind the Scenes: Recovery Science in {topic}",
    ],
    19: [
        "48 Hours in {topic}: Hidden Gems & Local Budget Guide",
        "Why Everyone Is Traveling to {topic} in {year}",
        "{num} Unforgettable Street Foods in {topic}",
        "Solo Journey Through {topic} (4K Cinematic Film)",
        "Luxury vs Budget {topic}: Which Experience Wins?",
    ],
    2: [
        "{topic} Long-Term Review After {num}0,000 Miles",
        "Range Test: New Electric {topic} vs Highway Reality",
        "Inside the Factory Building the {adj} {topic}",
        "{num} Hidden Features in the {year} {topic}",
        "Drag Race & Track Lap: {topic} Ultimate Comparison",
    ],
    25: [
        "Global {topic} Briefing: What Markets Are Pricing In",
        "How {topic} Policy Shifts Impact Everyday Budgets",
        "Deep Analysis: {num} Charts Explaining {topic}",
        "Crisis or Opportunity? The Truth About {topic}",
        "Fact-Checking the Biggest {topic} Headlines This Week",
    ],
    22: [
        "How I Scaled a {topic} Channel From 0 to 1M",
        "A Realistic Week Building My {topic} Startup",
        "What Nobody Tells You About {topic} Revenue",
        "My Minimal {topic} Workflow & Gear Setup ({year})",
        "Answering {num} Tough Questions About {topic}",
    ],
    1: [
        "Original Sci-Fi Short: {topic} (4K Official Film)",
        "How VFX Artists Built the {adj} {topic} Scene",
        "Animated Pilot: {topic} — Episode 1",
        "Cinematography Masterclass: Lighting {topic}",
        "Director Breakdown: Framing Emotion in {topic}",
    ],
    15: [
        "Rescuing a Shy {topic}: Heartwarming Transformation",
        "{num} Fascinating Facts About {topic} Behavior",
        "Building a Self-Sustaining {topic} Habitat",
        "First Snow Day for Our {topic} Crew!",
        "Wildlife Cam Captures Rare {topic} Moment",
    ],
    29: [
        "How One Community Solved {topic} With Open Data",
        "Impact Report {year}: Scaling {topic} Access Globally",
        "Inside the Volunteers Transforming {topic}",
        "{num} Evidence-Backed Solutions for {topic}",
        "Documentary: The Future of Sustainable {topic}",
    ],
}

TOPIC_BANK: Dict[int, List[str]] = {
    28: ["LLM Agents", "Edge Compute", "Quantum Chips", "Python Pipelines", "Spatial Video", "Neural Audio"],
    27: ["Machine Learning", "SQL Analytics", "BigQuery ML", "Hadoop Clusters", "Linear Algebra", "System Design"],
    20: ["Starfield Mod", "Esports Finals", "Indie Roguelike", "Battle Royale", "Speedrun Tour", "VR Arena"],
    10: ["Synthwave", "Lo-Fi Jazz", "Indie Pop", "Electronic Fusion", "Orchestral Film", "Acoustic Folk"],
    24: ["Creator Games", "Sound Stage", "Mystery Vault", "Stunt Course", "Talent Battle", "Live Quiz"],
    23: ["Remote Work", "Tech Support", "Startup Pitch", "Holiday Dinner", "Gym Culture", "Airport Lounge"],
    26: ["Minimal Desk", "Sourdough", "Capsule Wardrobe", "Skincare Routine", "Espresso Bar", "Smart Lighting"],
    17: ["Marathon Pace", "Champions League", "Cricket Analytics", "NBA Spacing", "F1 Telemetry", "Trail Cycling"],
    19: ["Kyoto", "Lisbon", "Reykjavik", "Mumbai", "Patagonia", "Seoul"],
    2: ["EV Crossover", "Hybrid SUV", "Track Coupe", "City Commuter", "Off-Road Rig", "Solar Camper"],
    25: ["AI Regulation", "Semiconductor Trade", "Green Energy", "Housing Supply", "Creator Tax", "Digital Privacy"],
    22: ["Creator Economy", "Solo SaaS", "Content Studio", "Digital Nomad", "Brand Deals", "Newsletter"],
    1: ["Orbital Drift", "Neon Noir", "Stop Motion", "Color Grading", "Sound Design", "Micro-Budget"],
    15: ["Golden Retriever", "Coral Reef", "Snow Leopard", "Rescue Cat", "Barn Owl", "Sea Otter"],
    29: ["Clean Water", "Solar Microgrid", "Open Education", "Urban Forests", "Food Rescue", "Accessible Tech"],
}

ADJECTIVES = ["Amazing", "Honest", "Ultimate", "Revolutionary", "Practical", "Fast", "Smart", "Bold", "Clean", "Viral"]

# Controlled sentiment/safety phrases so NLP module detects real positive, neutral, and brand-risk variance
POSITIVE_PHRASES = [
    "inspiring community collaboration",
    "brilliant breakdown with practical insights",
    "outstanding production quality and verified data",
    "helpful step-by-step tutorial loved by viewers",
    "empowering creator story with massive impact",
]
NEUTRAL_PHRASES = [
    "standard weekly summary and scheduled updates",
    "comprehensive benchmark comparison with methodology notes",
    "archived livestream highlights and reference links",
    "detailed specification sheet and timeline overview",
]
CAUTION_PHRASES = [
    "heated controversy and disputed claims spark backlash",
    "shocking rumor warning raises serious skepticism",
    "failed experiment disaster triggers harsh criticism",
    "scandal debate intensifies amid boycott threats",
]


def _make_video_id(rng: random.Random, idx: int) -> str:
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_-"
    prefix = "".join(rng.choice(alphabet) for _ in range(7))
    return f"{prefix}{idx % 9999:04d}"


def _sample_tags(rng: random.Random, category_name: str, topic: str, region: str) -> str:
    if rng.random() < 0.04:
        return "[none]"
    base = [
        category_name.lower().replace(" & ", " "),
        topic.lower(),
        f"{topic.lower()} 2026",
        f"{region.lower()} trending",
        "tutorial" if rng.random() < 0.35 else "review",
        "deep dive" if rng.random() < 0.4 else "highlights",
        "creator economy" if rng.random() < 0.3 else "official",
        "4k" if rng.random() < 0.35 else "guide",
        "analytics" if rng.random() < 0.25 else "viral",
    ]
    k = rng.randint(4, 9)
    chosen = rng.sample(base, min(k, len(base)))
    return "|".join(f'"{t}"' for t in chosen)


def generate_benchmark_csv(
    output_path: Path,
    num_rows: int = 3000,
    seed: int = 42,
) -> Path:
    """Create a deterministic multi-region YouTube trending benchmark CSV."""
    rng = random.Random(seed)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    categories = list(YOUTUBE_CATEGORIES.keys())
    regions = list(REGION_METADATA.keys())
    start_date = dt.datetime(2025, 9, 1, 0, 0, 0)

    # Create a pool of reusable video IDs so ~25% of rows represent multi-day trending velocity
    base_video_pool: List[Dict[str, object]] = []

    rows: List[Dict[str, object]] = []
    for i in range(num_rows):
        is_repeat = bool(base_video_pool) and rng.random() < 0.22
        if is_repeat:
            orig = rng.choice(base_video_pool)
            day_offset = rng.randint(1, 5)
            orig_dt: dt.datetime = orig["trend_dt"]  # type: ignore[assignment]
            trend_dt = orig_dt + dt.timedelta(days=day_offset)
            growth = 1.0 + rng.uniform(0.18, 0.95) * (day_offset ** 0.55)
            views = int(orig["views"] * growth)  # type: ignore[operator]
            likes = int(orig["likes"] * (growth * rng.uniform(0.95, 1.05)))  # type: ignore[operator]
            dislikes = int(orig["dislikes"] * (growth * rng.uniform(0.90, 1.12)))  # type: ignore[operator]
            comments = int(orig["comment_count"] * (growth * rng.uniform(0.94, 1.08)))  # type: ignore[operator]
            row = dict(orig)
            row.pop("trend_dt", None)
            row["trending_date"] = trend_dt.strftime("%y.%d.%m")
            row["views"] = views
            row["likes"] = likes
            row["dislikes"] = dislikes
            row["comment_count"] = comments
            rows.append(row)
            continue

        cid = rng.choice(categories)
        cname = YOUTUBE_CATEGORIES[cid]
        region = rng.choice(regions)
        channel_name, subs, thumb_style, creator_mult = rng.choice(CREATOR_ARCHETYPES[cid])
        topic = rng.choice(TOPIC_BANK[cid])
        adj = rng.choice(ADJECTIVES)
        num = rng.choice([3, 5, 7, 10, 12, 15, 24, 30])
        year = rng.choice([2025, 2026])
        title = rng.choice(TITLE_TEMPLATES[cid]).format(topic=topic, adj=adj, num=num, year=year)

        # Publish timestamp & trending lag
        pub_days = rng.randint(0, 145)
        # Bias slightly toward prime upload hours (13:00-20:00 UTC)
        pub_hour = rng.choices(
            list(range(24)),
            weights=[1, 1, 1, 1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 8, 9, 9, 9, 8, 7, 6, 5, 4, 3, 2],
            k=1,
        )[0]
        pub_min = rng.choice([0, 15, 30, 45])
        pub_dt = start_date + dt.timedelta(days=pub_days, hours=pub_hour, minutes=pub_min)
        trend_dt = pub_dt + dt.timedelta(days=rng.randint(0, 3))

        # Sentiment & brand safety profile
        r_sent = rng.random()
        if r_sent < 0.62:
            sentiment_phrase = rng.choice(POSITIVE_PHRASES)
            sent_factor = 1.08
            dislike_rate = rng.uniform(0.015, 0.045)
        elif r_sent < 0.88:
            sentiment_phrase = rng.choice(NEUTRAL_PHRASES)
            sent_factor = 1.00
            dislike_rate = rng.uniform(0.035, 0.085)
        else:
            sentiment_phrase = rng.choice(CAUTION_PHRASES)
            sent_factor = 0.94
            dislike_rate = rng.uniform(0.14, 0.34)

        # Realistic heavy-tailed views driven by creator strength, category, timing, thumb style, title hook
        reg_scale = 1.35 if region in {"US", "IN"} else (1.05 if region in {"GB", "BR", "JP", "KR"} else 0.92)
        prime_boost = 1.18 if 13 <= pub_hour <= 19 else 0.94
        style_boost = {
            "face_reaction_bright": 1.24,
            "bold_contrast_tech": 1.18,
            "neon_gaming": 1.20,
            "cinematic_dark": 1.14,
            "diagram_overlay": 1.09,
            "clean_editorial": 1.02,
            "minimal_product": 0.98,
        }.get(thumb_style, 1.0)
        title_hook = 1.15 if ("?" in title or "!" in title or any(ch.isdigit() for ch in title)) else 1.0
        cat_scale = 1.45 if cid in {10, 24, 20} else (1.18 if cid in {28, 17, 1} else 0.95)
        log_noise = rng.gauss(0.0, 0.58)
        base_views = 180_000 * creator_mult * reg_scale * prime_boost * style_boost * title_hook * cat_scale * sent_factor
        views = int(max(18_000, min(95_000_000, base_views * math.exp(log_noise))))

        # Category-aware engagement ratios
        eng_base = {
            28: 0.056, 27: 0.062, 20: 0.059, 10: 0.044, 24: 0.047,
            23: 0.055, 26: 0.052, 17: 0.048, 19: 0.053, 2: 0.049,
            25: 0.036, 22: 0.057, 1: 0.054, 15: 0.061, 29: 0.060,
        }.get(cid, 0.048)
        like_rate = max(0.012, min(0.14, rng.gauss(eng_base * 0.86, 0.014)))
        comment_rate = max(0.0012, min(0.025, rng.gauss(eng_base * 0.14, 0.003)))

        comments_disabled = rng.random() < 0.02
        ratings_disabled = rng.random() < 0.015
        removed = rng.random() < 0.005

        likes = 0 if ratings_disabled else int(views * like_rate)
        dislikes = 0 if ratings_disabled else int(likes * dislike_rate)
        comments = 0 if comments_disabled else int(views * comment_rate)

        is_sponsored = rng.random() < (0.44 if cid in {28, 26, 2, 20, 27} else 0.24)
        sponsor_tag = " Includes paid partner disclosure and sponsor offer link." if is_sponsored else ""
        desc = (
            f"Deep dive into {topic} by {channel_name} ({cname}, {region}). "
            f"Featuring {sentiment_phrase}. "
            f"Timestamps: 00:00 Hook, 01:30 Core Insights, 06:45 Benchmark Results, 10:20 Takeaways.{sponsor_tag} "
            f"Business & licensing inquiries available via media kit. #{topic.replace(' ', '')} #{region}"
        )
        duration_sec = int(max(65, min(2800, rng.gauss(680 if cid not in {10, 23} else 290, 210))))
        vid = _make_video_id(rng, i)
        tags = _sample_tags(rng, cname, topic, region)

        record: Dict[str, object] = {
            "video_id": vid,
            "trending_date": trend_dt.strftime("%y.%d.%m"),
            "title": title,
            "channel_title": channel_name,
            "category_id": cid,
            "publish_time": pub_dt.strftime("%Y-%m-%dT%H:%M:%S.000Z"),
            "tags": tags,
            "views": views,
            "likes": likes,
            "dislikes": dislikes,
            "comment_count": comments,
            "thumbnail_link": f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg",
            "comments_disabled": str(comments_disabled),
            "ratings_disabled": str(ratings_disabled),
            "video_error_or_removed": str(removed),
            "description": desc,
            "region": region,
            "subscriber_estimate": int(subs * rng.uniform(0.92, 1.08)),
            "video_duration_sec": duration_sec,
            "thumbnail_style": thumb_style,
            "is_sponsored": str(is_sponsored),
        }
        rows.append(record)

        if len(base_video_pool) < 500:
            copy_rec = dict(record)
            copy_rec["trend_dt"] = trend_dt
            base_video_pool.append(copy_rec)

    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=EXTENDED_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)

    return output_path
