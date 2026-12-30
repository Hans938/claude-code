"""FinFlow 数据层 — 真实公开警示数据 + 本地合成数据（用户已定方案）。

真实数据：HKMA Open API "Scam Alert"（免注册官方 JSON API）。
  - 沙盒/离线：使用 backend/data/hkma_scam_alerts_en.json 快照（100 条，抓取于 2026-12-30）。
  - 联网环境：设 HKMA_LIVE=1 可刷新快照；失败自动回退快照。
本地合成数据：Scameter 风格可疑指标库 + 已知收款人白名单（全部标注 SYNTHETIC）。

契约不变：本层只影响 risk_factors 的文案与数量（C 的样例仍逐字段一致）。
"""

from __future__ import annotations

import json
import os
import re
from datetime import date
from pathlib import Path

_DATA_DIR = Path(__file__).resolve().parent / "data"
HKMA_ENDPOINT = "https://api.hkma.gov.hk/public/scam-alert"
HKMA_SNAPSHOT = _DATA_DIR / "hkma_scam_alerts_en.json"
WATCHLIST = _DATA_DIR / "synthetic_watchlist.json"
KNOWN = _DATA_DIR / "known_recipients.json"

# 停用词：HKMA 标题里的通用词，避免把聊天里的普通单词误匹配（降低误报，对齐核心问题 2）
_STOPWORDS = {
    "scam", "alert", "alerts", "related", "public", "fraudulent", "website",
    "websites", "instant", "message", "messages", "bank", "banks", "hong",
    "kong", "limited", "phishing", "posing", "beware", "purported", "loan",
    "scheme", "money", "safe", "loan", "public",
}
_TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9\-]{3,}")


def _load_json(path: Path) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_hkma_alerts() -> dict:
    """返回 HKMA 警示快照（含 meta）。HKMA_LIVE=1 且联网时尝试在线刷新。"""
    snapshot = _load_json(HKMA_SNAPSHOT)
    if os.environ.get("HKMA_LIVE") == "1":
        try:
            import urllib.request
            url = f"{HKMA_ENDPOINT}?lang=en&offset=0&pageSize=100"
            with urllib.request.urlopen(url, timeout=5) as resp:
                live = json.loads(resp.read().decode())
            if live.get("header", {}).get("success"):
                snapshot["records"] = live["result"]["records"]
                snapshot["meta"]["snapshot_fetched_at"] = str(date.today())
                snapshot["meta"]["live_refreshed"] = True
        except Exception as exc:  # 回退快照，演示永不中断
            snapshot["meta"]["live_refresh_error"] = repr(exc)
    return snapshot


def load_watchlist() -> dict:
    return _load_json(WATCHLIST)


def load_known() -> list[str]:
    return _load_json(KNOWN)["known_recipients"]


def check_recipient_watchlist(recipient_id: str) -> dict | None:
    """合成 Scameter 式收款账户检查（本地，无外部调用）。"""
    hit = load_watchlist()["flagged_recipients"].get(recipient_id)
    if not hit:
        return None
    return {
        "kind": "synthetic_watchlist",
        "category": hit["category"],
        "channel": hit["source_channel"],
    }


def match_hkma_alerts(text: str | None) -> list[dict]:
    """聊天内容 vs HKMA 警示标题的实体匹配（上下文缺失问题的最小实现）。

    只用 ≥4 字符的英文词、排除停用词，避免"bank"这类通用词误报。
    返回 [{token, title, date, link}, ...] 按警示日期新→旧。
    """
    if not text:
        return []
    raw_tokens = _TOKEN_RE.findall(text)
    tokens = {t.lower() for t in raw_tokens} - _STOPWORDS
    hits: list[dict] = []
    seen_titles: set[str] = set()
    for rec in load_hkma_alerts()["records"]:
        title = rec["title"]
        if title in seen_titles:
            continue
        title_tokens = {t.lower() for t in _TOKEN_RE.findall(title)}
        matched = tokens & title_tokens
        if matched:
            seen_titles.add(title)
            display = next((t for t in raw_tokens if t.lower() in matched), sorted(matched)[0])
            hits.append({
                "token": display,
                "title": title,
                "date": rec["date"],
                "link": rec["link"],
            })
    return hits


def data_sources_status() -> dict:
    alerts = load_hkma_alerts()
    meta = alerts["meta"]
    return {
        "hkma_scam_alert": {
            "kind": "REAL (official public API snapshot)",
            "endpoint": HKMA_ENDPOINT,
            "records": meta.get("records") or len(alerts["records"]),
            "snapshot_fetched_at": meta.get("snapshot_fetched_at"),
            "latest": alerts["records"][0] if alerts["records"] else None,
            "live_refreshed": meta.get("live_refreshed", False),
        },
        "synthetic_watchlist": {
            "kind": "SYNTHETIC (local, Scameter-style)",
            "recipients": len(load_watchlist()["flagged_recipients"]),
            "phones": len(load_watchlist()["flagged_phones"]),
            "urls": len(load_watchlist()["flagged_urls"]),
        },
        "known_recipients": {
            "kind": "SYNTHETIC (local)",
            "count": len(load_known()),
        },
    }
