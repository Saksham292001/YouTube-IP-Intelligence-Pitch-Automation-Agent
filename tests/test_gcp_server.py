"""Unit & HTTP-protocol tests for Cloud Run handler (works without socket binding)."""

import io
import json
import unittest

from youtube_ip_agent.cloud.serverless_handler import CloudPitchHandler, resolve_safe_download
from youtube_ip_agent.config import AppConfig


class _DummySocket:
    def __init__(self, raw_request: bytes) -> None:
        self._rfile = io.BytesIO(raw_request)
        self._wfile = io.BytesIO()

    def makefile(self, mode: str, *args, **kwargs):
        return self._rfile if "r" in mode else self._wfile

    def sendall(self, data: bytes) -> None:
        self._wfile.write(data)

    def raw_response(self) -> bytes:
        return self._wfile.getvalue()


def _dispatch(raw_request: bytes) -> tuple[int, dict[str, str], bytes]:
    sock = _DummySocket(raw_request)
    CloudPitchHandler(sock, ("127.0.0.1", 50000), None)
    resp = sock.raw_response()
    head_bytes, body = resp.split(b"\r\n\r\n", 1)
    lines = head_bytes.decode("iso-8859-1").split("\r\n")
    status = int(lines[0].split(" ")[1])
    headers: dict[str, str] = {}
    for ln in lines[1:]:
        if ":" in ln:
            k, v = ln.split(":", 1)
            headers[k.strip().lower()] = v.strip()
    return status, headers, body


class TestCloudRunServer(unittest.TestCase):
    def test_health_endpoint(self) -> None:
        status, headers, body = _dispatch(b"GET /health HTTP/1.1\r\nHost: localhost\r\n\r\n")
        self.assertEqual(status, 200)
        self.assertIn("application/json", headers.get("content-type", ""))
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(data["mode"], "cloud-run-ready")
        self.assertIn("agency", data["personas"])

    def test_path_traversal_blocked(self) -> None:
        cfg = AppConfig()
        self.assertIsNone(resolve_safe_download(cfg.pitch_dir, "../config.py"))
        self.assertIsNone(resolve_safe_download(cfg.pitch_dir, "..\\..\\windows\\system32"))
        self.assertIsNone(resolve_safe_download(cfg.pitch_dir, "sub/file.docx"))
        status, _, _ = _dispatch(b"GET /download/..%2F..%2FREADME.md HTTP/1.1\r\nHost: localhost\r\n\r\n")
        self.assertEqual(status, 404)

    def test_post_generate_and_download(self) -> None:
        payload = json.dumps({
            "persona": "creator",
            "source": "dummy",
            "outputs": "docs,slides",
            "max_rows": 120,
        }).encode("utf-8")
        raw_req = (
            b"POST /generate HTTP/1.1\r\nHost: localhost\r\n"
            b"Content-Type: application/json\r\n"
            + f"Content-Length: {len(payload)}\r\n\r\n".encode("ascii")
            + payload
        )
        status, _, body = _dispatch(raw_req)
        self.assertEqual(status, 200)
        data = json.loads(body.decode("utf-8"))
        self.assertEqual(set(data["download_urls"].keys()), {"docx", "pptx"})

        pptx_url = data["download_urls"]["pptx"]
        d_status, d_headers, d_body = _dispatch(f"GET {pptx_url} HTTP/1.1\r\nHost: localhost\r\n\r\n".encode("ascii"))
        self.assertEqual(d_status, 200)
        self.assertIn("attachment;", d_headers.get("content-disposition", ""))
        self.assertGreater(len(d_body), 5000)

    def test_cloud_function_entrypoint(self) -> None:
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "deploy"))
        from main import youtube_ip_pitch_http

        class _FakeReq:
            args = {"persona": "creator", "source": "dummy", "outputs": "docs", "max_rows": "100"}
            headers = {}

            def get_json(self, silent=True):
                return None

        resp = youtube_ip_pitch_http(_FakeReq())
        self.assertEqual(resp["status"], "ok")
        self.assertEqual(set(resp["download_urls"].keys()), {"docx"})


if __name__ == "__main__":
    unittest.main()
