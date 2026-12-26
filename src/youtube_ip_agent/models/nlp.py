"""NLP Pipeline: TF-IDF, Naive Bayes + Lexicon Sentiment, Topic Discovery, Brand Safety & Narrative Gen."""

from __future__ import annotations

import math
import random
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Dict, List, Sequence, Tuple

from youtube_ip_agent.config import PERSONA_PROFILES
from youtube_ip_agent.data.features import EngineeredSample

STOPWORDS = {
    "the", "and", "for", "with", "that", "this", "from", "your", "have", "are",
    "was", "were", "will", "into", "about", "what", "when", "where", "which",
    "how", "why", "who", "you", "our", "out", "all", "can", "not", "but", "more",
    "than", "then", "also", "just", "like", "here", "there", "been", "they", "them",
    "their", "his", "her", "its", "one", "two", "three", "new", "video", "official",
    "channel", "timestamps", "hook", "core", "insights", "results", "takeaways",
    "business", "licensing", "inquiries", "available", "via", "media", "kit",
    "deep", "dive", "featuring", "none", "http", "https", "www", "com",
}

POSITIVE_LEXICON = {
    "inspiring", "brilliant", "outstanding", "helpful", "empowering", "loved",
    "amazing", "ultimate", "practical", "smart", "clean", "best", "master",
    "verified", "impact", "breakthrough", "innovation", "win", "wins", "success",
    "effortless", "sustainable", "heartwarming", "fascinating", "unforgettable",
    "pro", "guide", "tutorial", "solution", "solutions", "collaboration",
}

NEGATIVE_LEXICON = {
    "controversy", "disputed", "backlash", "rumor", "warning", "skepticism",
    "failed", "disaster", "harsh", "criticism", "scandal", "boycott", "crisis",
    "worst", "fake", "fraud", "wrong", "mistake", "mistakes", "broken", "hate",
    "toxic", "lawsuit", "crash", "danger", "risk", "threat", "threats",
}

RISK_TERMS = {
    "controversy", "scandal", "boycott", "backlash", "disputed", "disaster",
    "lawsuit", "fraud", "rumor", "crisis", "toxic", "harsh",
}


def tokenize(text: str) -> List[str]:
    """Lowercase alphanumeric tokenizer with stopword filtering."""
    tokens = re.findall(r"[a-zA-Z]{3,}", text.lower())
    return [t for t in tokens if t not in STOPWORDS]


@dataclass
class NLPVideoOutput:
    sentiment_score: float       # [-1, +1]
    sentiment_label: str         # Positive | Neutral | Caution
    brand_safety_score: float    # [0, 100]
    hook_score: float            # [0, 100]
    dominant_topic_id: int
    dominant_topic_label: str
    top_keywords: List[str]
    risk_flags: List[str]


