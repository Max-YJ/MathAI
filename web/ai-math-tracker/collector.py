#!/usr/bin/env python3
"""
Timeout-protected daily AI-for-Math news, papers, and repository collector.

Fetches latest updates from arXiv, Hacker News, OpenAI RSS, DeepMind RSS,
Epoch AI RSS, and GitHub (openai/math, mathlib4), merges with curated
milestones, deduplicates, and writes `data/feed.json`.
"""

from __future__ import annotations

import concurrent.futures
import hashlib
import json
import re
import socket
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from typing import Any

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
FEED_FILE = DATA_DIR / "feed.json"
REPO_ROOT = BASE_DIR.parent.parent

# Import curated baseline data from reports/ai-math-progress-2026/data.py
sys.path.insert(0, str(REPO_ROOT / "reports" / "ai-math-progress-2026"))
import data as curated_data  # noqa: E402

DEFAULT_TIMEOUT_SEC = 6.0
CST = timezone(timedelta(hours=8))

MATH_KEYWORDS = re.compile(
    r"\b(math|mathematics|mathematical|theorem|proof|lean\s*4?|mathlib|"
    r"frontiermath|erd[oő]s|riemann|fermat|poincar[eé]|navier|stokes|"
    r"jacobian|imo\b|aime\b|putnam|alphaproof|alphaevolve|formaliz|"
    r"conjecture|olympiad|first\s*proof|gpt-6|fable\s*5)\b",
    re.IGNORECASE,
)

USER_AGENT = "Mozilla/5.0 (compatible; MathAI-DailyTracker/1.0; +https://github.com/Max-YJ/MathAI)"


def now_cst_str() -> str:
    return datetime.now(CST).strftime("%Y-%m-%d %H:%M:%S UTC+8")


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def http_get_text(url: str, timeout: float = DEFAULT_TIMEOUT_SEC) -> tuple[str | None, dict[str, Any]]:
    """Fetch URL text with strict timeout protection. Never hangs."""
    ctx = ssl.create_default_context()
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=ctx) as resp:
            raw = resp.read(1_500_000)
            text = raw.decode("utf-8", errors="replace")
            ms = int((time.monotonic() - t0) * 1000)
            return text, {"status": "ok", "http_code": getattr(resp, "status", 200), "latency_ms": ms, "detail": "OK"}
    except urllib.error.HTTPError as e:
        ms = int((time.monotonic() - t0) * 1000)
        return None, {"status": "http_error", "http_code": int(e.code), "latency_ms": ms, "detail": f"HTTP {e.code}"}
    except (socket.timeout, TimeoutError):
        ms = int((time.monotonic() - t0) * 1000)
        return None, {"status": "timeout", "http_code": None, "latency_ms": ms, "detail": f"超时 (>{timeout:.1f}s)"}
    except urllib.error.URLError as e:
        ms = int((time.monotonic() - t0) * 1000)
        is_to = isinstance(e.reason, (socket.timeout, TimeoutError)) or "timed out" in str(e.reason).lower()
        return None, {
            "status": "timeout" if is_to else "unreachable",
            "http_code": None,
            "latency_ms": ms,
            "detail": f"超时 (>{timeout:.1f}s)" if is_to else f"连接失败: {str(e.reason)[:60]}",
        }
    except Exception as e:  # noqa: BLE001
        ms = int((time.monotonic() - t0) * 1000)
        return None, {"status": "error", "http_code": None, "latency_ms": ms, "detail": f"{type(e).__name__}: {str(e)[:60]}"}


def infer_org(text: str, default_org: str = "学术界 / 社区") -> str:
    low = text.lower()
    has_oai = any(k in low for k in ("openai", "gpt-5", "gpt-6", "chatgpt", "o3", "o4-mini"))
    has_ant = any(k in low for k in ("anthropic", "claude", "fable 5", "alpöge", "alpoge"))
    has_gdm = any(k in low for k in ("deepmind", "gemini", "alphaproof", "alphaevolve"))
    if has_oai and has_ant:
        return "OpenAI / Anthropic"
    if has_oai:
        return "OpenAI"
    if has_ant:
        return "Anthropic"
    if has_gdm:
        return "Google DeepMind"
    return default_org


