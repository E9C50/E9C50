#!/usr/bin/env python3
"""Safely update data/guestbook.json from a GitHub Issue event (Cyber Guestbook Action)."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GUESTBOOK_PATH = ROOT / "data" / "guestbook.json"


def sanitize_message(raw: str, max_len: int = 80) -> str:
    # Strip markdown links/HTML tags/control chars & collapse whitespace
    text = re.sub(r"<[^>]*>", "", raw or "")
    text = re.sub(r"[\r\n\t]+", " ", text)
    # Remove default template prompt line if left untouched by visitor
    text = re.sub(r"在这里写下你想说的一句话.*?：?", "", text)
    text = re.sub(r"路过投个币！可顺便留下一句话.*?）", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return text


def main() -> None:
    user = re.sub(r"[^A-Za-z0-9_-]", "", os.environ.get("ISSUE_AUTHOR", "visitor")) or "visitor"
    labels = {lb.strip().lower() for lb in os.environ.get("ISSUE_LABELS", "").split(",") if lb.strip()}
    body = os.environ.get("ISSUE_BODY", "")
    title = os.environ.get("ISSUE_TITLE", "")

    if GUESTBOOK_PATH.exists():
        data = json.loads(GUESTBOOK_PATH.read_text(encoding="utf-8"))
    else:
        data = {"coins": 0, "checkins": 0, "entries": []}

    is_coin = "checkin" in labels or "coin" in labels or "🪙" in title
    action = "coin" if is_coin else "checkin"
    if is_coin:
        data["coins"] = int(data.get("coins", 0)) + 1
    data["checkins"] = int(data.get("checkins", 0)) + 1

    msg = sanitize_message(body)
    if not msg:
        msg = "Dropped a coin! 🪙" if is_coin else "Stopped by to say hello! 👋"

    entry = {
        "user": user,
        "action": action,
        "message": msg,
        "date": dt.date.today().isoformat(),
    }
    entries = list(data.get("entries", []))
    entries.insert(0, entry)
    data["entries"] = entries[:20]

    GUESTBOOK_PATH.parent.mkdir(parents=True, exist_ok=True)
    GUESTBOOK_PATH.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[ok] Recorded {action} from @{user}: {msg}")


if __name__ == "__main__":
    main()
