"""Everyday personal utilities: Title/Idea Analyzer, Sponsor Rate Calculator & Pitch Email Generator.

Zero APIs, instant execution (<10 ms) — turns the YouTube IP Intelligence Agent into
a genuinely useful everyday tool for creators, students, freelancers, small businesses,
marketers, and agencies alike.
"""

from __future__ import annotations

import math
from typing import Dict, List, Optional

from youtube_ip_agent.config import CATEGORY_BASE_CPM, REGION_METADATA, YOUTUBE_CATEGORIES
from youtube_ip_agent.data.features import POWER_HOOK_WORDS, THUMBNAIL_STYLE_PRIORS
from youtube_ip_agent.models.nlp import NEGATIVE_LEXICON, POSITIVE_LEXICON, RISK_TERMS, tokenize

# Indicative local FX rates per 1 USD (offline reference approximations)
FX_PER_USD: Dict[str, float] = {
    "USD": 1.0,
    "GBP": 0.79,
    "CAD": 1.38,
    "EUR": 0.92,
    "INR": 84.5,
    "JPY": 152.0,
    "KRW": 1380.0,
    "BRL": 5.8,
    "MXN": 20.1,
}

INTEGRATION_MULTIPLIERS: Dict[str, float] = {
    "mention_15s": 0.65,
    "midroll_60s": 1.00,
    "dedicated_video": 2.35,
    "shorts_integration": 0.50,
    "series_bundle_3x": 2.60,
}

USAGE_RIGHTS_MULTIPLIERS: Dict[str, float] = {
    "organic_only": 1.00,
    "whitelisting_30d": 1.25,
    "paid_ads_90d": 1.60,
    "full_exclusivity_6m": 2.00,
}


def _resolve_category(category: str) -> str:
    cat_low = category.strip().lower()
    for cname in YOUTUBE_CATEGORIES.values():
        if cname.lower() == cat_low or cat_low in cname.lower():
            return cname
    return "Education"


def _format_local_window(region_code: str) -> str:
    offset = float(REGION_METADATA.get(region_code, {}).get("timezone_offset", 0))
    # Prime UTC window is 13:00 - 19:00 UTC
    start_local = (13.0 + offset) % 24.0
    end_local = (19.0 + offset) % 24.0

    def _fmt(h: float) -> str:
        hh = int(h)
        mm = int(round((h - hh) * 60))
        if mm == 60:
            hh = (hh + 1) % 24
            mm = 0
        return f"{hh:02d}:{mm:02d}"

    return f"{_fmt(start_local)}–{_fmt(end_local)} local time (13:00–19:00 UTC)"


def calculate_sponsor_rate(
    expected_views: int,
    category: str = "Science & Technology",
    region: str = "US",
    engagement_pct: float = 5.0,
    deal_type: str = "midroll_60s",
    usage_rights: str = "organic_only",
) -> Dict[str, object]:
    """Compute fair sponsorship pricing (Low / Target / Stretch) in USD and local currency."""
    cat_name = _resolve_category(category)
    reg = region.strip().upper()
    if reg not in REGION_METADATA:
        reg = "US"

    base_cpm = CATEGORY_BASE_CPM.get(cat_name, 14.0)
    reg_mult = float(REGION_METADATA[reg]["cpm_mult"])
    eng_mult = max(0.75, min(1.55, 0.80 + (engagement_pct / 5.0) * 0.25))
    int_mult = INTEGRATION_MULTIPLIERS.get(deal_type, 1.0)
    rights_mult = USAGE_RIGHTS_MULTIPLIERS.get(usage_rights, 1.0)

    effective_cpm = base_cpm * reg_mult * eng_mult
    views = max(500, int(expected_views))
    target_usd = (views / 1000.0) * effective_cpm * int_mult * rights_mult
    low_usd = round(target_usd * 0.80, 2)
    mid_usd = round(target_usd, 2)
    stretch_usd = round(target_usd * 1.30, 2)

    currency = str(REGION_METADATA[reg]["currency"])
    fx = FX_PER_USD.get(currency, 1.0)

    negotiation_note = (
        f"Based on {views:,} expected views in {cat_name} ({reg}) at {engagement_pct:.1f}% engagement, "
        f"the fair market rate for a '{deal_type}' ({usage_rights}) integration is "
        f"${mid_usd:,.2f} USD (~{currency} {mid_usd * fx:,.0f}), with an opening anchor at ${stretch_usd:,.2f} USD."
    )

    return {
        "category": cat_name,
        "region": reg,
        "currency": currency,
        "effective_cpm_usd": round(effective_cpm, 2),
        "deal_type": deal_type,
        "usage_rights": usage_rights,
        "expected_views": views,
        "rate_low_usd": low_usd,
        "rate_fair_usd": mid_usd,
        "rate_stretch_usd": stretch_usd,
        "rate_fair_local": round(mid_usd * fx, 0),
        "negotiation_script": negotiation_note,
    }


