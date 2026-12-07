"""GET /jobs?city=Pune&q=analyst -> JSON list of fresher jobs, newest first.

Stdlib only. Vercel runs `handler` as a serverless function (vercel.json rewrites /jobs here).
Locally: python api/jobs.py  ->  http://localhost:8000/jobs?city=Pune&q=analyst
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # so `python api/jobs.py` and Vercel can import jobfeed
from jobfeed.feed import load, search

JOBS = load(ROOT / "data" / "jobs.json")  # 325 posts, loaded once per process


class handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") not in ("/jobs", "/api/jobs"):
            return self._send(404, {"error": "not found, try /jobs?city=Pune&q=analyst"})
        qs = parse_qs(url.query)
        try:  # optional pagination: ?limit=20&offset=0 (no limit = everything)
            limit = int(qs["limit"][0]) if "limit" in qs else None
            offset = int(qs.get("offset", ["0"])[0])
            if offset < 0 or (limit is not None and limit < 1):
                raise ValueError
        except ValueError:
            return self._send(400, {"error": "limit must be a whole number >= 1, offset >= 0"})
        jobs = search(JOBS, city=qs.get("city", [None])[0], role_contains=qs.get("q", [None])[0])
        end = offset + limit if limit is not None else None
        self._send(200, jobs[offset:end], total=len(jobs))

    def _send(self, status, body, total=None):
        data = json.dumps(body).encode()
        self.send_response(status)
        if total is not None:
            self.send_header("X-Total-Count", str(total))
            self.send_header("Access-Control-Expose-Headers", "X-Total-Count")
        self.send_header("Content-Type", "application/json")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8000))
    print(f"Serving on http://localhost:{port}/jobs?city=Pune&q=analyst")
    HTTPServer(("", port), handler).serve_forever()
