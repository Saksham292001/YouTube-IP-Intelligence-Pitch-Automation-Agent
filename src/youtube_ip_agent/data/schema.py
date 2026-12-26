"""Canonical YouTube video schema compatible with Kaggle & GitHub open-source datasets."""

from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any, Dict, List, Optional

from youtube_ip_agent.config import YOUTUBE_CATEGORIES

CANONICAL_CSV_COLUMNS: List[str] = [
    "video_id",
    "trending_date",
    "title",
    "channel_title",
    "category_id",
    "publish_time",
    "tags",
    "views",
    "likes",
    "dislikes",
    "comment_count",
    "thumbnail_link",
    "comments_disabled",
    "ratings_disabled",
    "video_error_or_removed",
    "description",
]

EXTENDED_COLUMNS: List[str] = CANONICAL_CSV_COLUMNS + [
    "region",
    "subscriber_estimate",
    "video_duration_sec",
    "thumbnail_style",
    "is_sponsored",
]

# Column aliases across classic Kaggle (youtube-new) & modern Kaggle (youtube-trending-video-dataset)
COLUMN_ALIASES: Dict[str, str] = {
    "view_count": "views",
    "categoryId": "category_id",
    "publishedAt": "publish_time",
    "channelTitle": "channel_title",
    "commentCount": "comment_count",
    "thumbnail_url": "thumbnail_link",
    "thumbnail": "thumbnail_link",
    "comments_disabled": "comments_disabled",
    "ratings_disabled": "ratings_disabled",
}


def load_category_map(json_path: Optional[Path] = None) -> Dict[int, str]:
    """Load category ID -> title mapping from a YouTube *_category_id.json file."""
    mapping = dict(YOUTUBE_CATEGORIES)
    if json_path and json_path.exists():
        raw = json.loads(json_path.read_text(encoding="utf-8"))
        for item in raw.get("items", []):
            try:
                cid = int(item["id"])
                title = str(item["snippet"]["title"])
                mapping[cid] = title
            except (KeyError, ValueError, TypeError):
                continue
    return mapping


def _to_bool(val: Any) -> bool:
    if isinstance(val, bool):
        return val
    s = str(val).strip().lower()
    return s in {"true", "1", "yes", "t"}


def _to_int(val: Any, default: int = 0) -> int:
    try:
        return int(float(str(val).replace(",", "").strip()))
    except (ValueError, TypeError):
        return default


def _to_float(val: Any, default: float = 0.0) -> float:
    try:
        return float(str(val).replace(",", "").strip())
    except (ValueError, TypeError):
        return default


@dataclass
class VideoRecord:
    """Normalized representation of a single trending YouTube video snapshot."""

    video_id: str
    trending_date: str
    title: str
    channel_title: str
    category_id: int
    category_name: str
    publish_time: str
    tags: str
    views: int
    likes: int
    dislikes: int
    comment_count: int
    thumbnail_link: str
    comments_disabled: bool
    ratings_disabled: bool
    video_error_or_removed: bool
    description: str
    region: str = "US"
    subscriber_estimate: int = 0
    video_duration_sec: int = 600
    thumbnail_style: str = "clean_editorial"
    is_sponsored: bool = False
    data_source: str = "benchmark"

    @property
    def tag_list(self) -> List[str]:
        if not self.tags or self.tags.strip().lower() == "[none]":
            return []
        return [t.strip().strip('"') for t in self.tags.split("|") if t.strip().strip('"')]

    @property
    def engagement_rate(self) -> float:
        denom = max(self.views, 1)
        return (self.likes + self.comment_count) / denom

    @property
    def like_ratio(self) -> float:
        denom = self.likes + self.dislikes
        if denom <= 0:
            return 0.92 if self.likes > 0 else 0.50
        return self.likes / denom

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


def normalize_row(
    raw_row: Dict[str, Any],
    category_map: Dict[int, str],
    default_region: str = "US",
    data_source: str = "open_source_csv",
) -> VideoRecord:
    """Normalize a raw CSV row into a typed VideoRecord."""
    row: Dict[str, Any] = {}
    for k, v in raw_row.items():
        if k is None:
            continue
        key = k.strip()
        row[COLUMN_ALIASES.get(key, key)] = v

    cid = _to_int(row.get("category_id"), 24)
    cname = category_map.get(cid, "Entertainment")
    views = max(_to_int(row.get("views"), 0), 0)
    likes = max(_to_int(row.get("likes"), 0), 0)
    dislikes = max(_to_int(row.get("dislikes"), 0), 0)
    comments = max(_to_int(row.get("comment_count"), 0), 0)

    # Infer subscriber proxy when absent in classic Kaggle CSVs
    sub_est = _to_int(row.get("subscriber_estimate"), 0)
    if sub_est <= 0:
        sub_est = max(int(views * 0.42), 5000)

    duration = _to_int(row.get("video_duration_sec"), 0)
    if duration <= 0:
        duration = 600

    video_id = str(row.get("video_id", "unknown")).strip() or "unknown"
    thumb = str(row.get("thumbnail_link", "")).strip() or f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg"

    return VideoRecord(
        video_id=video_id,
        trending_date=str(row.get("trending_date", "26.15.01")).strip(),
        title=str(row.get("title", "Untitled Video")).strip(),
        channel_title=str(row.get("channel_title", "Unknown Channel")).strip(),
        category_id=cid,
        category_name=cname,
        publish_time=str(row.get("publish_time", "2026-01-14T14:00:00.000Z")).strip(),
        tags=str(row.get("tags", "[none]")).strip(),
        views=views,
        likes=likes,
        dislikes=dislikes,
        comment_count=comments,
        thumbnail_link=thumb,
        comments_disabled=_to_bool(row.get("comments_disabled", False)),
        ratings_disabled=_to_bool(row.get("ratings_disabled", False)),
        video_error_or_removed=_to_bool(row.get("video_error_or_removed", False)),
        description=str(row.get("description", "")).strip(),
        region=str(row.get("region", default_region)).strip().upper() or default_region,
        subscriber_estimate=sub_est,
        video_duration_sec=duration,
        thumbnail_style=str(row.get("thumbnail_style", "clean_editorial")).strip() or "clean_editorial",
        is_sponsored=_to_bool(row.get("is_sponsored", False)),
        data_source=data_source,
    )