def analyze_video_idea(
    title: str,
    description: str = "",
    tags: str = "",
    category: str = "Education",
    region: str = "US",
    subscribers: int = 50_000,
    thumbnail_style: str = "bold_contrast_tech",
    channel_name: str = "Your Channel",
    brand_name: str = "Brand Partner",
) -> Dict[str, object]:
    """Instant zero-API analysis of any YouTube video idea + ready-to-send pitch email."""
    clean_title = title.strip() or "Untitled Video Idea"
    cat_name = _resolve_category(category)
    reg = region.strip().upper()
    if reg not in REGION_METADATA:
        reg = "US"

    corpus = f"{clean_title} {description} {tags.replace('|', ' ')}"
    toks = tokenize(corpus)
    title_words = [w.strip(".,!?:;()[]{}\"'").lower() for w in clean_title.split() if w.strip()]

    pos_hits = sum(1 for t in toks if t in POSITIVE_LEXICON)
    neg_hits = sum(1 for t in toks if t in NEGATIVE_LEXICON)
    risk_flags = sorted({t for t in toks if t in RISK_TERMS})
    power_hits = [w for w in title_words if w in POWER_HOOK_WORDS]

    has_num = any(ch.isdigit() for ch in clean_title)
    has_punct = any(ch in clean_title for ch in ("?", "!", ":", "—", "-"))
    len_score = 1.0 if 35 <= len(clean_title) <= 68 else (0.80 if 20 <= len(clean_title) <= 85 else 0.55)

    hook_score = round(
        max(
            20.0,
            min(
                100.0,
                38.0 * len_score
                + (18.0 if has_num else 0.0)
                + (16.0 if has_punct else 0.0)
                + min(18.0, len(power_hits) * 9.0)
                + min(10.0, pos_hits * 4.0),
            ),
        ),
        1,
    )

    raw_sent = (pos_hits - 1.4 * neg_hits) / max(math.sqrt(len(toks)), 1.0)
    sent_score = round(max(-1.0, min(1.0, raw_sent)), 3)
    sent_label = "Caution" if (risk_flags or sent_score < -0.15) else ("Positive" if sent_score > 0.15 else "Neutral")

    safety_score = round(max(15.0, min(100.0, 95.0 - len(risk_flags) * 16.0 - neg_hits * 5.0)), 1)

    thumb_prior = THUMBNAIL_STYLE_PRIORS.get(thumbnail_style, THUMBNAIL_STYLE_PRIORS["clean_editorial"])
    thumb_visual_score = round(
        max(45.0, min(99.0, 50.0 + (thumb_prior[0] * 14 + thumb_prior[2] * 18 + thumb_prior[3] * 16))),
        1,
    )

    # Heuristic projected view range grounded in subscriber base, hook & thumbnail priors
    est_views = int(max(1_000, subscribers * 0.24 * (0.75 + hook_score / 180.0) * (0.80 + thumb_visual_score / 220.0)))
    rate_card = calculate_sponsor_rate(
        expected_views=est_views,
        category=cat_name,
        region=reg,
        engagement_pct=5.2,
        deal_type="midroll_60s",
    )

    tips: List[str] = []
    if len(clean_title) < 35:
        tips.append("Title is short — add a clear benefit or outcome (target 40–65 characters).")
    elif len(clean_title) > 70:
        tips.append("Title may truncate on mobile — trim fluff and keep the core hook in the first 55 chars.")
    if not has_num:
        tips.append("Adding a concrete number (e.g., '5 Steps', '10 Min', '2026') boosts click curiosity.")
    if not has_punct:
        tips.append("Use contrast punctuation (':', '—', or '?') to sharpen the curiosity gap.")
    if not power_hits:
        tips.append("Include a high-intent hook word like 'Guide', 'Breakdown', 'Tested', or 'Explained'.")
    if risk_flags:
        tips.append(f"Brand-safety notice: consider reframing flagged terms ({', '.join(risk_flags)}).")
    if not tips:
        tips.append("Strong headline structure! Pair with a high-contrast thumbnail containing 2–4 focal words.")

    # Suggested SEO tags
    kw_pool = [t for t in dict.fromkeys(toks) if len(t) >= 4][:6]
    suggested_tags = list(dict.fromkeys([
        cat_name.lower(),
        f"{reg.lower()} youtube",
        *kw_pool,
        "2026 guide",
    ]))[:8]

    # Ready-to-send outreach pitch email
    pitch_email = (
        f"Subject: Partnership Idea — {channel_name} x {brand_name} ({clean_title[:48]})\n\n"
        f"Hi {brand_name} Team,\n\n"
        f"I'm reaching out from {channel_name} ({subscribers:,} subscribers in {cat_name}, {reg}). "
        f"We're producing an upcoming feature titled \"{clean_title}\", designed for high-intent viewers "
        f"and projected to reach ~{est_views:,} views (Brand-Safety Score: {safety_score}/100, Title Hook: {hook_score}/100).\n\n"
        f"Proposed placement: 60-second mid-roll integration + pinned description CTA + comment link.\n"
        f"Indicative investment: ${rate_card['rate_fair_usd']:,.2f} USD "
        f"(~{rate_card['currency']} {rate_card['rate_fair_local']:,.0f}, CPM ${rate_card['effective_cpm_usd']:.2f}).\n\n"
        f"Happy to share the full one-pager brief, media plan sheet, and pitch slides generated for your team. "
        f"Would a quick 10-minute chat this week work?\n\n"
        f"Best regards,\n{channel_name}"
    )

    return {
        "title": clean_title,
        "category": cat_name,
        "region": reg,
        "thumbnail_style": thumbnail_style,
        "hook_score": hook_score,
        "sentiment_score": sent_score,
        "sentiment_label": sent_label,
        "brand_safety_score": safety_score,
        "risk_flags": risk_flags,
        "thumbnail_score": thumb_visual_score,
        "projected_views": est_views,
        "best_upload_window": _format_local_window(reg),
        "suggested_tags": suggested_tags,
        "optimization_tips": tips,
        "rate_card": rate_card,
        "pitch_email": pitch_email,
    }
