"""Feature engineering for NLP, 1D/2D CNN, KNN, DNN, and IP Valuation."""

from __future__ import annotations

import datetime as dt
import hashlib
import math
import random
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from youtube_ip_agent.config import CATEGORY_BASE_CPM, REGION_METADATA
from youtube_ip_agent.data.schema import VideoRecord

# Compact thumbnail visual proxy profiles (color energy, saturation, face salience, contrast, text overlay, symmetry)
THUMBNAIL_STYLE_PRIORS: Dict[str, List[float]] = {
    "face_reaction_bright": [0.92, 0.85, 0.95, 0.88, 0.72, 0.65],
    "bold_contrast_tech": [0.68, 0.74, 0.35, 0.95, 0.82, 0.78],
    "neon_gaming": [0.76, 0.96, 0.45, 0.92, 0.78, 0.62],
    "cinematic_dark": [0.28, 0.52, 0.48, 0.82, 0.30, 0.84],
    "diagram_overlay": [0.62, 0.48, 0.15, 0.76, 0.94, 0.88],
    "clean_editorial": [0.70, 0.45, 0.42, 0.62, 0.55, 0.82],
    "minimal_product": [0.74, 0.32, 0.12, 0.58, 0.38, 0.90],
}

POWER_HOOK_WORDS = {
    "ultimate", "secret", "honest", "review", "guide", "roadmap", "explained",
    "viral", "challenge", "master", "breakdown", "complete", "pro", "first",
    "revolution", "revolutionary", "benchmark", "test", "truth", "new",
}

FEATURE_NAMES: List[str] = [
    "log_subscribers",
    "title_len_norm",
    "title_word_count_norm",
    "title_has_number",
    "title_has_punct_hook",
    "title_power_word_ratio",
    "tag_count_norm",
    "desc_len_norm",
    "publish_hour_sin",
    "publish_hour_cos",
    "is_prime_hour",
    "is_weekend",
    "duration_min_norm",
    "region_cpm_mult",
    "category_base_cpm_norm",
    "like_ratio",
    "engagement_rate_norm",
    "comment_to_like_ratio",
    "is_sponsored",
    "comments_disabled",
    "ratings_disabled",
    "thumb_energy",
    "thumb_contrast",
    "thumb_face_salience",
]


@dataclass
class EngineeredSample:
    """Model-ready feature bundle for a single YouTube video record."""

    record: VideoRecord
    text_corpus: str
    tabular_raw: List[float]
    tabular_norm: List[float]
    sequence_1d: List[float]         # length 12 engagement/velocity/hook signal for 1D-CNN
    thumbnail_grid_2d: List[List[float]]  # 6x6 visual descriptor grid for 2D-CNN
    target_log_views: float
    target_engagement_rate: float
    target_cpm_usd: float
    target_tier: int                 # 0=Emerging, 1=Growth, 2=Premium, 3=Blockbuster
    publish_hour: int
    publish_dow: int
    estimated_revenue_usd: float


def _parse_publish_dt(publish_time: str) -> dt.datetime:
    clean = publish_time.replace("Z", "+00:00")
    try:
        return dt.datetime.fromisoformat(clean)
    except ValueError:
        try:
            return dt.datetime.strptime(publish_time[:19], "%Y-%m-%dT%H:%M:%S")
        except ValueError:
            return dt.datetime(2026, 1, 15, 15, 0, 0)


def _deterministic_jitter(key: str, scale: float = 0.08) -> float:
    h = int(hashlib.md5(key.encode("utf-8"), usedforsecurity=False).hexdigest()[:8], 16)
    u = (h / 0xFFFFFFFF) * 2.0 - 1.0
    return u * scale


