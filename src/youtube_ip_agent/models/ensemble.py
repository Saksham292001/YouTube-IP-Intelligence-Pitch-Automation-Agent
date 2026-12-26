"""Unified AI/ML/DL Ensemble orchestrating NLP, 1D-CNN, 2D-CNN, KNN, and Multi-Task DNN."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Sequence

from youtube_ip_agent.config import AppConfig, PERSONA_PROFILES
from youtube_ip_agent.data.features import (
    FEATURE_NAMES,
    TIER_LABELS,
    EngineeredSample,
    train_test_split,
)
from youtube_ip_agent.models.cnn import Conv1DPerformanceNet, Conv2DThumbnailNet
from youtube_ip_agent.models.dnn import MultiTaskDNN
from youtube_ip_agent.models.knn import KNNIntelligenceModel
from youtube_ip_agent.models.metrics import regression_metrics
from youtube_ip_agent.models.nlp import NLPIntelligenceEngine


@dataclass
class IntelligenceSuiteResult:
    nlp_engine: NLPIntelligenceEngine
    cnn1d: Conv1DPerformanceNet
    cnn2d: Conv2DThumbnailNet
    knn: KNNIntelligenceModel
    dnn: MultiTaskDNN
    model_metrics: Dict[str, Dict[str, object]]
    feature_importance: List[Dict[str, object]]
    video_scores: List[Dict[str, object]]
    channel_leaderboard: List[Dict[str, object]]
    topic_summary: List[Dict[str, object]]
    test_count: int
    train_count: int


def run_intelligence_suite(
    samples: Sequence[EngineeredSample],
    config: AppConfig,
    persona_key: str = "agency",
) -> IntelligenceSuiteResult:
    """Train NLP, 1D-CNN, 2D-CNN, KNN, and DNN models and produce scored video & channel intelligence."""
    train_s, test_s = train_test_split(samples, train_ratio=config.train_ratio, seed=config.random_seed)

    # 1. NLP Suite (TF-IDF + Naive Bayes + Lexicon Brand Safety + Topic Modeling)
    nlp = NLPIntelligenceEngine(num_topics=config.nlp_topics, seed=config.random_seed)
    nlp.fit(train_s)
    nb_acc = nlp.evaluate_sentiment_nb(test_s)

    # 2. 1D-CNN on sequence engagement/hook signal
    cnn1d = Conv1DPerformanceNet(num_filters=4, kernel_size=3, seq_len=12, seed=config.random_seed)
    cnn1d.fit(train_s, epochs=max(16, config.cnn_epochs), lr=0.004, seed=config.random_seed)
    cnn1d_metrics = cnn1d.evaluate(test_s)

    # 3. 2D-CNN on 6x6 thumbnail visual proxy grid
    cnn2d = Conv2DThumbnailNet(num_filters=3, grid_size=6, seed=config.random_seed + 66)
    cnn2d.fit(train_s, epochs=max(14, config.cnn_epochs - 2), lr=0.004, seed=config.random_seed + 66)
    cnn2d_metrics = cnn2d.evaluate(test_s)

    # 4. KNN (weighted regression, tier classification, lookalike comps)
    knn = KNNIntelligenceModel(k=config.knn_k, metric="euclidean")
    knn.fit(train_s)
    knn_metrics = knn.evaluate(test_s)

    # 5. Multi-Task DNN (Adam optimizer: log_views + 4-class IP Tier, regularized for generalization)
    dnn = MultiTaskDNN(in_dim=len(FEATURE_NAMES), h1=24, h2=12, num_classes=4, l2_lambda=1e-3, seed=config.random_seed)
    dnn.fit(train_s, epochs=min(config.dnn_epochs, 25), lr=0.005, batch_size=64, seed=config.random_seed)
    dnn_metrics = dnn.evaluate(test_s)
    feat_imp = dnn.feature_importance(FEATURE_NAMES)

    # Blended Ensemble evaluation on held-out test set
    y_true_ens, y_pred_ens = [], []
    for s in test_s:
        p_dnn, _, _ = dnn.predict_one(s.tabular_norm)
        p_knn, _, _ = knn.predict_one(s.tabular_norm)
        p_cnn1d = cnn1d.predict_one(s.sequence_1d)
        blended = 0.45 * p_dnn + 0.40 * p_knn + 0.15 * p_cnn1d
        y_true_ens.append(s.target_log_views)
        y_pred_ens.append(blended)
    ens_metrics = regression_metrics(y_true_ens, y_pred_ens)
    ens_metrics["architecture"] = "Weighted Blend: 0.45*DNN + 0.40*KNN + 0.15*CNN-1D"

    model_metrics: Dict[str, Dict[str, object]] = {
        "NLP (TF-IDF + NB + Topics)": {
            "accuracy": nb_acc,
            "vocab_size": len(nlp.vocab),
            "topics": len(nlp.topic_labels),
            "top_terms": [t for t, _ in nlp.global_top_terms[:10]],
        },
        "1D-CNN (Sequence Net)": cnn1d_metrics,
        "2D-CNN (Thumbnail Net)": cnn2d_metrics,
        "KNN (Weighted k=7)": knn_metrics,
        "DNN (Multi-Task MLP)": dnn_metrics,
        "Ensemble (DNN+KNN+CNN1D)": ens_metrics,
    }

    # Score full dataset
    persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])
    video_scores: List[Dict[str, object]] = []
    topic_buckets: Dict[int, List[Dict[str, object]]] = defaultdict(list)

    for s in samples:
        nlp_out = nlp.analyze_sample(s)
        thumb_score = cnn2d.predict_score(s.thumbnail_grid_2d)
        pred_dnn_lv, pred_tier_cls, tier_probs = dnn.predict_one(s.tabular_norm)
        pred_knn_lv, pred_knn_cpm, _ = knn.predict_one(s.tabular_norm)
        pred_cnn1d_lv = cnn1d.predict_one(s.sequence_1d)
        blended_lv = 0.45 * pred_dnn_lv + 0.40 * pred_knn_lv + 0.15 * pred_cnn1d_lv
        pred_views = int(max(1000, math.expm1(min(blended_lv, 19.0))))

        # Normalize components to 0-100 for transparent executive IP Score
        reach_norm = max(0.0, min(100.0, ((blended_lv - 9.5) / 7.5) * 100.0))
        eng_norm = max(0.0, min(100.0, (s.target_engagement_rate / 0.085) * 100.0))
        sent_norm = (nlp_out.sentiment_score + 1.0) * 50.0
        base_ip = (
            0.26 * reach_norm
            + 0.20 * eng_norm
            + 0.16 * thumb_score
            + 0.14 * nlp_out.brand_safety_score
            + 0.12 * nlp_out.hook_score
            + 0.12 * sent_norm
        )
        # Persona tint adjustment
        if persona.key == "brand":
            ip_score = 0.72 * base_ip + 0.28 * nlp_out.brand_safety_score
        elif persona.key == "creator":
            ip_score = 0.70 * base_ip + 0.30 * (0.5 * thumb_score + 0.5 * nlp_out.hook_score)
        elif persona.key == "investor":
            rev_norm = min(100.0, math.log1p(s.estimated_revenue_usd) / 11.5 * 100.0)
            ip_score = 0.72 * base_ip + 0.28 * rev_norm
        else:
            ip_score = base_ip
        ip_score = round(max(10.0, min(99.5, ip_score)), 1)

        rec = {
            "video_id": s.record.video_id,
            "trending_date": s.record.trending_date,
            "title": s.record.title,
            "channel_title": s.record.channel_title,
            "category_id": s.record.category_id,
            "category_name": s.record.category_name,
            "region": s.record.region,
            "publish_hour": s.publish_hour,
            "views": s.record.views,
            "likes": s.record.likes,
            "dislikes": s.record.dislikes,
            "comment_count": s.record.comment_count,
            "engagement_rate_pct": round(s.target_engagement_rate * 100.0, 2),
            "like_ratio_pct": round(s.record.like_ratio * 100.0, 2),
            "subscriber_estimate": s.record.subscriber_estimate,
            "is_sponsored": s.record.is_sponsored,
            "thumbnail_style": s.record.thumbnail_style,
            "predicted_views": pred_views,
            "predicted_cpm_usd": round(0.55 * s.target_cpm_usd + 0.45 * pred_knn_cpm, 2),
            "estimated_revenue_usd": s.estimated_revenue_usd,
            "actual_tier": TIER_LABELS.get(s.target_tier, "Growth"),
            "predicted_tier": TIER_LABELS.get(pred_tier_cls, "Growth"),
            "tier_confidence": round(max(tier_probs) * 100.0, 1),
            "cnn_thumbnail_score": thumb_score,
            "nlp_sentiment_score": nlp_out.sentiment_score,
            "nlp_sentiment_label": nlp_out.sentiment_label,
            "brand_safety_score": nlp_out.brand_safety_score,
            "title_hook_score": nlp_out.hook_score,
            "topic_id": nlp_out.dominant_topic_id,
            "topic_label": nlp_out.dominant_topic_label,
            "top_keywords": ", ".join(nlp_out.top_keywords),
            "ip_score": ip_score,
        }
        video_scores.append(rec)
        topic_buckets[nlp_out.dominant_topic_id].append(rec)

    # Channel leaderboard with KNN lookalike comps
    ch_groups: Dict[str, List[Dict[str, object]]] = defaultdict(list)
    for row in video_scores:
        ch_groups[str(row["channel_title"])].append(row)

    channel_leaderboard: List[Dict[str, object]] = []
    for ch, grp in ch_groups.items():
        n = len(grp)
        total_v = sum(int(g["views"]) for g in grp)
        total_rev = sum(float(g["estimated_revenue_usd"]) for g in grp)
        comps = knn.find_lookalike_channels(ch, top_n=3)
        comp_names = ", ".join(str(c["channel_title"]) for c in comps) if comps else "N/A"
        cat_top = Counter(str(g["category_name"]) for g in grp).most_common(1)[0][0]
        reg_count = len({str(g["region"]) for g in grp})
        avg_ip = sum(float(g["ip_score"]) for g in grp) / n
        avg_eng = sum(float(g["engagement_rate_pct"]) for g in grp) / n
        avg_cpm = sum(float(g["predicted_cpm_usd"]) for g in grp) / n
        avg_safety = sum(float(g["brand_safety_score"]) for g in grp) / n
        avg_thumb = sum(float(g["cnn_thumbnail_score"]) for g in grp) / n
        avg_sent = sum(float(g["nlp_sentiment_score"]) for g in grp) / n
        tier_top = Counter(str(g["predicted_tier"]) for g in grp).most_common(1)[0][0]
        subs_avg = int(sum(int(g["subscriber_estimate"]) for g in grp) / n)
        channel_leaderboard.append(
            {
                "channel_title": ch,
                "category_name": cat_top,
                "video_count": n,
                "regions_reached": reg_count,
                "subscriber_estimate": subs_avg,
                "total_views": total_v,
                "avg_views": int(total_v / n),
                "avg_engagement_pct": round(avg_eng, 2),
                "avg_cpm_usd": round(avg_cpm, 2),
                "est_total_revenue_usd": round(total_rev, 2),
                "avg_brand_safety": round(avg_safety, 1),
                "avg_cnn_thumbnail": round(avg_thumb, 1),
                "avg_sentiment": round(avg_sent, 3),
                "ip_score": round(avg_ip, 1),
                "predicted_tier": tier_top,
                "lookalike_comps": comp_names,
            }
        )
    channel_leaderboard.sort(key=lambda r: float(r["ip_score"]), reverse=True)

    # Topic summary
    topic_summary: List[Dict[str, object]] = []
    for tid, label in nlp.topic_labels.items():
        grp = topic_buckets.get(tid, [])
        if not grp:
            continue
        topic_summary.append(
            {
                "topic_id": tid,
                "label": label,
                "keywords": ", ".join(nlp.topic_keywords.get(tid, [])),
                "video_count": len(grp),
                "avg_views": int(sum(int(g["views"]) for g in grp) / len(grp)),
                "avg_engagement_pct": round(sum(float(g["engagement_rate_pct"]) for g in grp) / len(grp), 2),
                "avg_ip_score": round(sum(float(g["ip_score"]) for g in grp) / len(grp), 1),
            }
        )
    topic_summary.sort(key=lambda r: int(r["video_count"]), reverse=True)

    return IntelligenceSuiteResult(
        nlp_engine=nlp,
        cnn1d=cnn1d,
        cnn2d=cnn2d,
        knn=knn,
        dnn=dnn,
        model_metrics=model_metrics,
        feature_importance=feat_imp,
        video_scores=video_scores,
        channel_leaderboard=channel_leaderboard,
        topic_summary=topic_summary,
        test_count=len(test_s),
        train_count=len(train_s),
    )
