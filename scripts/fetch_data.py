"""Fetch and normalize live GitHub profile telemetry via GraphQL (stdlib only).

Supports:
1. GITHUB_TOKEN / GH_TOKEN environment variable (GitHub Actions & CI)
2. Local `gh api graphql` CLI fallback
3. Local cache fallback (`data/profile_cache.json`) for offline re-renders
"""

from __future__ import annotations

import base64
import datetime as dt
import json
import os
import subprocess
import urllib.request
from pathlib import Path
from typing import Any

from theme_config import FEATURED_PROJECTS, LANG_COLORS

ROOT = Path(__file__).resolve().parent.parent
CACHE_PATH = ROOT / "data" / "profile_cache.json"
GUESTBOOK_PATH = ROOT / "data" / "guestbook.json"
AVATAR_PATH = ROOT / "data" / "avatar.jpg"

GRAPHQL_QUERY = """
query($login: String!) {
  user(login: $login) {
    login
    name
    bio
    location
    email
    avatarUrl(size: 240)
    createdAt
    followers { totalCount }
    following { totalCount }
    allRepos: repositories(first: 100, ownerAffiliations: OWNER) {
      totalCount
      nodes {
        name
        description
        url
        homepageUrl
        isFork
        stargazerCount
        forkCount
        updatedAt
        primaryLanguage { name color }
        languages(first: 8, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name color } }
        }
      }
    }
    contributionsCollection {
      totalCommitContributions
      totalPullRequestContributions
      totalIssueContributions
      totalRepositoryContributions
      restrictedContributionsCount
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
            weekday
          }
        }
      }
    }
  }
}
"""


def _fetch_via_http(login: str, token: str) -> dict[str, Any]:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": login}}).encode("utf-8")
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "E9C50-Profile-Generator",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def _fetch_via_gh(login: str) -> dict[str, Any]:
    proc = subprocess.run(
        ["gh", "api", "graphql", "-f", f"login={login}", "-f", f"query={GRAPHQL_QUERY}"],
        capture_output=True,
        text=True,
        check=True,
    )
    body = json.loads(proc.stdout)
    if "errors" in body:
        raise RuntimeError(f"GraphQL error: {body['errors']}")
    return body["data"]["user"]


def fetch_raw_profile(login: str = "E9C50", offline: bool = False) -> dict[str, Any]:
    if not offline:
        token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
        if token:
            try:
                user = _fetch_via_http(login, token)
                CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
                CACHE_PATH.write_text(json.dumps(user, indent=2, ensure_ascii=False), encoding="utf-8")
                return user
            except Exception as exc:
                print(f"[warn] HTTP GraphQL fetch failed ({exc}), trying gh CLI...")
        try:
            user = _fetch_via_gh(login)
            CACHE_PATH.parent.mkdir(parents=True, exist_ok=True)
            CACHE_PATH.write_text(json.dumps(user, indent=2, ensure_ascii=False), encoding="utf-8")
            return user
        except Exception as exc:
            print(f"[warn] gh CLI fetch failed ({exc}), falling back to cache...")

    if CACHE_PATH.exists():
        return json.loads(CACHE_PATH.read_text(encoding="utf-8"))
    raise RuntimeError("No live GitHub token/CLI available and no data/profile_cache.json found.")


def load_guestbook() -> dict[str, Any]:
    if GUESTBOOK_PATH.exists():
        return json.loads(GUESTBOOK_PATH.read_text(encoding="utf-8"))
    return {
        "coins": 1,
        "checkins": 1,
        "entries": [
            {
                "user": "E9C50",
                "action": "checkin",
                "message": "Welcome to my GitHub space!",
                "date": dt.date.today().isoformat(),
            }
        ],
    }


def load_avatar_data_uri(avatar_url: str | None, offline: bool = False) -> str:
    if not offline and avatar_url:
        try:
            req = urllib.request.Request(avatar_url, headers={"User-Agent": "E9C50-Profile-Generator"})
            with urllib.request.urlopen(req, timeout=15) as resp:
                raw_bytes = resp.read()
            if raw_bytes:
                AVATAR_PATH.parent.mkdir(parents=True, exist_ok=True)
                AVATAR_PATH.write_bytes(raw_bytes)
        except Exception as exc:
            print(f"[warn] Avatar download failed ({exc}), using cached avatar if present...")

    if AVATAR_PATH.exists():
        data = AVATAR_PATH.read_bytes()
        mime = "image/png" if data[:8] == b"\x89PNG\r\n\x1a\n" else "image/jpeg"
        b64 = base64.b64encode(data).decode("ascii")
        return f"data:{mime};base64,{b64}"
    return ""


