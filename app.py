"""Minimal HTTP server exposing GET /jobs for the fresher job feed."""
import json
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "jobs.json")
INDEX_PATH = os.path.join(BASE_DIR, "index.html")
JOBS = load(DATA_PATH)


def _parse_bool(value, default=True):
    if value is None:
        return default
    return value.strip().lower() not in {"false", "0", "no"}


class JobFeedHandler(BaseHTTPRequestHandler):
    """HTTP handler serving /, /data/jobs.json, /jobs, and /health."""

    def _send_bytes(self, status, body, content_type):
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send_bytes(status, body, "application/json; charset=utf-8")

    def _send_file(self, path, content_type):
        with open(path, "rb") as f:
            self._send_bytes(200, f.read(), content_type)

    def do_GET(self):
        parsed = urlsplit(self.path)
        if parsed.path in {"/", "/index.html"}:
            return self._send_file(INDEX_PATH, "text/html; charset=utf-8")

        if parsed.path == "/data/jobs.json":
            return self._send_file(DATA_PATH, "application/json; charset=utf-8")

        if parsed.path == "/health":
            return self._send_json(200, {"status": "ok"})

        if parsed.path == "/jobs":
            params = parse_qs(parsed.query)
            city = params.get("city", [None])[0]
            q = params.get("q", [None])[0]
            fresher_only = _parse_bool(params.get("fresher_only", [None])[0], default=True)
            results = search(JOBS, city=city, role_contains=q, fresher_only=fresher_only)
            return self._send_json(200, results)

        return self._send_json(404, {"error": "Not found"})


def run(host="0.0.0.0", port=None):
    port = int(port or os.environ.get("PORT", 8000))
    server = ThreadingHTTPServer((host, port), JobFeedHandler)
    print(f"Serving job feed on http://{host}:{port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        server.server_close()


if __name__ == "__main__":
    run()
