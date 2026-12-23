"""
PulseGuard AI - Local HTTP Server & REST API.

Serves the interactive dashboard from ./static and exposes JSON endpoints for
model metrics, team cohort analytics, and real-time burnout risk inference.
"""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from ml_engine import BurnoutModel, DEFAULT_COHORT, FEATURE_KEYS

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

MODEL = BurnoutModel.train_default()


class PulseGuardHandler(BaseHTTPRequestHandler):
    """HTTP request handler for PulseGuard AI static assets and API routes."""

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _serve_static(self, rel_path: str) -> None:
        target = (STATIC_DIR / rel_path).resolve()
        if not str(target).startswith(str(STATIC_DIR.resolve())) or not target.is_file():
            self.send_error(HTTPStatus.NOT_FOUND, "File not found")
            return
        mime_type, _ = mimetypes.guess_type(str(target))
        content = target.read_bytes()
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", f"{mime_type or 'application/octet-stream'}; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/health":
            self._send_json({"status": "ok", "service": "PulseGuard AI"})
            return

        if path == "/api/model-metrics":
            self._send_json(MODEL.get_model_summary())
            return

        if path == "/api/cohort":
            enriched = []
            for member in DEFAULT_COHORT:
                prediction = MODEL.predict_and_explain(member)
                enriched.append({**member, **prediction})
            high_count = sum(1 for m in enriched if m["risk_tier"] == "High")
            mod_count = sum(1 for m in enriched if m["risk_tier"] == "Moderate")
            low_count = sum(1 for m in enriched if m["risk_tier"] == "Low")
            avg_risk = round(sum(m["risk_score"] for m in enriched) / len(enriched), 1)
            self._send_json({
                "members": enriched,
                "summary": {
                    "total_members": len(enriched),
                    "avg_risk_score": avg_risk,
                    "high_risk_count": high_count,
                    "moderate_risk_count": mod_count,
                    "low_risk_count": low_count,
                },
            })
            return

        if path == "/" or path == "":
            self._serve_static("index.html")
            return

        self._serve_static(path.lstrip("/"))

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/api/analyze":
            self._send_json({"error": "Endpoint not found"}, HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            payload = json.loads(raw.decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self._send_json({"error": "Invalid JSON body"}, HTTPStatus.BAD_REQUEST)
            return

        missing = [key for key in FEATURE_KEYS if key not in payload]
        if missing:
            self._send_json({"error": f"Missing fields: {', '.join(missing)}"}, HTTPStatus.BAD_REQUEST)
            return

        try:
            result = MODEL.predict_and_explain(payload)
        except (TypeError, ValueError):
            self._send_json({"error": "Feature values must be numeric"}, HTTPStatus.BAD_REQUEST)
            return

        self._send_json(result)


def run_server(host: str = "127.0.0.1", port: int = 8765) -> None:
    server = ThreadingHTTPServer((host, port), PulseGuardHandler)
    print(f"PulseGuard AI running at http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    run_server()
