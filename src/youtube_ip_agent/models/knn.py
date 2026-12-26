"""Distance-weighted KNN Regressor, Classifier & Creator Lookalike Comps Engine."""

from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Dict, List, Sequence, Tuple

from youtube_ip_agent.data.features import EngineeredSample
from youtube_ip_agent.models.metrics import classification_metrics, regression_metrics


def _euclidean(a: Sequence[float], b: Sequence[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def _cosine_distance(a: Sequence[float], b: Sequence[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a)) or 1.0
    nb = math.sqrt(sum(y * y for y in b)) or 1.0
    return 1.0 - (dot / (na * nb))


class KNNIntelligenceModel:
    """Weighted KNN for view regression, IP tier classification, and lookalike creator comps."""

    def __init__(self, k: int = 7, metric: str = "euclidean") -> None:
        self.k = k
        self.metric = metric
        self._train_x: List[List[float]] = []
        self._train_log_views: List[float] = []
        self._train_cpm: List[float] = []
        self._train_tiers: List[int] = []
        self._channel_vectors: Dict[str, List[float]] = {}
        self._channel_meta: Dict[str, Dict[str, object]] = {}

    def _dist(self, a: Sequence[float], b: Sequence[float]) -> float:
        return _cosine_distance(a, b) if self.metric == "cosine" else _euclidean(a, b)

    def fit(self, samples: Sequence[EngineeredSample]) -> None:
        self._train_x = [s.tabular_norm for s in samples]
        self._train_log_views = [s.target_log_views for s in samples]
        self._train_cpm = [s.target_cpm_usd for s in samples]
        self._train_tiers = [s.target_tier for s in samples]

        # Build per-channel mean embedding for creator lookalike matching
        grouped: Dict[str, List[EngineeredSample]] = defaultdict(list)
        for s in samples:
            grouped[s.record.channel_title].append(s)

        self._channel_vectors = {}
        self._channel_meta = {}
        for ch, grp in grouped.items():
            dim = len(grp[0].tabular_norm)
            mean_vec = [sum(g.tabular_norm[j] for g in grp) / len(grp) for j in range(dim)]
            self._channel_vectors[ch] = mean_vec
            self._channel_meta[ch] = {
                "channel_title": ch,
                "category_name": Counter(g.record.category_name for g in grp).most_common(1)[0][0],
                "region": Counter(g.record.region for g in grp).most_common(1)[0][0],
                "avg_views": int(sum(g.record.views for g in grp) / len(grp)),
                "avg_engagement_pct": round(sum(g.target_engagement_rate for g in grp) / len(grp) * 100.0, 2),
                "avg_cpm_usd": round(sum(g.target_cpm_usd for g in grp) / len(grp), 2),
            }

    def predict_one(self, x: Sequence[float]) -> Tuple[float, float, int]:
        dists = [(self._dist(x, tx), i) for i, tx in enumerate(self._train_x)]
        dists.sort(key=lambda item: item[0])
        neighbors = dists[: min(self.k, len(dists))]
        weights = [1.0 / (d + 1e-4) for d, _ in neighbors]
        w_sum = sum(weights) or 1.0

        pred_log_views = sum(w * self._train_log_views[i] for w, (_, i) in zip(weights, neighbors)) / w_sum
        pred_cpm = sum(w * self._train_cpm[i] for w, (_, i) in zip(weights, neighbors)) / w_sum

        tier_votes: Dict[int, float] = defaultdict(float)
        for w, (_, i) in zip(weights, neighbors):
            tier_votes[self._train_tiers[i]] += w
        pred_tier = max(tier_votes.items(), key=lambda item: item[1])[0]
        return pred_log_views, pred_cpm, pred_tier

    def find_lookalike_channels(self, channel_title: str, top_n: int = 5) -> List[Dict[str, object]]:
        """Find closest comparable creator IP properties using normalized cosine similarity."""
        target = self._channel_vectors.get(channel_title)
        if target is None:
            return []
        sims: List[Tuple[float, str]] = []
        for other, vec in self._channel_vectors.items():
            if other == channel_title:
                continue
            sim = max(0.0, 1.0 - _cosine_distance(target, vec))
            sims.append((sim, other))
        sims.sort(key=lambda x: x[0], reverse=True)
        out: List[Dict[str, object]] = []
        for sim, other in sims[:top_n]:
            meta = dict(self._channel_meta[other])
            meta["similarity_score"] = round(sim * 100.0, 1)
            out.append(meta)
        return out

    def evaluate(self, test_samples: Sequence[EngineeredSample]) -> Dict[str, object]:
        y_true_v: List[float] = []
        y_pred_v: List[float] = []
        y_true_cpm: List[float] = []
        y_pred_cpm: List[float] = []
        y_true_t: List[int] = []
        y_pred_t: List[int] = []
        for s in test_samples:
            pv, pc, pt = self.predict_one(s.tabular_norm)
            y_true_v.append(s.target_log_views)
            y_pred_v.append(pv)
            y_true_cpm.append(s.target_cpm_usd)
            y_pred_cpm.append(pc)
            y_true_t.append(s.target_tier)
            y_pred_t.append(pt)
        reg_v = regression_metrics(y_true_v, y_pred_v)
        reg_cpm = regression_metrics(y_true_cpm, y_pred_cpm)
        cls = classification_metrics(y_true_t, y_pred_t, num_classes=4)
        return {
            **reg_v,
            "cpm_rmse": reg_cpm["rmse"],
            "cpm_r2": reg_cpm["r2"],
            "accuracy": cls["accuracy"],
            "macro_f1": cls["macro_f1"],
            "confusion_matrix": cls["confusion_matrix"],
            "k": self.k,
            "metric": self.metric,
        }