def _build_thumbnail_grid_2d(record: VideoRecord) -> List[List[float]]:
    """Build a 6x6 deterministic visual proxy tensor inspired by thumbnail composition features.

    Channels collapsed into salience intensity:
    - Upper band: headline / contrast edge density
    - Center: subject / face salience focal point
    - Lower/borders: background color energy & symmetry
    """
    prior = THUMBNAIL_STYLE_PRIORS.get(record.thumbnail_style, THUMBNAIL_STYLE_PRIORS["clean_editorial"])
    energy, sat, face, contrast, text_dens, sym = prior
    title_boost = min(len(record.title) / 80.0, 1.0) * 0.12
    grid: List[List[float]] = []
    for r in range(6):
        row_vals: List[float] = []
        for c in range(6):
            dist_center = math.sqrt((r - 2.5) ** 2 + (c - 2.5) ** 2) / 3.54
            base = energy * 0.35 + contrast * 0.25 + sat * 0.20
            if 1 <= r <= 4 and 1 <= c <= 4:
                base += face * (1.0 - dist_center * 0.7) * 0.35
            if r <= 1:
                base += (text_dens + title_boost) * 0.25
            if r in (0, 5) or c in (0, 5):
                base += sym * 0.12
            val = base + _deterministic_jitter(f"{record.video_id}:{r}:{c}", 0.07)
            row_vals.append(max(0.0, min(1.0, val)))
        grid.append(row_vals)
    return grid


def _build_sequence_1d(record: VideoRecord, pub_hour: int, title_hook: float) -> List[float]:
    """Construct a 12-step signal capturing publish momentum, title tokens, and engagement curve."""
    log_subs = min(math.log1p(record.subscriber_estimate) / 16.5, 1.0)
    tag_density = min(len(record.tag_list) / 10.0, 1.0)
    prime = 1.0 if 13 <= pub_hour <= 19 else 0.35
    like_r = record.like_ratio
    eng_r = min(record.engagement_rate / 0.12, 1.0)
    cmt_r = min((record.comment_count / max(record.likes, 1)) / 0.35, 1.0)
    dur_n = min((record.video_duration_sec / 60.0) / 30.0, 1.0)
    reg_m = float(REGION_METADATA.get(record.region, {}).get("cpm_mult", 1.0)) / 1.5
    spon = 1.0 if record.is_sponsored else 0.25
    desc_n = min(len(record.description) / 400.0, 1.0)
    title_n = min(len(record.title) / 85.0, 1.0)
    cat_m = CATEGORY_BASE_CPM.get(record.category_name, 14.0) / 30.0
    return [
        log_subs, title_n, title_hook, tag_density, prime, dur_n,
        eng_r, like_r, cmt_r, reg_m, spon, max(0.0, min(1.0, 0.5 * desc_n + 0.5 * cat_m)),
    ]


def estimate_cpm_usd(record: VideoRecord) -> float:
    """Estimate indicative sponsorship CPM (USD) from category, region, engagement, and safety."""
    base = CATEGORY_BASE_CPM.get(record.category_name, 14.0)
    reg_mult = float(REGION_METADATA.get(record.region, {}).get("cpm_mult", 1.0))
    eng_boost = 0.80 + min(record.engagement_rate / 0.06, 1.65) * 0.32
    safety_mult = 0.72 if record.like_ratio < 0.78 else (1.06 if record.like_ratio > 0.94 else 0.96)
    spon_mult = 1.08 if record.is_sponsored else 1.00
    return round(max(2.5, min(68.0, base * reg_mult * eng_boost * safety_mult * spon_mult)), 2)


def view_tier(views: int) -> int:
    """Bucket video views into 4 business IP tiers."""
    if views < 180_000:
        return 0  # Emerging
    if views < 650_000:
        return 1  # Growth
    if views < 2_000_000:
        return 2  # Premium
    return 3      # Blockbuster


TIER_LABELS: Dict[int, str] = {
    0: "Emerging",
    1: "Growth",
    2: "Premium",
    3: "Blockbuster",
}


