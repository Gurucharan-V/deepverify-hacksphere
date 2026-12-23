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
    ELDER_RANDOM_WORDS,
    RED_FLAG_CATALOG,
    REHEARSAL_SCENARIOS,
    TRUSTED_CIRCLE,
    evaluate_red_flags,
    evaluate_upi_id,
    generate_rotating_challenge,
    verify_rotating_challenge,
)

ALERT_LOG: list[dict[str, Any]] = []
DRILL_STATS: dict[str, Any] = {"completed": 2, "passed": 2, "next_level": "Level 3 (Advanced)"}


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
        parsed = urlparse(self.path)
        path = self._resolve_route()
        query = parse_qs(parsed.query)

        if path == "/api/health":
            self._send_json({"status": "ok", "service": "DeepVerify", "runtime": "vercel"})
            return

        if path == "/api/challenges":
            elder_word = query.get("word", [""])[0]
            contacts = []
            for member in TRUSTED_CIRCLE:
                ch = generate_rotating_challenge(member["secret"], elder_word=elder_word)
                contacts.append({
                    "id": member["id"],
                    "name": member["name"],
                    "relation": member["relation"],
                    "phone": member["phone"],
                    "status": member["status"],
                    **ch,
                })
            self._send_json({
                "contacts": contacts,
                "elder_words": ELDER_RANDOM_WORDS,
                "red_flags": RED_FLAG_CATALOG,
                "alerts": ALERT_LOG[-5:],
            })
            return

        if path == "/api/rehearsal":
            self._send_json({"scenarios": REHEARSAL_SCENARIOS, "drill_stats": DRILL_STATS})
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
            member = next((m for m in TRUSTED_CIRCLE if m["id"] == payload.get("contact_id")), None)
            if not member:
                self._send_json({"error": "Unknown contact"}, HTTPStatus.NOT_FOUND)
                return
            result = verify_rotating_challenge(
                member["secret"],
                str(payload.get("candidate", "")),
                elder_word=str(payload.get("elder_word", "")),
            )
            self._send_json(result)
            return

        if path == "/api/ping-member":
            member = next((m for m in TRUSTED_CIRCLE if m["id"] == payload.get("contact_id")), None)
            if not member:
                self._send_json({"error": "Unknown contact"}, HTTPStatus.NOT_FOUND)
                return
            self._send_json({
                "member": member["name"],
                "status": member["status"],
                "reply": member["ping_response"],
                "timestamp": time.strftime("%H:%M:%S"),
            })
            return

        if path == "/api/status":
            member = next((m for m in TRUSTED_CIRCLE if m["id"] == payload.get("contact_id")), None)
            if not member:
                self._send_json({"error": "Unknown contact"}, HTTPStatus.NOT_FOUND)
                return
            member["status"] = str(payload.get("status", member["status"]))
            self._send_json({"updated": True, "member": member["name"], "status": member["status"]})
            return

        if path == "/api/check-upi":
            self._send_json(evaluate_upi_id(str(payload.get("upi_id", ""))))
            return

        if path == "/api/red-flags":
            flags = payload.get("flags", [])
            self._send_json(evaluate_red_flags(flags if isinstance(flags, list) else []))
            return

        if path == "/api/drill":
            outcome = payload.get("outcome", "passed")
            DRILL_STATS["completed"] += 1
            if outcome == "passed":
                DRILL_STATS["passed"] += 1
                DRILL_STATS["next_level"] = "Level 3 (Advanced)"
            else:
                DRILL_STATS["next_level"] = "Level 1 (Refresher)"
            self._send_json({"recorded": True, "drill_stats": DRILL_STATS})
            return

        if path in ("/api/panic", "/api/missed-call-panic"):
            channel = "Missed-Call Bridge (Basic Phone)" if path.endswith("missed-call-panic") else "1-Tap App Panic"
            alert = {
                "timestamp": time.strftime("%H:%M:%S"),
                "severity": "CRITICAL",
                "message": f"{channel}: All guardians alerted (Arjun/Gurucharan, Dhruv, Gokul).",
                "status": "Guardian Call + SMS + UPI Lock",
            }
            ALERT_LOG.append(alert)
            self._send_json({"dispatched": True, "alert": alert})
            return

        self._send_json({"error": "Endpoint not found", "path": path}, HTTPStatus.NOT_FOUND)
