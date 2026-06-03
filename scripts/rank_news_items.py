#!/usr/bin/env python3
"""Rank and deduplicate normalized tech/market/AI news items."""

from __future__ import annotations

import argparse
import json
import re
import sys
from datetime import datetime, timezone
from typing import Any


LEVEL_SCORE = {
    "primary": 1.0,
    "high": 0.8,
    "medium": 0.5,
    "low": 0.2,
}

IMPACT_SCORE = {
    "high": 1.0,
    "medium": 0.6,
    "low": 0.25,
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON/JSONL file path, or '-' for stdin")
    parser.add_argument("--format", choices=["markdown", "json"], default="markdown")
    parser.add_argument("--limit", type=int, default=20)
    parser.add_argument("--now", help="ISO timestamp used for recency scoring")
    return parser.parse_args()


def load_items(path: str) -> list[dict[str, Any]]:
    text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
    text = text.strip()
    if not text:
        return []
    try:
        data = json.loads(text)
        if isinstance(data, list):
            return [item for item in data if isinstance(item, dict)]
        if isinstance(data, dict) and isinstance(data.get("items"), list):
            return [item for item in data["items"] if isinstance(item, dict)]
    except json.JSONDecodeError:
        pass
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        item = json.loads(line)
        if isinstance(item, dict):
            items.append(item)
    return items


def normalize_key(item: dict[str, Any]) -> str:
    if item.get("event_key"):
        return str(item["event_key"]).strip().lower()
    title = str(item.get("title", ""))
    title = re.sub(r"https?://\S+", "", title.lower())
    title = re.sub(r"[^\w\u4e00-\u9fff]+", " ", title)
    words = [word for word in title.split() if len(word) > 1]
    return " ".join(words[:14])


def parse_dt(value: Any) -> datetime | None:
    if not value:
        return None
    raw = str(value).strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def recency_score(item: dict[str, Any], now: datetime) -> float:
    dt = parse_dt(item.get("published_at"))
    if dt is None:
        return 0.35
    hours = max((now - dt.astimezone(now.tzinfo)).total_seconds() / 3600, 0)
    if hours <= 6:
        return 1.0
    if hours <= 24:
        return 0.8
    if hours <= 72:
        return 0.45
    return 0.15


def level(mapping: dict[str, float], value: Any, default: float) -> float:
    return mapping.get(str(value or "").strip().lower(), default)


def score_item(item: dict[str, Any], now: datetime) -> float:
    credibility = level(LEVEL_SCORE, item.get("credibility"), 0.45)
    impact = level(IMPACT_SCORE, item.get("impact"), 0.45)
    novelty = level(IMPACT_SCORE, item.get("novelty"), 0.45)
    attention = level(IMPACT_SCORE, item.get("attention"), 0.35)
    recency = recency_score(item, now)
    tickers_bonus = 0.06 if item.get("tickers") else 0.0
    primary_bonus = 0.08 if str(item.get("credibility", "")).lower() == "primary" else 0.0
    raw_score = (
        credibility * 0.28
        + impact * 0.30
        + recency * 0.18
        + novelty * 0.12
        + attention * 0.08
        + tickers_bonus
        + primary_bonus
    )
    return round(min(raw_score, 1.0), 4)


def dedupe(items: list[dict[str, Any]], now: datetime) -> list[dict[str, Any]]:
    best: dict[str, dict[str, Any]] = {}
    for item in items:
        item = dict(item)
        item["_score"] = score_item(item, now)
        key = normalize_key(item)
        if not key:
            key = str(id(item))
        current = best.get(key)
        if current is None or item["_score"] > current["_score"]:
            best[key] = item
    return sorted(best.values(), key=lambda item: item["_score"], reverse=True)


def render_markdown(items: list[dict[str, Any]]) -> str:
    lines = []
    for index, item in enumerate(items, 1):
        title = str(item.get("title") or "Untitled").strip()
        category = item.get("category", "unknown")
        impact = item.get("impact", "unknown")
        source = item.get("source", "source")
        url = item.get("url")
        summary = str(item.get("summary") or "").strip()
        score = item.get("_score")
        lines.append(f"{index}. **{title}** `score={score}` `{category}` `{impact}`")
        if summary:
            lines.append(f"   - 事实：{summary}")
        if item.get("tickers"):
            lines.append(f"   - 相关标的：{', '.join(map(str, item['tickers']))}")
        if url:
            lines.append(f"   - 来源：[{source}]({url})")
        else:
            lines.append(f"   - 来源：{source}")
    return "\n".join(lines)


def main() -> int:
    args = parse_args()
    now = parse_dt(args.now) if args.now else datetime.now(timezone.utc)
    if now is None:
        print("--now must be an ISO timestamp", file=sys.stderr)
        return 2
    ranked = dedupe(load_items(args.input), now)[: args.limit]
    if args.format == "json":
        print(json.dumps(ranked, ensure_ascii=False, indent=2))
    else:
        print(render_markdown(ranked))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
