"""Cloud Run / Cloud Functions compatible HTTP server & handler.

Supports both zero-API offline mode (Local CSV / Dummy CSV) and optional live
YouTube Data API v3 (key passed via YOUTUBE_API_KEY env var or X-YouTube-API-Key
header — never required in URL query strings).
"""

from __future__ import annotations

import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Dict, Optional
from urllib.parse import parse_qs, unquote, urlparse

from youtube_ip_agent.config import AppConfig, PERSONA_PROFILES
from youtube_ip_agent.pipeline import run_full_pipeline
from youtube_ip_agent.studio import analyze_video_idea, calculate_sponsor_rate

MIME_TYPES: Dict[str, str] = {
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
    ".html": "text/html; charset=utf-8",
    ".json": "application/json",
    ".csv": "text/csv; charset=utf-8",
    ".png": "image/png",
}


def handle_pitch_request(
    persona: str = "agency",
    source: str = "csv",
    api_key: Optional[str] = None,
    region: str = "US",
    outputs: str = "all",
    max_rows: int = 1200,
) -> dict:
    """Stateless handler returning generated pitch deliverable paths, URLs & metrics."""
    if persona not in PERSONA_PROFILES:
        persona = "agency"
    resolved_key = (api_key or os.environ.get("YOUTUBE_API_KEY") or "").strip() or None
    cfg = AppConfig()
    res = run_full_pipeline(
        config=cfg,
        persona_key=persona,
        source=source,
        api_key=resolved_key,
        region=region,
        max_rows=max_rows,
        outputs=outputs,
    )
    download_urls = {
        kind: f"/download/{Path(path).name}"
        for kind, path in res.get("deliverables", {}).items()  # type: ignore[union-attr]
    }
    res["download_urls"] = download_urls
    return res


def resolve_safe_download(pitch_dir: Path, requested_name: str) -> Optional[Path]:
    """Resolve a download filename safely inside pitch_dir (blocks path traversal)."""
    name = unquote(requested_name).strip()
    if not name or "/" in name or "\\" in name or ".." in name:
        return None
    candidate = (pitch_dir / name).resolve()
    base = pitch_dir.resolve()
    if base not in candidate.parents or not candidate.is_file():
        return None
    if candidate.suffix.lower() not in MIME_TYPES:
        return None
    return candidate


class CloudPitchHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:  # noqa: A002
        # Clean single-line stdout logging for Cloud Run / container logs
        print(f"[HTTP] {self.address_string()} - {format % args}", flush=True)

    def _send_json(self, code: int, payload: dict) -> None:
        raw = json.dumps(payload, indent=2).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _send_file(self, file_path: Path, as_attachment: bool = True) -> None:
        data = file_path.read_bytes()
        ctype = MIME_TYPES.get(file_path.suffix.lower(), "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        if as_attachment:
            self.send_header("Content-Disposition", f'attachment; filename="{file_path.name}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _read_json_body(self) -> Dict[str, object]:
        length = int(self.headers.get("Content-Length", "0") or 0)
        if length <= 0 or length > 1_000_000:
            return {}
        raw = self.rfile.read(length)
        try:
            obj = json.loads(raw.decode("utf-8"))
            return obj if isinstance(obj, dict) else {}
        except (ValueError, UnicodeDecodeError):
            return {}

    def _run_generate(self, params: Dict[str, object]) -> None:
        persona = str(params.get("persona", "agency"))
        source = str(params.get("source", "csv"))
        region = str(params.get("region", "US"))
        outputs = str(params.get("outputs", "all"))
        rows_raw = params.get("max_rows", 1200)
        try:
            rows = max(50, min(int(rows_raw), 10_000))  # type: ignore[arg-type]
        except (ValueError, TypeError):
            rows = 1200
        # Prefer header / env var so API keys never appear in request URL logs
        api_key = (
            self.headers.get("X-YouTube-API-Key")
            or (str(params.get("api_key")) if params.get("api_key") else None)
            or os.environ.get("YOUTUBE_API_KEY")
        )
        try:
            result = handle_pitch_request(
                persona=persona,
                source=source,
                api_key=api_key,
                region=region,
                outputs=outputs,
                max_rows=rows,
            )
        except (ValueError, RuntimeError) as exc:
            self._send_json(400, {"status": "error", "message": str(exc)})
            return

        self._send_json(
            200,
            {
                "status": "generated",
                "persona": persona,
                "source": source,
                "outputs": outputs,
                "elapsed_sec": result["elapsed_sec"],
                "deliverables": result["deliverables"],
                "download_urls": result["download_urls"],
            },
        )

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/generate":
            body = self._read_json_body()
            self._run_generate(body)
            return
        self._send_json(404, {"status": "error", "message": f"Unknown POST route: {parsed.path}"})

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        cfg = AppConfig()

        if parsed.path == "/health":
            self._send_json(
                200,
                {
                    "status": "ok",
                    "mode": "cloud-run-ready",
                    "youtube_api_configured": bool(os.environ.get("YOUTUBE_API_KEY")),
                    "personas": list(PERSONA_PROFILES.keys()),
                    "endpoints": ["/health", "/generate (GET/POST)", "/download/<filename>", "/analyze-idea", "/rate-card", "/"],
                },
            )
            return

        if parsed.path.startswith("/download/"):
            req_name = parsed.path[len("/download/") :]
            target = resolve_safe_download(cfg.pitch_dir, req_name)
            if target is None:
                self._send_json(404, {"status": "error", "message": "File not found or disallowed."})
                return
            self._send_file(target, as_attachment=True)
            return

        if parsed.path == "/generate":
            qs = parse_qs(parsed.query)
            params = {k: v[0] for k, v in qs.items() if v}
            self._run_generate(params)
            return

        if parsed.path == "/analyze-idea":
            qs = parse_qs(parsed.query)
            res = analyze_video_idea(
                title=qs.get("title", ["Top 5 Free AI Tools in 2026"])[0],
                description=qs.get("description", [""])[0],
                tags=qs.get("tags", [""])[0],
                category=qs.get("category", ["Education"])[0],
                region=qs.get("region", ["US"])[0],
                subscribers=int(qs.get("subs", ["50000"])[0]),
                channel_name=qs.get("channel", ["Your Channel"])[0],
                brand_name=qs.get("brand", ["Brand Partner"])[0],
            )
            self._send_json(200, res)
            return

        if parsed.path == "/rate-card":
            qs = parse_qs(parsed.query)
            res = calculate_sponsor_rate(
                expected_views=int(qs.get("views", ["50000"])[0]),
                category=qs.get("category", ["Science & Technology"])[0],
                region=qs.get("region", ["US"])[0],
                engagement_pct=float(qs.get("engagement", ["5.0"])[0]),
                deal_type=qs.get("deal_type", ["midroll_60s"])[0],
                usage_rights=qs.get("rights", ["organic_only"])[0],
            )
            self._send_json(200, res)
            return

        # Serve interactive Pitch Studio dashboard
        dash = cfg.pitch_dir / "executive_dashboard.html"
        if dash.exists():
            self._send_file(dash, as_attachment=False)
        else:
            self._send_json(
                200,
                {
                    "message": "YouTube IP Intelligence Agent is running. Call /generate to build the dashboard and pitch pack.",
                    "endpoints": ["/health", "/generate", "/download/<filename>", "/analyze-idea", "/rate-card"],
                },
            )


# Backwards-compatible alias
LocalPitchHandler = CloudPitchHandler


def run_local_server(port: Optional[int] = None, host: Optional[str] = None) -> None:
    bind_host = host or os.environ.get("HOST", "0.0.0.0")
    bind_port = int(port if port is not None else os.environ.get("PORT", "8080"))
    server = ThreadingHTTPServer((bind_host, bind_port), CloudPitchHandler)
    print(f"Serving YouTube IP Intelligence Agent on http://{bind_host}:{bind_port} (Ctrl+C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        server.server_close()
