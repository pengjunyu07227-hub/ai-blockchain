from __future__ import annotations

import json
import socket
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

from .workflow import run_demo

WEB_ROOT = Path(__file__).resolve().parents[2] / "web"
MIME_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
}


class ApiHandler(BaseHTTPRequestHandler):
    server_version = "IndustrialTrustChain/0.1"

    def do_HEAD(self) -> None:
        if self.path in ("/", "/index.html"):
            self._write_file(WEB_ROOT / "index.html", include_body=False)
            return
        if self.path.startswith("/static/"):
            self._write_file(WEB_ROOT / self.path.removeprefix("/static/"), include_body=False)
            return
        if self.path in ("/health", "/demo"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.end_headers()
            return
        self.send_response(404)
        self.end_headers()

    def do_GET(self) -> None:
        if self.path in ("/", "/index.html"):
            self._write_file(WEB_ROOT / "index.html")
            return
        if self.path.startswith("/static/"):
            requested = WEB_ROOT / self.path.removeprefix("/static/")
            self._write_file(requested)
            return
        if self.path == "/health":
            self._write_json({"status": "ok", "service": "industrial-trust-chain"})
            return
        if self.path == "/demo":
            self._write_json(run_demo())
            return
        self._write_json({"error": "not found", "paths": ["/health", "/demo"]}, status=404)

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _write_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _write_file(self, path: Path, include_body: bool = True) -> None:
        resolved = path.resolve()
        if WEB_ROOT not in resolved.parents and resolved != WEB_ROOT:
            self._write_json({"error": "invalid static path"}, status=403)
            return
        if not resolved.exists() or not resolved.is_file():
            self._write_json({"error": "file not found"}, status=404)
            return

        body = resolved.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", MIME_TYPES.get(resolved.suffix, "application/octet-stream"))
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if include_body:
            self.wfile.write(body)


def find_available_port(host: str, preferred_port: int, attempts: int = 20) -> int:
    for candidate in range(preferred_port, preferred_port + attempts):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                probe.bind((host, candidate))
            except OSError:
                continue
            return candidate
    raise OSError(f"no available port found from {preferred_port} to {preferred_port + attempts - 1}")


def serve(host: str = "127.0.0.1", port: int = 8080) -> None:
    actual_port = find_available_port(host, port)
    server = ThreadingHTTPServer((host, actual_port), ApiHandler)
    print(f"Industrial Trust Chain API listening on http://{host}:{actual_port}")
    if actual_port != port:
        print(f"Port {port} was busy, switched to {actual_port}.")
    server.serve_forever()


if __name__ == "__main__":
    serve()
