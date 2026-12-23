"""Vercel Python Serverless Function entrypoint for DeepVerify API."""

from __future__ import annotations

import json
import sys
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from deepverify_engine import (  # noqa: E402
    REHEARSAL_SCENARIOS,
    TRUSTED_CIRCLE,
    generate_rotating_challenge,
    verify_rotating_challenge,
)

ALERT_LOG: list[dict[str, Any]] = []


class handler(BaseHTTPRequestHandler):  # noqa: N801
    """Vercel serverless HTTP handler for /api/* routes."""

    def _send_json(self, payload: Any, status: HTTPStatus = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _resolve_route(self) -> str:
        parsed = urlparse(self.path)
        route = parse_qs(parsed.query).get("route", [""])[0].strip("/")
        if route:
            return f"/api/{route}"
        return parsed.path

    def do_GET(self) -> None:  # noqa: N802
        path = self._resolve_route()

        if path == "/api/health":
            self._send_json({"status": "ok", "service": "DeepVerify", "runtime": "vercel"})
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

        self._send_json({"error": "Endpoint not found", "path": path}, HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:  # noqa: N802
        path = self._resolve_route()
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
            self._send_json(verify_rotating_challenge(member["secret"], candidate))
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

        self._send_json({"error": "Endpoint not found", "path": path}, HTTPStatus.NOT_FOUND)
