"""
DeepVerify - Local HTTP Server & REST API.

Reuses the exact same API handler logic as api/index.py and serves static assets
from ./deepverify_static on port 8766.
"""

from __future__ import annotations

import mimetypes
from http import HTTPStatus
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from api.index import handler as ApiHandler

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "deepverify_static"


class DeepVerifyLocalHandler(ApiHandler):
    """Local dev handler combining static file serving and Vercel API routes."""

    def log_message(self, format: str, *args) -> None:  # noqa: A002
        return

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
        if path.startswith("/api/"):
            super().do_GET()
            return
        if path in ("/", ""):
            self._serve_static("index.html")
            return
        self._serve_static(path.lstrip("/"))


def run_server(host: str = "127.0.0.1", port: int = 8766) -> None:
    server = ThreadingHTTPServer((host, port), DeepVerifyLocalHandler)
    print(f"DeepVerify running at http://{host}:{port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    run_server()