def engineer_features(records: Sequence[VideoRecord]) -> Tuple[List[EngineeredSample], List[float], List[float]]:
    """Transform normalized VideoRecords into standardized samples; returns (samples, means, stds)."""
    samples: List[EngineeredSample] = []
    for rec in records:
        pub_dt = _parse_publish_dt(rec.publish_time)
        pub_hour = pub_dt.hour
        pub_dow = pub_dt.weekday()
        words = [w.strip(".,!?:;()[]{}\"'").lower() for w in rec.title.split() if w.strip()]
        n_words = max(len(words), 1)
        power_hits = sum(1 for w in words if w in POWER_HOOK_WORDS)
        has_num = 1.0 if any(ch.isdigit() for ch in rec.title) else 0.0
        has_punct = 1.0 if ("?" in rec.title or "!" in rec.title or "—" in rec.title or ":" in rec.title) else 0.0
        title_hook = min(1.0, 0.35 * has_num + 0.35 * has_punct + 0.60 * (power_hits / n_words))
        prior = THUMBNAIL_STYLE_PRIORS.get(rec.thumbnail_style, THUMBNAIL_STYLE_PRIORS["clean_editorial"])
        reg_mult = float(REGION_METADATA.get(rec.region, {}).get("cpm_mult", 1.0))
        cat_cpm = CATEGORY_BASE_CPM.get(rec.category_name, 14.0)
        cpm = estimate_cpm_usd(rec)
        est_rev = round((rec.views / 1000.0) * cpm * (0.28 if not rec.is_sponsored else 0.55), 2)

        raw = [
            math.log1p(max(rec.subscriber_estimate, 1)),
            min(len(rec.title) / 100.0, 1.5),
            min(n_words / 18.0, 1.5),
            has_num,
            has_punct,
            power_hits / n_words,
            min(len(rec.tag_list) / 12.0, 2.0),
            min(len(rec.description) / 500.0, 2.0),
            math.sin(2.0 * math.pi * pub_hour / 24.0),
            math.cos(2.0 * math.pi * pub_hour / 24.0),
            1.0 if 13 <= pub_hour <= 19 else 0.0,
            1.0 if pub_dow >= 5 else 0.0,
            min(rec.video_duration_sec / 60.0 / 30.0, 2.0),
            reg_mult,
            cat_cpm / 30.0,
            rec.like_ratio,
            min(rec.engagement_rate / 0.12, 2.0),
            min((rec.comment_count / max(rec.likes, 1)) / 0.40, 2.0),
            1.0 if rec.is_sponsored else 0.0,
            1.0 if rec.comments_disabled else 0.0,
            1.0 if rec.ratings_disabled else 0.0,
            prior[0],
            prior[3],
            prior[2],
        ]

        text_corpus = f"{rec.title} {rec.category_name} {' '.join(rec.tag_list)} {rec.description[:320]}"
        samples.append(
            EngineeredSample(
                record=rec,
                text_corpus=text_corpus,
                tabular_raw=raw,
                tabular_norm=list(raw),
                sequence_1d=_build_sequence_1d(rec, pub_hour, title_hook),
                thumbnail_grid_2d=_build_thumbnail_grid_2d(rec),
                target_log_views=math.log1p(rec.views),
                target_engagement_rate=rec.engagement_rate,
                target_cpm_usd=cpm,
                target_tier=view_tier(rec.views),
                publish_hour=pub_hour,
                publish_dow=pub_dow,
                estimated_revenue_usd=est_rev,
            )
        )

    n = max(len(samples), 1)
    dim = len(FEATURE_NAMES)
    means = [sum(s.tabular_raw[j] for s in samples) / n for j in range(dim)]
    stds = []
    for j in range(dim):
        var = sum((s.tabular_raw[j] - means[j]) ** 2 for s in samples) / n
        stds.append(math.sqrt(var) if var > 1e-8 else 1.0)

    for s in samples:
        s.tabular_norm = [(s.tabular_raw[j] - means[j]) / stds[j] for j in range(dim)]

    return samples, means, stds


def train_test_split(
    samples: Sequence[EngineeredSample],
    train_ratio: float = 0.80,
    seed: int = 42,
) -> Tuple[List[EngineeredSample], List[EngineeredSample]]:
    """Deterministic shuffled train/test split."""
    idxs = list(range(len(samples)))
    rng = random.Random(seed)
    rng.shuffle(idxs)
    cut = max(1, min(len(idxs) - 1, int(len(idxs) * train_ratio)))
    train = [samples[i] for i in idxs[:cut]]
    test = [samples[i] for i in idxs[cut:]]
    return train, test