class NLPIntelligenceEngine:
    """Full zero-dependency NLP suite combining TF-IDF, Naive Bayes, Lexicon Safety, and Topic Clustering."""

    def __init__(self, max_vocab: int = 350, num_topics: int = 6, seed: int = 42) -> None:
        self.max_vocab = max_vocab
        self.num_topics = num_topics
        self.seed = seed
        self.vocab: Dict[str, int] = {}
        self.inv_vocab: List[str] = []
        self.idf: List[float] = []
        self.nb_log_priors: Dict[str, float] = {}
        self.nb_word_probs: Dict[str, Dict[str, float]] = {}
        self.topic_keywords: Dict[int, List[str]] = {}
        self.topic_labels: Dict[int, str] = {}
        self.topic_centroids: List[Dict[int, float]] = []
        self.global_top_terms: List[Tuple[str, float]] = []
        self.nb_test_accuracy: float = 0.0

    def fit(self, train_samples: Sequence[EngineeredSample]) -> None:
        docs = [tokenize(s.text_corpus) for s in train_samples]
        n_docs = max(len(docs), 1)

        df_counts: Counter[str] = Counter()
        tf_totals: Counter[str] = Counter()
        for toks in docs:
            for t in set(toks):
                df_counts[t] += 1
            tf_totals.update(toks)

        # Keep informative terms present in at least 2 docs (or fallback)
        candidates = [(t, tf_totals[t]) for t, df in df_counts.items() if df >= 2 and df < n_docs * 0.85]
        if len(candidates) < 20:
            candidates = tf_totals.most_common(self.max_vocab)
        else:
            candidates.sort(key=lambda x: x[1], reverse=True)
            candidates = candidates[: self.max_vocab]

        self.inv_vocab = [t for t, _ in candidates]
        self.vocab = {t: idx for idx, t in enumerate(self.inv_vocab)}
        self.idf = [math.log((1.0 + n_docs) / (1.0 + df_counts[t])) + 1.0 for t in self.inv_vocab]

        # Build sparse TF-IDF vectors for topic discovery (K-Means spherical / NMF-style cosine clustering)
        tfidf_docs = [self._vectorize_tokens(toks) for toks in docs]
        term_tfidf_sum: Dict[str, float] = defaultdict(float)
        for vec in tfidf_docs:
            for idx, val in vec.items():
                term_tfidf_sum[self.inv_vocab[idx]] += val
        self.global_top_terms = sorted(term_tfidf_sum.items(), key=lambda x: x[1], reverse=True)[:25]

        self._fit_naive_bayes(train_samples, docs)
        self._fit_topics(tfidf_docs)

    def _vectorize_tokens(self, toks: Sequence[str]) -> Dict[int, float]:
        counts: Counter[int] = Counter()
        for t in toks:
            idx = self.vocab.get(t)
            if idx is not None:
                counts[idx] += 1
        if not counts:
            return {}
        vec: Dict[int, float] = {}
        norm_sq = 0.0
        for idx, c in counts.items():
            val = (1.0 + math.log(c)) * self.idf[idx]
            vec[idx] = val
            norm_sq += val * val
        norm = math.sqrt(norm_sq) or 1.0
        return {idx: v / norm for idx, v in vec.items()}

    def _weak_sentiment_label(self, sample: EngineeredSample) -> str:
        toks = tokenize(sample.text_corpus)
        pos = sum(1 for t in toks if t in POSITIVE_LEXICON)
        neg = sum(1 for t in toks if t in NEGATIVE_LEXICON)
        if neg >= 2 or sample.record.like_ratio < 0.84:
            return "Caution"
        if pos >= 2 and sample.record.like_ratio > 0.94:
            return "Positive"
        return "Neutral"

    def _fit_naive_bayes(self, samples: Sequence[EngineeredSample], docs: Sequence[Sequence[str]]) -> None:
        classes = ("Positive", "Neutral", "Caution")
        class_counts: Counter[str] = Counter()
        word_counts: Dict[str, Counter[str]] = {c: Counter() for c in classes}
        total_words: Counter[str] = Counter()

        for s, toks in zip(samples, docs):
            label = self._weak_sentiment_label(s)
            class_counts[label] += 1
            for t in toks:
                if t in self.vocab:
                    word_counts[label][t] += 1
                    total_words[label] += 1

        n_docs = max(len(samples), 1)
        v_size = max(len(self.vocab), 1)
        for c in classes:
            self.nb_log_priors[c] = math.log((class_counts[c] + 1.0) / (n_docs + len(classes)))
            denom = total_words[c] + v_size
            self.nb_word_probs[c] = {
                t: math.log((word_counts[c][t] + 1.0) / denom) for t in self.inv_vocab
            }

    def _cosine_sparse(self, a: Dict[int, float], b: Dict[int, float]) -> float:
        if len(a) > len(b):
            a, b = b, a
        return sum(v * b.get(k, 0.0) for k, v in a.items())

    def _fit_topics(self, tfidf_docs: Sequence[Dict[int, float]], n_iter: int = 12) -> None:
        non_empty = [d for d in tfidf_docs if d]
        if not non_empty:
            for k in range(self.num_topics):
                self.topic_centroids.append({})
                self.topic_keywords[k] = ["general"]
                self.topic_labels[k] = f"Topic {k + 1}"
            return

        rng = random.Random(self.seed)
        k_actual = min(self.num_topics, len(non_empty))
        centroids = [dict(d) for d in rng.sample(non_empty, k_actual)]

        assignments = [0] * len(non_empty)
        for _ in range(n_iter):
            changed = False
            clusters: List[List[Dict[int, float]]] = [[] for _ in range(k_actual)]
            for i, d in enumerate(non_empty):
                best_k = max(range(k_actual), key=lambda k: self._cosine_sparse(d, centroids[k]))
                if best_k != assignments[i]:
                    assignments[i] = best_k
                    changed = True
                clusters[best_k].append(d)

            for k in range(k_actual):
                if not clusters[k]:
                    continue
                acc: Dict[int, float] = defaultdict(float)
                for d in clusters[k]:
                    for idx, val in d.items():
                        acc[idx] += val
                norm = math.sqrt(sum(v * v for v in acc.values())) or 1.0
                centroids[k] = {idx: v / norm for idx, v in acc.items()}

            if not changed:
                break

        self.topic_centroids = centroids
        for k, c in enumerate(centroids):
            top = sorted(c.items(), key=lambda x: x[1], reverse=True)[:6]
            kws = [self.inv_vocab[idx] for idx, _ in top] if top else ["general"]
            self.topic_keywords[k] = kws
            lead = " / ".join(w.title() for w in kws[:2])
            self.topic_labels[k] = f"Pillar {k + 1}: {lead}"

    def predict_nb_label(self, toks: Sequence[str]) -> Tuple[str, Dict[str, float]]:
        scores: Dict[str, float] = {}
        for c, prior in self.nb_log_priors.items():
            s = prior
            wp = self.nb_word_probs[c]
            for t in toks:
                if t in wp:
                    s += wp[t]
            scores[c] = s
        max_s = max(scores.values())
        exp_s = {c: math.exp(v - max_s) for c, v in scores.items()}
        z = sum(exp_s.values()) or 1.0
        probs = {c: v / z for c, v in exp_s.items()}
        best = max(probs.items(), key=lambda x: x[1])[0]
        return best, probs

    def evaluate_sentiment_nb(self, test_samples: Sequence[EngineeredSample]) -> float:
        if not test_samples:
            return 0.0
        correct = 0
        for s in test_samples:
            toks = tokenize(s.text_corpus)
            pred, _ = self.predict_nb_label(toks)
            if pred == self._weak_sentiment_label(s):
                correct += 1
        self.nb_test_accuracy = round(correct / len(test_samples), 4)
        return self.nb_test_accuracy

    def analyze_sample(self, sample: EngineeredSample) -> NLPVideoOutput:
        toks = tokenize(sample.text_corpus)
        pos_hits = sum(1 for t in toks if t in POSITIVE_LEXICON)
        neg_hits = sum(1 for t in toks if t in NEGATIVE_LEXICON)
        risk_flags = sorted({t for t in toks if t in RISK_TERMS})

        nb_label, probs = self.predict_nb_label(toks)
        lex_score = (pos_hits - 1.4 * neg_hits) / max(math.sqrt(len(toks)), 1.0)
        nb_score = probs.get("Positive", 0.33) - probs.get("Caution", 0.33)
        ratio_adj = (sample.record.like_ratio - 0.88) * 2.5
        combined = max(-1.0, min(1.0, 0.45 * lex_score + 0.35 * nb_score + 0.20 * ratio_adj))

        if risk_flags or combined < -0.18 or nb_label == "Caution":
            sent_label = "Caution" if (risk_flags or combined < -0.10) else "Neutral"
        elif combined > 0.22:
            sent_label = "Positive"
        else:
            sent_label = "Neutral"

        # Brand safety score 0-100
        safety = 92.0 - len(risk_flags) * 14.0 - max(0.0, 0.88 - sample.record.like_ratio) * 90.0
        if sample.record.video_error_or_removed:
            safety -= 30.0
        if sample.record.comments_disabled:
            safety -= 8.0
        safety = round(max(15.0, min(100.0, safety)), 1)

        # Title hook score 0-100
        title = sample.record.title
        title_len_opt = 1.0 if 32 <= len(title) <= 72 else 0.72
        has_num = 1.0 if any(c.isdigit() for c in title) else 0.0
        has_punct = 1.0 if any(c in title for c in ("?", "!", ":", "—")) else 0.0
        hook = (40.0 * title_len_opt + 22.0 * has_num + 20.0 * has_punct + min(18.0, pos_hits * 6.0))
        hook = round(max(20.0, min(100.0, hook)), 1)

        # Topic assignment
        vec = self._vectorize_tokens(toks)
        if self.topic_centroids and vec:
            topic_id = max(range(len(self.topic_centroids)), key=lambda k: self._cosine_sparse(vec, self.topic_centroids[k]))
        else:
            topic_id = 0
        top_kw = [
            self.inv_vocab[idx]
            for idx, _ in sorted(vec.items(), key=lambda x: x[1], reverse=True)[:5]
        ] or ["youtube"]

        return NLPVideoOutput(
            sentiment_score=round(combined, 3),
            sentiment_label=sent_label,
            brand_safety_score=safety,
            hook_score=hook,
            dominant_topic_id=topic_id,
            dominant_topic_label=self.topic_labels.get(topic_id, "Pillar 1: General"),
            top_keywords=top_kw,
            risk_flags=risk_flags,
        )

    def similarity_search(self, query_text: str, samples: Sequence[EngineeredSample], top_k: int = 5) -> List[Tuple[EngineeredSample, float]]:
        q_vec = self._vectorize_tokens(tokenize(query_text))
        if not q_vec:
            return []
        scored: List[Tuple[EngineeredSample, float]] = []
        for s in samples:
            sim = self._cosine_sparse(q_vec, self._vectorize_tokens(tokenize(s.text_corpus)))
            scored.append((s, round(sim, 4)))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]

    def generate_pitch_narrative(
        self,
        persona_key: str,
        top_channels: Sequence[Dict[str, object]],
        summary_kpis: Dict[str, object],
        top_topics: Sequence[Dict[str, object]],
    ) -> Dict[str, str]:
        """Generate structured, data-grounded executive narrative copy for Docs & Slides (zero LLM API)."""
        persona = PERSONA_PROFILES.get(persona_key, PERSONA_PROFILES["agency"])
        lead_ch = top_channels[0]["channel_title"] if top_channels else "Top Creator IP"
        lead_cat = top_channels[0]["category_name"] if top_channels else "Science & Technology"
        lead_score = top_channels[0]["ip_score"] if top_channels else 85.0
        second_ch = top_channels[1]["channel_title"] if len(top_channels) > 1 else "Peer Creator IP"
        topic_str = ", ".join(str(t["label"]) for t in top_topics[:3]) if top_topics else "Core Content Pillars"

        headline = f"{persona.title} Brief: High-Impact YouTube IP & Pitch Plan"
        exec_summary = (
            f"Across {summary_kpis['total_videos']:,} analyzed trending videos spanning {summary_kpis['region_count']} regions "
            f"and {summary_kpis['channel_count']} creator IP properties ({summary_kpis['total_views_m']}M cumulative views), "
            f"{lead_ch} ({lead_cat}, IP Score {lead_score}/100) and {second_ch} stand out as top opportunities tailored for "
            f"{persona.audience}. Portfolio engagement averages {summary_kpis['avg_engagement_pct']}% with an estimated "
            f"sponsorship CPM of ${summary_kpis['avg_cpm_usd']:.2f} and {summary_kpis['brand_safe_pct']}% brand-safe inventory."
        )
        opportunity_thesis = (
            f"Audience demand clusters most strongly around {topic_str}. "
            f"With a focus on {persona.pitch_focus.lower()} Priority creator partners combine strong visual appeal, "
            f"positive audience sentiment, proven comparable benchmarks, and disciplined publishing windows "
            f"(13:00-19:00 UTC prime band)."
        )
        action_plan = (
            f"1) Anchor primary allocation on the top 5 ranked creator IP properties delivering the strongest "
            f"risk-adjusted reach and brand safety. "
            f"2) Expand campaign scale 2-3x with similar peer creators to protect CPM efficiency. "
            f"3) Apply headline-hook and thumbnail style guidance before creative lock. "
            f"4) Refresh this brief, media plan sheet, and pitch deck automatically whenever new analytics data arrives."
        )
        return {
            "headline": headline,
            "exec_summary": exec_summary,
            "opportunity_thesis": opportunity_thesis,
            "action_plan": action_plan,
        }