def infer_tags(text: str) -> list[str]:
    low = text.lower()
    tags = []
    checks = [
        ("Lean 4", ("lean", "mathlib", "formaliz")),
        ("OpenAI", ("openai", "gpt-6", "gpt-5")),
        ("Anthropic", ("anthropic", "claude", "fable")),
        ("FrontierMath", ("frontiermath", "first proof")),
        ("开放猜想", ("erdos", "erdős", "riemann", "fermat", "poincare", "poincaré", "navier", "conjecture")),
        ("论文预印本", ("arxiv", "preprint")),
    ]
    for label, kws in checks:
        if any(k in low for k in kws):
            tags.append(label)
    return tags or ["AI for Math"]


def parse_rss_date(raw: str | None) -> str:
    if not raw:
        return datetime.now(CST).strftime("%Y-%m-%d")
    raw = raw.strip()
    if re.match(r"^\d{4}-\d{2}-\d{2}", raw):
        return raw[:10]
    try:
        dt = parsedate_to_datetime(raw)
        return dt.astimezone(CST).strftime("%Y-%m-%d")
    except Exception:  # noqa: BLE001
        return datetime.now(CST).strftime("%Y-%m-%d")


def strip_html(text: str) -> str:
    clean = re.sub(r"<[^>]+>", " ", text or "")
    clean = re.sub(r"\s+", " ", clean).strip()
    return clean


def make_id(url: str) -> str:
    return "AUTO-" + hashlib.sha1(url.encode("utf-8")).hexdigest()[:8].upper()


def fetch_arxiv(timeout: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    query = urllib.parse.quote(
        '(all:"theorem proving" OR all:"Lean 4" OR all:"mathematical reasoning" OR all:"FrontierMath" OR all:"autoformalization") AND (cat:cs.AI OR cat:cs.LO OR cat:math.LO)'
    )
    url = f"https://export.arxiv.org/api/query?search_query={query}&sortBy=submittedDate&sortOrder=descending&max_results=12"
    text, meta = http_get_text(url, timeout=timeout)
    meta["source"] = "arXiv AI+Math 论文"
    meta["url"] = "https://arxiv.org/list/cs.AI/recent"
    items: list[dict[str, Any]] = []
    if not text:
        meta["count"] = 0
        return items, meta

    try:
        root = ET.fromstring(text)
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns):
            title = strip_html(entry.findtext("a:title", "", ns))
            summary = strip_html(entry.findtext("a:summary", "", ns))
            link = (entry.findtext("a:id", "", ns) or "").strip()
            pub = parse_rss_date(entry.findtext("a:published", "", ns))
            if not title or not link:
                continue
            combined = f"{title} {summary}"
            items.append({
                "id": make_id(link),
                "date": pub,
                "org": infer_org(combined, "arXiv 论文"),
                "source_name": "arXiv",
                "category": "学术论文",
                "title": title,
                "summary": summary[:260] + ("..." if len(summary) > 260 else ""),
                "url": link,
                "tags": infer_tags(combined + " arxiv"),
            })
    except Exception as e:  # noqa: BLE001
        meta["status"] = "parse_error"
        meta["detail"] = str(e)[:60]
    meta["count"] = len(items)
    return items, meta


