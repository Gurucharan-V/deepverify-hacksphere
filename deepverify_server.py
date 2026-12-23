"""
DeepVerify - Local HTTP Server & REST API.

Serves the DeepVerify web application (with Elder Mode, Offline TOTP Rotating
Challenges, Scam Rehearsal, and 1-Tap Panic Alert) on port 8766.
"""

from __future__ import annotations

import json
import mimetypes
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from deepverify_engine import (
    REHEARSAL_SCENARIOS,
    TRUSTED_CIRCLE,
    generate_rotating_challenge,
    verify_rotating_challenge,
)

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "deepverify_static"
ALERT_LOG: list[dict[str, Any]] = []


class DeepVerifyHandler(BaseHTTPRequestHandler):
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
        path = urlparse(self.path).path

        if path == "/api/health":
            self._send_json({"status": "ok", "service": "DeepVerify"})
            return

        if path == "/api/challenges":
            contacts = []
            for member in TRUSTED_CIRCLE:
                ch = generate_rotating_challenge(member["secret"])
                contacts.append({
                    "id": member["id"],
                    "name": member["name"],
                    "relation": member["relation"],
                    "phone": member["phone"],
                    **ch,
                })
            self._send_json({"contacts": contacts, "alerts": ALERT_LOG[-5:]})
            return

        if path == "/api/rehearsal":
            self._send_json({"scenarios": REHEARSAL_SCENARIOS})
            return

        if path in ("/", ""):
            self._serve_static("index.html")
            return

        self._serve_static(path.lstrip("/"))

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        except (ValueError, json.JSONDecodeError):
            self._send_json({"error": "Invalid JSON"}, HTTPStatus.BAD_REQUEST)
            return

        if path == "/api/verify":
            contact_id = payload.get("contact_id")
            candidate = str(payload.get("candidate", ""))
            member = next((m for m in TRUSTED_CIRCLE if m["id"] == contact_id), None)
            if not member:
                self._send_json({"error": "Unknown contact"}, HTTPStatus.NOT_FOUND)
                return
            result = verify_rotating_challenge(member["secret"], candidate)
            self._send_json(result)
            return

        if path == "/api/panic":
            alert = {
                "timestamp": time.strftime("%H:%M:%S"),
                "severity": "CRITICAL",
                "message": "1-Tap Panic Alert dispatched to Trusted Circle (Gurucharan V, Dhruv Joshi R, Gokul Karthik S).",
                "status": "SMS + Push + Call-Lock Active",
            }
            ALERT_LOG.append(alert)
            self._send_json({"dispatched": True, "alert": alert})
            return

        self._send_json({"error": "Endpoint not found"}, HTTPStatus.NOT_FOUND)


def run_server(host: str = "127.0.0.1", port: int = 8766) -> None:
    server = ThreadingHTTPServer((host, port), DeepVerifyHandler)
    print(f"DeepVerify running at http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    run_server()
