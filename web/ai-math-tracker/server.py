#!/usr/bin/env python3
"""
Dynamic web server + built-in daily background scheduler for MathAI Daily Tracker.

Endpoints:
  GET  /              -> Dynamic frontend UI
  GET  /api/data      -> Latest curated + auto-collected AI-for-Math feed & scheduler status
  POST /api/collect   -> Trigger immediate timeout-protected collection
  GET  /api/probe     -> Server-side timeout-protected URL reachability probe
  GET  /api/health    -> Health check
"""

from __future__ import annotations

import json
import os
import threading
import time
import urllib.parse
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import collector

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
FEED_FILE = BASE_DIR / "data" / "feed.json"
CST = timezone(timedelta(hours=8))

HOST = os.environ.get("MATHAI_HOST", "0.0.0.0")
PORT = int(os.environ.get("MATHAI_PORT", "8765"))
DAILY_HOUR_CST = int(os.environ.get("MATHAI_DAILY_HOUR_CST", "8"))

_collect_lock = threading.Lock()
_is_collecting = False
_next_run_cst = ""


def compute_next_daily_run() -> datetime:
    now = datetime.now(CST)
    target = now.replace(hour=DAILY_HOUR_CST, minute=0, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return target


def run_collection_safe(timeout: float = collector.DEFAULT_TIMEOUT_SEC) -> dict[str, Any]:
    global _is_collecting
    if not _collect_lock.acquire(blocking=False):
        return {"busy": True, "message": "已有采集任务正在执行，请稍候"}
    _is_collecting = True
    try:
        return collector.collect_all(timeout=timeout)
    finally:
        _is_collecting = False
        _collect_lock.release()


def daily_scheduler_loop() -> None:
    global _next_run_cst
    while True:
        next_dt = compute_next_daily_run()
        _next_run_cst = next_dt.strftime("%Y-%m-%d %H:%M:%S UTC+8")
        wait_sec = max(5.0, (next_dt - datetime.now(CST)).total_seconds())
        time.sleep(wait_sec)
        try:
            run_collection_safe()
        except Exception:  # noqa: BLE001
            pass


def load_feed_payload() -> dict[str, Any]:
    if not FEED_FILE.exists():
        data = run_collection_safe()
    else:
        data = json.loads(FEED_FILE.read_text(encoding="utf-8"))
    data["scheduler"] = {
        "enabled": True,
        "schedule_desc": f"每日 {DAILY_HOUR_CST:02d}:00 (UTC+8) 自动采集",
        "next_run_cst": _next_run_cst or compute_next_daily_run().strftime("%Y-%m-%d %H:%M:%S UTC+8"),
        "is_collecting": _is_collecting,
    }
    return data


class MathAIHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, directory=str(STATIC_DIR), **kwargs)

    def _send_json(self, obj: Any, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/health":
            self._send_json({
                "status": "ok",
                "time_cst": collector.now_cst_str(),
                "next_run_cst": _next_run_cst,
                "is_collecting": _is_collecting,
            })
            return

        if parsed.path == "/api/data":
            self._send_json(load_feed_payload())
            return

        if parsed.path == "/api/probe":
            qs = urllib.parse.parse_qs(parsed.query)
            url = (qs.get("url") or [""])[0].strip()
            try:
                timeout = min(15.0, max(1.0, float((qs.get("timeout") or ["5"])[0])))
            except ValueError:
                timeout = 5.0
            if not url.startswith(("http://", "https://")):
                self._send_json({"error": "Invalid URL"}, status=HTTPStatus.BAD_REQUEST)
                return
            _, meta = collector.http_get_text(url, timeout=timeout)
            self._send_json({"url": url, "timeout_sec": timeout, **meta})
            return

        if parsed.path == "/":
            self.path = "/index.html"
        super().do_GET()

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/api/collect":
            res = run_collection_safe()
            if res.get("busy"):
                self._send_json(res, status=HTTPStatus.CONFLICT)
            else:
                self._send_json(load_feed_payload())
            return
        self._send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        # Keep logs concise
        ts = datetime.now(CST).strftime("%H:%M:%S")
        print(f"[{ts}] {self.address_string()} {format % args}", flush=True)


def main() -> None:
    if not FEED_FILE.exists():
        run_collection_safe()
    sched = threading.Thread(target=daily_scheduler_loop, daemon=True)
    sched.start()
    server = ThreadingHTTPServer((HOST, PORT), MathAIHandler)
    print(f"MathAI Daily Tracker running at http://{HOST}:{PORT} (daily auto-update at {DAILY_HOUR_CST:02d}:00 UTC+8)", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
