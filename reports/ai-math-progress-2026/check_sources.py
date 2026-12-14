#!/usr/bin/env python3
"""
Timeout-protected source URL reachability checker for AI Math Progress (2025-2026).

Ensures unreachable, slow, or blocked pages never hang the pipeline by enforcing
strict per-request connect/read timeouts and recording structured fallback status.
"""

from __future__ import annotations

import concurrent.futures
import json
import socket
import ssl
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

DEFAULT_TIMEOUT_SEC = 5.0
MAX_WORKERS = 8

SOURCES: list[dict[str, str]] = [
    {
        "id": "S01",
        "org": "OpenAI",
        "title": "OpenAI IMO 2025 Gold Medal (Alexander Wei / Simon Willison archive)",
        "url": "https://simonwillison.net/2025/Jul/19/openai-gold-medal-math-olympiad/",
        "date": "2025-07-19",
    },
    {
        "id": "S02",
        "org": "OpenAI",
        "title": "Our First Proof submissions | OpenAI",
        "url": "https://openai.com/index/first-proof-submissions/",
        "date": "2026-02-20",
    },
    {
        "id": "S03",
        "org": "OpenAI",
        "title": "GPT-5.4 set a new record on FrontierMath | Epoch AI",
        "url": "https://epochai.substack.com/p/gpt-54-set-a-new-record-on-frontiermath",
        "date": "2026-03-05",
    },
    {
        "id": "S04",
        "org": "OpenAI",
        "title": "GPT-6 Astra: A new generation of intelligence | OpenAI",
        "url": "https://openai.com/index/gpt-6-astra/",
        "date": "2026-09-01",
    },
    {
        "id": "S05",
        "org": "OpenAI",
        "title": "On the Navier-Stokes Millennium Prize Problem | OpenAI",
        "url": "https://openai.com/index/navier-stokes-solution/",
        "date": "2026-09-08",
    },
    {
        "id": "S06",
        "org": "OpenAI",
        "title": "Sharing AI progress in mathematics | OpenAI",
        "url": "https://openai.com/index/sharing-ai-progress-in-mathematics/",
        "date": "2026-10-06",
    },
    {
        "id": "S07",
        "org": "OpenAI",
        "title": "openai/math GitHub Repository (736 manuscripts, 376 families)",
        "url": "https://github.com/openai/math",
        "date": "2026-12-04",
    },
    {
        "id": "S08",
        "org": "OpenAI",
        "title": "OpenAI claims another maths breakthrough as Poincare conjecture falls to AI | Nature",
        "url": "https://www.nature.com/articles/d41586-026-03994-0",
        "date": "2026-12-05",
    },
    {
        "id": "S09",
        "org": "Anthropic",
        "title": "Claude has improved on a longstanding lower bound for the Riemann zeta function | Anthropic",
        "url": "https://www.anthropic.com/research/riemann-zeta",
        "date": "2026-08-10",
    },
    {
        "id": "S10",
        "org": "Anthropic",
        "title": "Formalizing Fermat's Last Theorem | Anthropic",
        "url": "https://www.anthropic.com/research/formalizing-fermats-last-theorem",
        "date": "2026-09-04",
    },
    {
        "id": "S11",
        "org": "Anthropic",
        "title": "Lean verification of the Riemann Hypothesis | Lean Community Blog",
        "url": "https://leanprover-community.github.io/blog/posts/riemann-hypothesis/",
        "date": "2026-11-21",
    },
    {
        "id": "S12",
        "org": "Anthropic",
        "title": "Independent Lean verification of Alpoge's RH proof | Hertaspace GitHub",
        "url": "https://github.com/Hertaspace/alpoge-rh-lean-verification",
        "date": "2026-11-25",
    },
    {
        "id": "S13",
        "org": "Anthropic",
        "title": "AI just solved the 'real' Navier-Stokes problem | Scientific American",
        "url": "https://www.scientificamerican.com/article/ai-just-solved-the-real-navier-stokes-problem/",
        "date": "2026-11-20",
    },
    {
        "id": "S14",
        "org": "Anthropic",
        "title": "Anthropic researcher claims to have toppled several of math's most famous problems | Scientific American",
        "url": "https://www.scientificamerican.com/article/anthropic-employee-claims-to-have-toppled-several-of-maths-most-famous-problems/",
        "date": "2026-12-08",
    },
    {
        "id": "S15",
        "org": "Google DeepMind",
        "title": "Gemini Deep Think officially achieves gold-medal standard at IMO 2025 | Google DeepMind",
        "url": "https://deepmind.google/blog/advanced-version-of-gemini-with-deep-think-officially-achieves-gold-medal-standard-at-the-international-mathematical-olympiad/",
        "date": "2025-07-21",
    },
    {
        "id": "S16",
        "org": "Google DeepMind",
        "title": "Mathematical discovery and exploration can be done at scale (AlphaEvolve) | PNAS",
        "url": "https://www.pnas.org/doi/10.1073/pnas.2536158123",
        "date": "2026-09-30",
    },
    {
        "id": "S17",
        "org": "Epoch AI / Community",
        "title": "Announcing FrontierMath Erdos | Epoch AI",
        "url": "https://epoch.ai/latest/announcing-frontiermath-erdos",
        "date": "2026-09-01",
    },
    {
        "id": "S18",
        "org": "Epoch AI / Community",
        "title": "FrontierMath Tier 4 (v2) | Epoch AI",
        "url": "https://epoch.ai/benchmarks/frontiermath-tier-4-v2",
        "date": "2026-06-12",
    },
    {
        "id": "S19",
        "org": "First Proof Foundation",
        "title": "First Proof Third Batch Report (Oct 14, 2026)",
        "url": "https://1stproof.org/assets/docs/batch3-report.pdf",
        "date": "2026-10-14",
    },
    {
        "id": "S20",
        "org": "Community / Benchmark",
        "title": "FrontierMath (Tiers 1-3) Leaderboard | Noometry",
        "url": "https://noometry.com/md/benchmarks/frontiermath.md",
        "date": "2026-12-05",
    },
    {
        "id": "S21",
        "org": "Community / Benchmark",
        "title": "FrontierMath Erdos Leaderboard | BenchLeader",
        "url": "https://www.benchleader.com/benchmarks/frontiermath_erdos",
        "date": "2026-12-10",
    },
    {
        "id": "S22",
        "org": "Community / Fact-Check",
        "title": "Math problems AI has actually solved, every claim checked | Aliteq",
        "url": "https://aliteq.com/what-math-has-ai-actually-solved",
        "date": "2026-12-10",
    },
]


