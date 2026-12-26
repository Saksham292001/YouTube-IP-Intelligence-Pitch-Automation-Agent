"""Optional YouTube Data API v3 client (zero third-party dependencies).

Never hard-codes credentials. Activate only when the user explicitly supplies
`--source youtube-api` with `--api-key <KEY>` or the `YOUTUBE_API_KEY` env var.
For zero-API offline usage, keep the default `--source csv` mode.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Dict, List, Optional

from youtube_ip_agent.data.schema import EXTENDED_COLUMNS, VideoRecord, load_category_map, normalize_row

YOUTUBE_API_BASE = "https://www.googleapis.com/youtube/v3"


def _parse_iso_duration(duration: str) -> int:
    """Convert ISO-8601 YouTube duration (e.g. 'PT12M34S') into total seconds."""
    if not duration:
        return 600
    m = re.match(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$", duration.strip())
    if not m:
        return 600
    hrs = int(m.group(1) or 0)
    mins = int(m.group(2) or 0)
    secs = int(m.group(3) or 0)
    return max(15, hrs * 3600 + mins * 60 + secs)


def _fetch_json(url: str, timeout: int = 20) -> Dict[str, object]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:  # nosec B310 - official YouTube Data API v3 endpoint
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = ""
        try:
            body = json.loads(exc.read().decode("utf-8", errors="replace"))
            detail = body.get("error", {}).get("message", "")
        except Exception:
            pass
        raise RuntimeError(
            f"YouTube Data API v3 HTTP {exc.code}: {detail or exc.reason}. "
            "Check your API key/quota, or switch to offline mode with --source csv."
        ) from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(
            f"Could not reach YouTube Data API v3 ({exc.reason}). "
            "Verify internet access or switch to offline mode with --source csv."
        ) from exc


def fetch_youtube_api_videos(
    region: str = "US",
    max_results: int = 50,
    api_key: Optional[str] = None,
    save_csv_path: Optional[Path] = None,
    category_json_path: Optional[Path] = None,
) -> tuple[List[VideoRecord], Optional[Path]]:
    """Fetch live trending videos from YouTube Data API v3 and normalize into VideoRecord list."""
    key = (api_key or os.environ.get("YOUTUBE_API_KEY", "")).strip()
    if not key:
        raise ValueError(
            "YouTube API mode requires a key. Pass --api-key YOUR_KEY or set the YOUTUBE_API_KEY "
            "environment variable. For zero-API offline mode, use --source csv."
        )

    reg = region.strip().upper() or "US"
    limit = max(1, min(int(max_results), 200))
    category_map = load_category_map(category_json_path)

    raw_items: List[Dict[str, object]] = []
    page_token: Optional[str] = None
    while len(raw_items) < limit:
        batch_size = min(50, limit - len(raw_items))
        params = {
            "part": "snippet,statistics,contentDetails",
            "chart": "mostPopular",
            "regionCode": reg,
            "maxResults": str(batch_size),
            "key": key,
        }
        if page_token:
            params["pageToken"] = page_token
        url = f"{YOUTUBE_API_BASE}/videos?{urllib.parse.urlencode(params)}"
        payload = _fetch_json(url)
        items = list(payload.get("items", []))  # type: ignore[arg-type]
        if not items:
            break
        raw_items.extend(items)
        page_token = payload.get("nextPageToken")  # type: ignore[assignment]
        if not page_token:
            break

    # Fetch subscriber counts in batches of 50 channels
    channel_ids = sorted({
        str(item.get("snippet", {}).get("channelId", ""))  # type: ignore[union-attr]
        for item in raw_items
        if item.get("snippet", {}).get("channelId")  # type: ignore[union-attr]
    })
    sub_map: Dict[str, int] = {}
    for start in range(0, len(channel_ids), 50):
        chunk = channel_ids[start : start + 50]
        c_params = {"part": "statistics", "id": ",".join(chunk), "key": key}
        c_url = f"{YOUTUBE_API_BASE}/channels?{urllib.parse.urlencode(c_params)}"
        c_payload = _fetch_json(c_url)
        for ch in c_payload.get("items", []):  # type: ignore[arg-type]
            cid = str(ch.get("id", ""))
            subs = int(ch.get("statistics", {}).get("subscriberCount", 0) or 0)
            if cid:
                sub_map[cid] = subs

    today_tag = dt.datetime.now(dt.timezone.utc).strftime("%y.%d.%m")
    csv_rows: List[Dict[str, object]] = []
    records: List[VideoRecord] = []

    for item in raw_items[:limit]:
        snip = item.get("snippet", {}) or {}  # type: ignore[assignment]
        stats = item.get("statistics", {}) or {}  # type: ignore[assignment]
        details = item.get("contentDetails", {}) or {}  # type: ignore[assignment]

        vid = str(item.get("id", "unknown"))
        views = int(stats.get("viewCount", 0) or 0)
        likes = int(stats.get("likeCount", 0) or 0)
        comments = int(stats.get("commentCount", 0) or 0)
        # Public dislikes are hidden by YouTube API; keep 0 cleanly
        tags_list = snip.get("tags", []) or []
        tags_str = "|".join(f'"{t}"' for t in tags_list) if tags_list else "[none]"
        thumbs = snip.get("thumbnails", {}) or {}
        thumb_url = (
            thumbs.get("high", {}).get("url")
            or thumbs.get("medium", {}).get("url")
            or thumbs.get("default", {}).get("url")
            or f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg"
        )
        ch_id = str(snip.get("channelId", ""))
        subs = sub_map.get(ch_id, max(int(views * 0.42), 5000))
        duration_sec = _parse_iso_duration(str(details.get("duration", "")))
        desc = str(snip.get("description", ""))[:500]
        is_sponsored = any(kw in desc.lower() for kw in ("sponsored", "paid promotion", "partner link", "affiliate"))

        raw_row: Dict[str, object] = {
            "video_id": vid,
            "trending_date": today_tag,
            "title": str(snip.get("title", "Untitled")),
            "channel_title": str(snip.get("channelTitle", "Unknown")),
            "category_id": str(snip.get("categoryId", "24")),
            "publish_time": str(snip.get("publishedAt", dt.datetime.now(dt.timezone.utc).isoformat())),
            "tags": tags_str,
            "views": views,
            "likes": likes,
            "dislikes": 0,
            "comment_count": comments,
            "thumbnail_link": thumb_url,
            "comments_disabled": str("commentCount" not in stats),
            "ratings_disabled": str("likeCount" not in stats),
            "video_error_or_removed": "False",
            "description": desc,
            "region": reg,
            "subscriber_estimate": subs,
            "video_duration_sec": duration_sec,
            "thumbnail_style": "clean_editorial",
            "is_sponsored": str(is_sponsored),
        }
        csv_rows.append(raw_row)
        records.append(normalize_row(raw_row, category_map=category_map, default_region=reg, data_source=f"youtube_api_v3:{reg}"))

    written_path: Optional[Path] = None
    if save_csv_path is not None and csv_rows:
        save_csv_path.parent.mkdir(parents=True, exist_ok=True)
        with save_csv_path.open("w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=EXTENDED_COLUMNS)
            writer.writeheader()
            writer.writerows(csv_rows)
        written_path = save_csv_path

    return records, written_path