def build_profile_context(login: str = "E9C50", offline: bool = False) -> dict[str, Any]:
    raw = fetch_raw_profile(login=login, offline=offline)
    avatar_data_uri = load_avatar_data_uri(raw.get("avatarUrl"), offline=offline)
    repos = raw["allRepos"]["nodes"]
    owned_repos = [r for r in repos if not r.get("isFork")]
    repo_by_name = {r["name"].lower(): r for r in repos}

    total_stars = sum(r.get("stargazerCount", 0) for r in repos)
    owned_stars = sum(r.get("stargazerCount", 0) for r in owned_repos)
    total_forks = sum(r.get("forkCount", 0) for r in owned_repos)

    # Account age calculation
    created = dt.datetime.fromisoformat(raw["createdAt"].replace("Z", "+00:00"))
    now = dt.datetime.now(dt.timezone.utc)
    total_days_age = max(1, (now - created).days)
    years_age = total_days_age // 365
    months_age = (total_days_age % 365) // 30
    xp_pct = min(99, int(((total_days_age % 365) / 365.0) * 100))

    # Language breakdown across original owned repos
    lang_bytes: dict[str, int] = {}
    for r in owned_repos:
        for edge in r.get("languages", {}).get("edges", []):
            lname = edge["node"]["name"]
            if lname in {"HTML", "CSS", "SCSS", "Batchfile", "CMake"}:
                continue
            lang_bytes[lname] = lang_bytes.get(lname, 0) + int(edge["size"])
    total_bytes = max(1, sum(lang_bytes.values()))
    sorted_langs = sorted(lang_bytes.items(), key=lambda x: -x[1])
    top_langs = []
    for name, size in sorted_langs[:6]:
        top_langs.append(
            {
                "name": name,
                "pct": round(size / total_bytes * 100.0, 1),
                "color": LANG_COLORS.get(name, "#94A3B8"),
            }
        )
    other_pct = round(max(0.0, 100.0 - sum(l["pct"] for l in top_langs)), 1)
    if other_pct >= 0.5:
        top_langs.append({"name": "Other", "pct": other_pct, "color": "#64748B"})

    # Contribution calendar analysis
    cal = raw["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"]
    days = [d for w in weeks for d in w["contributionDays"]]
    total_contribs = int(cal["totalContributions"])
    active_days = sum(1 for d in days if d["contributionCount"] > 0)
    peak_day_obj = max(days, key=lambda d: d["contributionCount"]) if days else {"date": "", "contributionCount": 0}
    peak_day = int(peak_day_obj["contributionCount"])

    # Compute streaks
    longest_streak = 0
    run = 0
    for d in days:
        if d["contributionCount"] > 0:
            run += 1
            if run > longest_streak:
                longest_streak = run
        else:
            run = 0
    # Current streak (allow today to still be 0 if yesterday was active)
    current_streak = 0
    idx = len(days) - 1
    if idx >= 0 and days[idx]["contributionCount"] == 0:
        idx -= 1
    while idx >= 0 and days[idx]["contributionCount"] > 0:
        current_streak += 1
        idx -= 1

    weekly_totals = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    weekday_totals = [0] * 7
    for d in days:
        weekday_totals[int(d["weekday"])] += int(d["contributionCount"])

    # Normalize 53x7 matrix of contribution levels (0..4) and raw counts
    max_nonzero = max([d["contributionCount"] for d in days if d["contributionCount"] > 0] or [1])
    grid_counts: list[list[int]] = []
    grid_levels: list[list[int]] = []
    month_labels: list[tuple[int, str]] = []
    last_month = ""
    for w_idx, w in enumerate(weeks):
        col_c = [0] * 7
        col_l = [0] * 7
        for d in w["contributionDays"]:
            wd = int(d["weekday"])
            cnt = int(d["contributionCount"])
            col_c[wd] = cnt
            if cnt == 0:
                lvl = 0
            elif cnt <= max(1, max_nonzero * 0.12):
                lvl = 1
            elif cnt <= max(3, max_nonzero * 0.30):
                lvl = 2
            elif cnt <= max(6, max_nonzero * 0.58):
                lvl = 3
            else:
                lvl = 4
            col_l[wd] = lvl
        grid_counts.append(col_c)
        grid_levels.append(col_l)
        if w["contributionDays"]:
            date_str = w["contributionDays"][0]["date"]
            m_key = date_str[:7]
            if m_key != last_month:
                last_month = m_key
                m_num = int(date_str[5:7])
                m_name = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"][m_num]
                month_labels.append((w_idx, m_name))

    # Enrich featured projects with live repo data
    featured = []
    for item in FEATURED_PROJECTS:
        live = repo_by_name.get(item["repo"].lower(), {})
        featured.append(
            {
                **item,
                "url": live.get("url") or f"https://github.com/{login}/{item['repo']}",
                "stars": int(live.get("stargazerCount", 0)),
                "forks": int(live.get("forkCount", 0)),
                "updated": (live.get("updatedAt") or "")[:10],
            }
        )

    return {
        "login": raw["login"],
        "name": raw.get("name") or raw["login"],
        "bio": raw.get("bio") or "Coding makes the world a better place!",
        "location": raw.get("location") or "Shanghai, China",
        "email": raw.get("email") or "jasonfu516@outlook.com",
        "avatar_data_uri": avatar_data_uri,
        "created_year": created.year,
        "years_age": years_age,
        "months_age": months_age,
        "rpg_level": years_age + 1,
        "xp_pct": xp_pct,
        "followers": int(raw["followers"]["totalCount"]),
        "following": int(raw["following"]["totalCount"]),
        "public_repos": int(raw["allRepos"]["totalCount"]),
        "owned_repos": len(owned_repos),
        "total_stars": total_stars,
        "owned_stars": owned_stars,
        "total_forks": total_forks,
        "total_contribs": total_contribs,
        "active_days": active_days,
        "peak_day": peak_day,
        "peak_date": peak_day_obj.get("date", ""),
        "longest_streak": longest_streak,
        "current_streak": current_streak,
        "prs": int(raw["contributionsCollection"]["totalPullRequestContributions"]),
        "issues": int(raw["contributionsCollection"]["totalIssueContributions"]),
        "top_langs": top_langs,
        "weekly_totals": weekly_totals,
        "weekday_totals": weekday_totals,
        "grid_counts": grid_counts,
        "grid_levels": grid_levels,
        "month_labels": month_labels,
        "featured": featured,
        "guestbook": load_guestbook(),
        "updated_at": now.strftime("%Y-%m-%d %H:%M UTC"),
    }