def check_url(item: dict[str, str], timeout: float = DEFAULT_TIMEOUT_SEC) -> dict[str, Any]:
    url = item["url"]
    headers = {
        "User-Agent": "Mozilla/5.0 (compatible; MathAI-SourceChecker/1.0; +https://github.com/MathAI)",
        "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
    }
    ctx = ssl.create_default_context()
    start = time.monotonic()

    def _try(method: str) -> tuple[str, int | None, str]:
        req = urllib.request.Request(url, headers=headers, method=method)
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            code = getattr(resp, "status", None) or resp.getcode()
            return ("reachable", int(code) if code else 200, "OK")

    status = "unreachable"
    http_code: int | None = None
    detail = ""

    try:
        try:
            status, http_code, detail = _try("HEAD")
        except urllib.error.HTTPError as e:
            if e.code in (405, 403, 400):
                # Fallback to lightweight GET with Range header
                req = urllib.request.Request(
                    url,
                    headers={**headers, "Range": "bytes=0-1023"},
                    method="GET",
                )
                with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
                    code = getattr(resp, "status", None) or resp.getcode()
                    status = "reachable"
                    http_code = int(code) if code else 200
                    detail = "OK (GET fallback)"
            else:
                status = "http_error"
                http_code = int(e.code)
                detail = f"HTTP {e.code}: {e.reason}"
    except urllib.error.HTTPError as e:
        http_code = int(e.code)
        if e.code in (401, 403, 429):
            status = "restricted"
            detail = f"HTTP {e.code} (反爬/权限限制，浏览器可直接访问)"
        else:
            status = "http_error"
            detail = f"HTTP {e.code}: {e.reason}"
    except (socket.timeout, TimeoutError):
        status = "timeout"
        detail = f"超时 (>{timeout:.1f}s)"
    except urllib.error.URLError as e:
        reason = e.reason
        if isinstance(reason, (socket.timeout, TimeoutError)) or "timed out" in str(reason).lower():
            status = "timeout"
            detail = f"超时 (>{timeout:.1f}s)"
        else:
            status = "unreachable"
            detail = f"连接失败: {str(reason)[:80]}"
    except Exception as e:  # noqa: BLE001
        status = "unreachable"
        detail = f"异常: {type(e).__name__}: {str(e)[:80]}"

    elapsed_ms = int((time.monotonic() - start) * 1000)
    return {
        **item,
        "status": status,
        "http_code": http_code,
        "latency_ms": elapsed_ms,
        "timeout_sec": timeout,
        "detail": detail,
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    }


def main() -> None:
    out_path = Path(__file__).parent / "source_status.json"
    results: list[dict[str, Any]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [executor.submit(check_url, item, DEFAULT_TIMEOUT_SEC) for item in SOURCES]
        for fut in futures:
            results.append(fut.result())

    # Preserve original ordering by id
    order = {s["id"]: i for i, s in enumerate(SOURCES)}
    results.sort(key=lambda r: order[r["id"]])

    payload = {
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "timeout_sec": DEFAULT_TIMEOUT_SEC,
        "total": len(results),
        "summary": {
            "reachable": sum(1 for r in results if r["status"] == "reachable"),
            "restricted": sum(1 for r in results if r["status"] == "restricted"),
            "timeout": sum(1 for r in results if r["status"] == "timeout"),
            "unreachable": sum(1 for r in results if r["status"] in ("unreachable", "http_error")),
        },
        "sources": results,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(payload["summary"], ensure_ascii=False))
    for r in results:
        print(f"{r['id']} [{r['status']:11s}] {str(r['http_code'] or '-'):>4s} {r['latency_ms']:5d}ms  {r['url']}")


if __name__ == "__main__":
    main()