def fetch_hn(timeout: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    url = "https://hn.algolia.com/api/v1/search_by_date?query=mathematics+AI&tags=story&hitsPerPage=15"
    text, meta = http_get_text(url, timeout=timeout)
    meta["source"] = "Hacker News 实时讨论"
    meta["url"] = "https://news.ycombinator.com/"
    items: list[dict[str, Any]] = []
    if not text:
        meta["count"] = 0
        return items, meta

    try:
        payload = json.loads(text)
        for hit in payload.get("hits", []):
            title = (hit.get("title") or "").strip()
            link = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            if not title or not MATH_KEYWORDS.search(title):
                continue
            date = parse_rss_date(hit.get("created_at"))
            pts = hit.get("points") or 0
            cmts = hit.get("num_comments") or 0
            items.append({
                "id": make_id(link),
                "date": date,
                "org": infer_org(title, "社区热点 (HN)"),
                "source_name": "Hacker News",
                "category": "社区热议",
                "title": title,
                "summary": f"Hacker News 讨论热度：{pts} 赞 · {cmts} 条评论。点击可直达原帖或通过超时保护探测访问。",
                "url": link,
                "tags": infer_tags(title),
            })
    except Exception as e:  # noqa: BLE001
        meta["status"] = "parse_error"
        meta["detail"] = str(e)[:60]
    meta["count"] = len(items)
    return items, meta


def fetch_rss_feed(name: str, url: str, default_org: str, timeout: float, filter_math: bool = True) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    text, meta = http_get_text(url, timeout=timeout)
    meta["source"] = name
    meta["url"] = url
    items: list[dict[str, Any]] = []
    if not text:
        meta["count"] = 0
        return items, meta

    try:
        root = ET.fromstring(text)
        # Support both RSS 2.0 <item> and Atom <entry>
        entries = root.findall(".//item")
        is_atom = False
        if not entries:
            entries = root.findall(".//{http://www.w3.org/2005/Atom}entry")
            is_atom = True

        for el in entries[:25]:
            if is_atom:
                ns = "{http://www.w3.org/2005/Atom}"
                title = strip_html(el.findtext(f"{ns}title", ""))
                summary = strip_html(el.findtext(f"{ns}summary", "") or el.findtext(f"{ns}content", ""))
                link_el = el.find(f"{ns}link")
                link = (link_el.attrib.get("href", "") if link_el is not None else "").strip()
                pub = parse_rss_date(el.findtext(f"{ns}published", "") or el.findtext(f"{ns}updated", ""))
            else:
                title = strip_html(el.findtext("title", ""))
                summary = strip_html(el.findtext("description", ""))
                link = (el.findtext("link", "") or "").strip()
                pub = parse_rss_date(el.findtext("pubDate", ""))

            combined = f"{title} {summary}"
            if not title or not link:
                continue
            if filter_math and not MATH_KEYWORDS.search(combined):
                continue
            items.append({
                "id": make_id(link),
                "date": pub,
                "org": infer_org(combined, default_org),
                "source_name": name,
                "category": "官方动态",
                "title": title,
                "summary": summary[:240] + ("..." if len(summary) > 240 else ""),
                "url": link,
                "tags": infer_tags(combined),
            })
    except Exception as e:  # noqa: BLE001
        meta["status"] = "parse_error"
        meta["detail"] = str(e)[:60]
    meta["count"] = len(items)
    return items, meta


def fetch_github_repo(name: str, repo: str, org_label: str, timeout: float) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    url = f"https://api.github.com/repos/{repo}/commits?per_page=4"
    text, meta = http_get_text(url, timeout=timeout)
    meta["source"] = name
    meta["url"] = f"https://github.com/{repo}"
    items: list[dict[str, Any]] = []
    if not text:
        meta["count"] = 0
        return items, meta

    try:
        commits = json.loads(text)
        if isinstance(commits, list):
            for c in commits[:4]:
                msg = (c.get("commit", {}).get("message") or "").split("\n")[0].strip()
                date = parse_rss_date(c.get("commit", {}).get("author", {}).get("date"))
                html_url = c.get("html_url") or f"https://github.com/{repo}"
                author = c.get("commit", {}).get("author", {}).get("name") or "Contributor"
                if not msg:
                    continue
                items.append({
                    "id": make_id(html_url),
                    "date": date,
                    "org": org_label,
                    "source_name": f"GitHub · {repo}",
                    "category": "仓库更新",
                    "title": f"[{repo}] {msg}",
                    "summary": f"提交者：{author}。仓库实时追踪最新的形式化证明与数学手稿更新。",
                    "url": html_url,
                    "tags": infer_tags(f"{repo} {msg} Lean"),
                })
    except Exception as e:  # noqa: BLE001
        meta["status"] = "parse_error"
        meta["detail"] = str(e)[:60]
    meta["count"] = len(items)
    return items, meta


def collect_all(timeout: float = DEFAULT_TIMEOUT_SEC) -> dict[str, Any]:
    """Run all collectors concurrently with strict per-source timeout protection."""
    tasks = [
        lambda: fetch_arxiv(timeout),
        lambda: fetch_hn(timeout),
        lambda: fetch_rss_feed("OpenAI 官方动态", "https://openai.com/news/rss.xml", "OpenAI", timeout, True),
        lambda: fetch_rss_feed("Google DeepMind 博客", "https://blog.google/technology/google-deepmind/rss/", "Google DeepMind", timeout, True),
        lambda: fetch_rss_feed("Epoch AI 基准研究", "https://epochai.substack.com/feed", "Epoch AI", timeout, True),
        lambda: fetch_github_repo("GitHub · openai/math", "openai/math", "OpenAI", timeout),
        lambda: fetch_github_repo("GitHub · mathlib4", "leanprover-community/mathlib4", "Lean 社区", timeout),
    ]

    fresh_items: list[dict[str, Any]] = []
    source_logs: list[dict[str, Any]] = []

    with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as pool:
        futs = [pool.submit(fn) for fn in tasks]
        for fut in concurrent.futures.as_completed(futs):
            items, meta = fut.result()
            fresh_items.extend(items)
            source_logs.append(meta)

    # Merge with previous auto_items (if any) to retain history, deduplicate by URL
    existing_auto: list[dict[str, Any]] = []
    if FEED_FILE.exists():
        try:
            prev = json.loads(FEED_FILE.read_text(encoding="utf-8"))
            existing_auto = prev.get("auto_items", [])
        except Exception:  # noqa: BLE001
            existing_auto = []

    by_url: dict[str, dict[str, Any]] = {}
    for item in existing_auto:
        by_url[item["url"]] = item
    new_count = 0
    for item in fresh_items:
        if item["url"] not in by_url:
            new_count += 1
        by_url[item["url"]] = item

    merged_auto = sorted(by_url.values(), key=lambda x: (x.get("date", ""), x.get("id", "")), reverse=True)[:80]

    payload = {
        "updated_at_cst": now_cst_str(),
        "updated_at_utc": now_utc_iso(),
        "timeout_sec": timeout,
        "new_items_added": new_count,
        "source_logs": sorted(source_logs, key=lambda s: s.get("source", "")),
        "auto_items": merged_auto,
        "curated_milestones": curated_data.MILESTONES,
        "fm_progression": curated_data.FM_PROGRESSION,
        "leaderboard_top": curated_data.LEADERBOARD_TOP,
        "first_proof_batch3": curated_data.FIRST_PROOF_BATCH3,
        "comparison_matrix": curated_data.COMPARISON_MATRIX,
        "conjectures": curated_data.CONJECTURES_SCORECARD,
    }

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FEED_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return payload


def main() -> None:
    payload = collect_all(DEFAULT_TIMEOUT_SEC)
    ok_sources = sum(1 for s in payload["source_logs"] if s["status"] == "ok")
    print(
        f"[{payload['updated_at_cst']}] Collected {len(payload['auto_items'])} auto items "
        f"(+{payload['new_items_added']} new) from {ok_sources}/{len(payload['source_logs'])} healthy sources."
    )
    for s in payload["source_logs"]:
        print(f"  - {s['source']:22s} [{s['status']:11s}] {s['latency_ms']:4d}ms  items={s['count']}  ({s['detail']})")


if __name__ == "__main__":
    main()
