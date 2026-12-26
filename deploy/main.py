"""Google Cloud Functions (Functions Framework) HTTP entrypoint.

Supports both offline CSV/Dummy mode and live YouTube Data API v3 (key via
YOUTUBE_API_KEY env var or X-YouTube-API-Key header).
"""

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from youtube_ip_agent.cloud.serverless_handler import handle_pitch_request


def youtube_ip_pitch_http(request):
    """HTTP Cloud Function entrypoint supporting persona, source, region & outputs."""
    data = {}
    if request is not None:
        if hasattr(request, "get_json"):
            parsed = request.get_json(silent=True)
            if isinstance(parsed, dict):
                data.update(parsed)
        if hasattr(request, "args") and request.args:
            for k in ("persona", "source", "region", "outputs", "max_rows"):
                if k in request.args and k not in data:
                    data[k] = request.args.get(k)

    persona = str(data.get("persona", "agency"))
    source = str(data.get("source", "csv"))
    region = str(data.get("region", "US"))
    outputs = str(data.get("outputs", "all"))
    try:
        max_rows = max(50, min(int(data.get("max_rows", 1500)), 10_000))
    except (ValueError, TypeError):
        max_rows = 1500

    api_key = None
    if request is not None and hasattr(request, "headers") and request.headers:
        api_key = request.headers.get("X-YouTube-API-Key")
    if not api_key:
        api_key = os.environ.get("YOUTUBE_API_KEY")

    try:
        result = handle_pitch_request(
            persona=persona,
            source=source,
            api_key=api_key,
            region=region,
            outputs=outputs,
            max_rows=max_rows,
        )
    except (ValueError, RuntimeError) as exc:
        return ({"status": "error", "message": str(exc)}, 400)

    return {
        "status": "ok",
        "persona": persona,
        "source": source,
        "outputs": outputs,
        "elapsed_sec": result["elapsed_sec"],
        "deliverables": result["deliverables"],
        "download_urls": result["download_urls"],
    }
