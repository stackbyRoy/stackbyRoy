"""
Generate static and animated football-themed tactical SVG assets, project cards,
pitch contribution heatmap, and live activity metrics for Swarnendu Roy's GitHub Profile README.

Usage:
  python scripts/generate_assets.py            # Uses baked-in latest telemetry snapshot
  python scripts/generate_assets.py --fetch    # Live-fetches latest GitHub repos, languages & contributions

Palette (Obsidian Floodlight Pitch + Tactical Blue):
  Background:      #0A0A0C / #0B0E14
  Pitch Turf:      #0C1118 / #0F151E
  Surface:         #11141C / #13161F
  Border / Chalk:  #222630 / #253344
  Primary Text:    #F5F5F7
  Muted Text:      #8E96A4 / #86868B
  Tactical Blue:   #2F80ED
  Floodlight Cyan: #38BDF8
  Pitch Emerald:   #10B981
  Heatmap Amber:   #F59E0B
  Heatmap Peak:    #EF4444
"""

from __future__ import annotations

import argparse
from collections import defaultdict
from datetime import datetime
import json
import os
import re
import urllib.request


# ---------------------------------------------------------------------------
# Latest Verified Telemetry Snapshot (2026-12-08, non-fork source analysis)
# Can be refreshed live at any time via `--fetch`.
# ---------------------------------------------------------------------------
DEFAULT_TELEMETRY = {
    "username": "stackbyRoy",
    "window_label": "DEC '25 – DEC '26",
    "total_contributions": 83,
    "active_days": 15,
    "peak_day": {"date": "2026-12-07", "count": 35, "label": "DEC 07"},
    "top_month": {"label": "DEC '26", "count": 36},
    "total_weeks": 53,
    "public_repos": 8,
    "original_repos": 7,
    "total_bytes": 1390794,
    "active_repos_label": "BracketX · ArrowJam",
    "last_match_label": "Dec 07, 2026",
    "languages": [
        {
            "name": "Kotlin",
            "bytes": 889580,
            "pct": 64.0,
            "color": "#2F80ED",
            "note": "ArrowJam · BracketX · Annota",
        },
        {
            "name": "TypeScript",
            "bytes": 219064,
            "pct": 15.7,
            "color": "#38BDF8",
            "note": "BracketX Web Portal",
        },
        {
            "name": "Web (HTML/CSS/JS)",
            "bytes": 148439,
            "pct": 10.7,
            "color": "#10B981",
            "note": "Portfolio · Web UI",
        },
        {
            "name": "PLpgSQL",
            "bytes": 79157,
            "pct": 5.7,
            "color": "#818CF8",
            "note": "Supabase RLS & Schema",
        },
        {
            "name": "Python",
            "bytes": 54554,
            "pct": 3.9,
            "color": "#F59E0B",
            "note": "MinimalPlayer · Tooling",
        },
    ],
    "monthly_series": [
        ("2025-12", "D'25", 0),
        ("2026-01", "J", 0),
        ("2026-02", "F", 5),
        ("2026-03", "M", 0),
        ("2026-04", "A", 0),
        ("2026-05", "M", 0),
        ("2026-06", "J", 0),
        ("2026-07", "J", 9),
        ("2026-08", "A", 1),
        ("2026-09", "S", 27),
        ("2026-10", "O", 0),
        ("2026-11", "N", 5),
        ("2026-12", "D'26", 36),
    ],
    "weekday_totals": [
        ("SUN", 2),
        ("MON", 44),
        ("TUE", 15),
        ("WED", 5),
        ("THU", 9),
        ("FRI", 4),
        ("SAT", 4),
    ],
    "active_cells": [
        {"date": "2026-02-23", "week": 11, "row": 1, "level": 1, "count": 1},
        {"date": "2026-02-25", "week": 11, "row": 3, "level": 4, "count": 4},
        {"date": "2026-07-21", "week": 32, "row": 2, "level": 4, "count": 9},
        {"date": "2026-08-22", "week": 36, "row": 6, "level": 1, "count": 1},
        {"date": "2026-09-07", "week": 39, "row": 1, "level": 4, "count": 5},
        {"date": "2026-09-08", "week": 39, "row": 2, "level": 3, "count": 3},
        {"date": "2026-09-17", "week": 40, "row": 4, "level": 4, "count": 9},
        {"date": "2026-09-18", "week": 40, "row": 5, "level": 4, "count": 4},
        {"date": "2026-09-20", "week": 41, "row": 0, "level": 2, "count": 2},
        {"date": "2026-09-22", "week": 41, "row": 2, "level": 1, "count": 1},
        {"date": "2026-09-26", "week": 41, "row": 6, "level": 3, "count": 3},
        {"date": "2026-11-23", "week": 50, "row": 1, "level": 3, "count": 3},
        {"date": "2026-11-24", "week": 50, "row": 2, "level": 2, "count": 2},
        {"date": "2026-12-02", "week": 51, "row": 3, "level": 1, "count": 1},
        {"date": "2026-12-07", "week": 52, "row": 1, "level": 4, "count": 35},
    ],
}


# ---------------------------------------------------------------------------
# Live GitHub Fetcher (Optional `--fetch` mode)
# ---------------------------------------------------------------------------
def _http_get(url: str) -> str:
    headers = {"User-Agent": "stackbyRoy-profile-generator/2.0"}
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token and "api.github.com" in url:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8", "ignore")


def _largest_remainder_pcts(items: list[tuple[str, int]]) -> dict[str, float]:
    """Round percentages to 1 decimal place while guaranteeing exact 100.0% sum."""
    total = sum(b for _, b in items)
    if total <= 0:
        return {k: 0.0 for k, _ in items}
    raw = [(k, (b / total) * 1000.0) for k, b in items]
    floored = {k: int(v) for k, v in raw}
    remainder = 1000 - sum(floored.values())
    order = sorted(raw, key=lambda kv: kv[1] - int(kv[1]), reverse=True)
    for k, _ in order[:remainder]:
        floored[k] += 1
    return {k: floored[k] / 10.0 for k, _ in items}


def fetch_live_telemetry(username: str = "stackbyRoy") -> dict:
    """Fetch live public repo languages and contribution graph data from GitHub."""
    data = json.loads(json.dumps(DEFAULT_TELEMETRY))
    repos = json.loads(_http_get(f"https://api.github.com/users/{username}/repos?per_page=100&sort=pushed"))

    non_fork_repos = [r for r in repos if not r.get("fork")]
    lang_bytes: dict[str, int] = defaultdict(int)
    lang_repos: dict[str, list[str]] = defaultdict(list)

    for repo in non_fork_repos:
        r_langs = json.loads(_http_get(repo["languages_url"]))
        for lang, b in r_langs.items():
            lang_bytes[lang] += b
            if repo["name"] not in lang_repos[lang]:
                lang_repos[lang].append(repo["name"])

    web_bytes = sum(lang_bytes.get(w, 0) for w in ("HTML", "CSS", "JavaScript"))
    grouped_bytes: dict[str, int] = {}
    for lang, b in lang_bytes.items():
        if lang in ("HTML", "CSS", "JavaScript"):
            continue
        grouped_bytes[lang] = b
    if web_bytes > 0:
        grouped_bytes["Web (HTML/CSS/JS)"] = web_bytes

    sorted_groups = sorted(grouped_bytes.items(), key=lambda x: -x[1])[:5]
    other_bytes = sum(b for _, b in sorted(grouped_bytes.items(), key=lambda x: -x[1])[5:])
    if other_bytes > 0:
        sorted_groups[-1] = (sorted_groups[-1][0], sorted_groups[-1][1] + other_bytes)

    total_b = sum(b for _, b in sorted_groups)
    pct_map = _largest_remainder_pcts(sorted_groups)
    palette_map = {
        "Kotlin": "#2F80ED",
        "TypeScript": "#38BDF8",
        "Web (HTML/CSS/JS)": "#10B981",
        "PLpgSQL": "#818CF8",
        "Python": "#F59E0B",
        "C++": "#EC4899",
    }
    note_overrides = {
        "Kotlin": " · ".join(lang_repos.get("Kotlin", ["Android"])[:3]),
        "TypeScript": " · ".join(lang_repos.get("TypeScript", ["Web"])[:2]),
        "Web (HTML/CSS/JS)": "Portfolio · Web UI",
        "PLpgSQL": "Supabase RLS & Schema",
        "Python": "MinimalPlayer · Tooling",
    }

    data["public_repos"] = len(repos)
    data["original_repos"] = len(non_fork_repos)
    data["total_bytes"] = sum(lang_bytes.values())
    data["languages"] = [
        {
            "name": name,
            "bytes": b,
            "pct": pct_map[name],
            "color": palette_map.get(name, "#64748B"),
            "note": note_overrides.get(name, "Source"),
        }
        for name, b in sorted_groups
    ]

    # Active recently pushed non-fork repos (excluding profile repo itself)
    recent = [
        r["name"]
        for r in sorted(non_fork_repos, key=lambda x: x.get("pushed_at", ""), reverse=True)
        if r["name"].lower() not in (username.lower(), f"{username.lower()}.github.io")
    ]
    if recent:
        data["active_repos_label"] = " · ".join(recent[:2])

    # Parse public contribution graph HTML
    html = _http_get(f"https://github.com/users/{username}/contributions")
    tips = dict(re.findall(r'for="(contribution-day-component-[^"]+)"[^>]*>([^<]+)<', html))
    td_blocks = re.findall(r"<td\b([^>]*)>", html)
    parsed_days = []
    for b in td_blocks:
        dm = re.search(r'data-date="(\d{4}-\d{2}-\d{2})"', b)
        lm = re.search(r'data-level="(\d)"', b)
        im = re.search(r'id="([^"]+)"', b)
        if dm and lm:
            date = dm.group(1)
            level = int(lm.group(1))
            cid = im.group(1) if im else ""
            tip = tips.get(cid, "")
            cm = re.match(r"(\d+)\s+contribution", tip.strip())
            count = int(cm.group(1)) if cm else 0
            parsed_days.append((date, level, count))

    if parsed_days:
        parsed_days.sort(key=lambda x: x[0])
        start_dt = datetime.strptime(parsed_days[0][0], "%Y-%m-%d")
        end_dt = datetime.strptime(parsed_days[-1][0], "%Y-%m-%d")
        data["window_label"] = (
            f"{start_dt.strftime('%b %y').upper()} – {end_dt.strftime('%b %y').upper()}"
        )
        data["total_weeks"] = ((end_dt - start_dt).days // 7) + 1

        monthly: dict[str, int] = defaultdict(int)
        wd_totals = [0] * 7
        active_cells = []
        peak = {"date": parsed_days[0][0], "count": 0, "label": "-"}

        for date, level, count in parsed_days:
            dt = datetime.strptime(date, "%Y-%m-%d")
            delta = (dt - start_dt).days
            week = delta // 7
            row = delta % 7  # 0=Sun..6=Sat when start is Sunday
            monthly[date[:7]] += count
            wd_totals[row] += count
            if count > 0 or level > 0:
                active_cells.append(
                    {
                        "date": date,
                        "week": week,
                        "row": row,
                        "level": level,
                        "count": count,
                    }
                )
            if count >= peak["count"]:
                peak = {
                    "date": date,
                    "count": count,
                    "label": dt.strftime("%b %d").upper(),
                }

        data["total_contributions"] = sum(c for _, _, c in parsed_days)
        data["active_days"] = len(active_cells)
        data["active_cells"] = active_cells
        data["peak_day"] = peak
        if active_cells:
            last_dt = datetime.strptime(active_cells[-1]["date"], "%Y-%m-%d")
            data["last_match_label"] = last_dt.strftime("%b %d, %Y")

        day_names = ["SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT"]
        data["weekday_totals"] = [(day_names[i], wd_totals[i]) for i in range(7)]

        sorted_months = sorted(monthly.keys())
        m_series = []
        top_m = ("-", 0)
        for ym in sorted_months:
            mdt = datetime.strptime(ym + "-01", "%Y-%m-%d")
            lbl = mdt.strftime("%b'%y")[0] + "'" + mdt.strftime("%y") if ym in (sorted_months[0], sorted_months[-1]) else mdt.strftime("%b")[0]
            val = monthly[ym]
            m_series.append((ym, lbl.upper(), val))
            if val >= top_m[1]:
                top_m = (mdt.strftime("%b '%y").upper(), val)
        data["monthly_series"] = m_series
        data["top_month"] = {"label": top_m[0], "count": top_m[1]}

    return data


# ---------------------------------------------------------------------------
# Geometric Outline Tech Stack Icons (17 icons)
# ---------------------------------------------------------------------------
ICONS_DATA = {
    "kotlin": {
        "name": "Kotlin",
        "category": "Languages",
        "elements": [
            ("path", "M 8 8 H 40 L 8 40 Z"),
            ("path", "M 24 24 L 40 40 H 8 Z"),
            ("path", "M 24 24 L 40 8"),
        ],
    },
    "typescript": {
        "name": "TypeScript",
        "category": "Languages",
        "elements": [
            ("path", "M 10 8 H 38 C 39.1 8 40 8.9 40 10 V 38 C 40 39.1 39.1 40 38 40 H 10 C 8.9 40 8 39.1 8 38 V 10 C 8 8.9 8.9 8 10 8 Z"),
            ("path", "M 13 21 H 23"),
            ("path", "M 18 21 V 34"),
            ("path", "M 34.5 22.5 C 31.5 20.8 27 21.8 27 25 C 27 28.2 34.5 27.8 34.5 31.2 C 34.5 34.4 29.8 35 26.5 33.4"),
        ],
    },
    "python": {
        "name": "Python",
        "category": "Languages",
        "elements": [
            ("path", "M 24 6 C 17 6 15.5 9 15.5 13 V 16.5 H 24 V 18 H 12 C 7.5 18 6 21 6 26 C 6 32 9 33.5 13.5 33.5 H 16.5 V 29.5 C 16.5 25.5 20 22 24 22 H 32 C 34.5 22 36.5 20 36.5 17.5 V 13 C 36.5 8.5 33 6 28.5 6 Z"),
            ("circle", (20, 11, 1.5)),
            ("path", "M 24 42 C 31 42 32.5 39 32.5 35 V 31.5 H 24 V 30 H 36 C 40.5 30 42 27 42 22 C 42 16 39 14.5 34.5 14.5 H 31.5 V 18.5 C 31.5 22.5 28 26 24 26 H 16 C 13.5 26 11.5 28 11.5 30.5 V 35 C 11.5 39.5 15 42 19.5 42 Z"),
            ("circle", (28, 37, 1.5)),
        ],
    },
    "cpp": {
        "name": "C++",
        "category": "Languages",
        "elements": [
            ("path", "M 24 5 L 40.5 14.5 L 40.5 33.5 L 24 43 L 7.5 33.5 L 7.5 14.5 Z"),
            ("path", "M 19 17 L 13 20.5 L 13 27.5 L 19 31"),
            ("path", "M 22 24 H 28"),
            ("path", "M 25 21 V 27"),
            ("path", "M 30 24 H 36"),
            ("path", "M 33 21 V 27"),
        ],
    },
    "javascript": {
        "name": "JavaScript",
        "category": "Languages",
        "elements": [
            ("path", "M 10 8 H 38 C 39.1 8 40 8.9 40 10 V 38 C 40 39.1 39.1 40 38 40 H 10 C 8.9 40 8 39.1 8 38 V 10 C 8 8.9 8.9 8 10 8 Z"),
            ("path", "M 18 20 V 31 C 18 34 15 34.5 13.5 33"),
            ("path", "M 33 21 C 29 19.5 24 21 24 24.5 C 24 28.5 33 28 33 31.5 C 33 35 28 35.5 24 34"),
        ],
    },
    "compose": {
        "name": "Jetpack Compose",
        "category": "UI & Frontend",
        "elements": [
            ("path", "M 24 6 L 39 14.5 V 31.5 L 24 40 L 9 31.5 V 14.5 Z"),
            ("path", "M 24 14 L 32 18.6 V 27.4 L 24 32 L 16 27.4 V 18.6 Z"),
            ("path", "M 24 6 V 14"),
            ("path", "M 39 31.5 L 32 27.4"),
            ("path", "M 9 31.5 L 16 27.4"),
        ],
    },
    "react": {
        "name": "React",
        "category": "UI & Frontend",
        "elements": [
            ("circle", (24, 24, 3)),
            ("ellipse", (24, 24, 19, 7.2, 0)),
            ("ellipse", (24, 24, 19, 7.2, 60)),
            ("ellipse", (24, 24, 19, 7.2, 120)),
        ],
    },
    "html": {
        "name": "HTML5",
        "category": "UI & Frontend",
        "elements": [
            ("path", "M 9 7 L 12 37 L 24 41 L 36 37 L 39 7 Z"),
            ("path", "M 19 19 L 14 24 L 19 29"),
            ("path", "M 22 30 L 26 18"),
            ("path", "M 29 19 L 34 24 L 29 29"),
        ],
    },
    "css": {
        "name": "CSS3",
        "category": "UI & Frontend",
        "elements": [
            ("path", "M 9 7 L 12 37 L 24 41 L 36 37 L 39 7 Z"),
            ("path", "M 20 16 C 17.5 16 16.5 18 16.5 21 C 16.5 23 15 24 13.5 24 C 15 24 16.5 25 16.5 27 C 16.5 30 17.5 32 20 32"),
            ("path", "M 28 16 C 30.5 16 31.5 18 31.5 21 C 31.5 23 33 24 34.5 24 C 33 24 31.5 25 31.5 27 C 31.5 30 30.5 32 28 32"),
        ],
    },
    "supabase": {
        "name": "Supabase",
        "category": "Backend & Data",
        "elements": [
            ("path", "M 26.5 7 L 12 26.5 H 24 L 21.5 41 L 36 21.5 H 24 Z"),
        ],
    },
    "postgresql": {
        "name": "PostgreSQL",
        "category": "Backend & Data",
        "elements": [
            ("path", "M 24 37 C 21 37 19 35 19 32 C 19 28 23 27 27 27"),
            ("path", "M 20 31 C 14.5 31 10 26.5 10 20.5 C 10 13.5 16.5 8.5 24.5 8.5 C 32 8.5 37.5 13.5 37.5 20.5 C 37.5 26.5 33 31 29 31"),
            ("path", "M 28 14.5 C 32 18 32 24 27.5 27.5"),
            ("circle", (20, 17, 1.5)),
            ("path", "M 22.5 31 C 24 33.5 26.5 33.5 27.5 29.5"),
        ],
    },
    "nodejs": {
        "name": "Node.js",
        "category": "Backend & Data",
        "elements": [
            ("path", "M 24 5 L 41 14.8 L 41 33.2 L 24 43 L 7 33.2 L 7 14.8 Z"),
            ("path", "M 24 5 V 24 L 41 33.2"),
            ("path", "M 24 24 L 7 33.2"),
            ("path", "M 24 14.5 L 32.5 19.5 V 29"),
        ],
    },
    "express": {
        "name": "Express",
        "category": "Backend & Data",
        "elements": [
            ("path", "M 10 9 H 38 C 39.1 9 40 9.9 40 11 V 37 C 40 38.1 39.1 39 38 39 H 10 C 8.9 39 8 38.1 8 37 V 11 C 8 9.9 8.9 9 10 9 Z"),
            ("path", "M 14 24 H 22 C 22 19.5 15 19.5 15 24 C 15 28.5 22 28.5 22.5 26.5"),
            ("path", "M 26 19.5 L 34 28.5"),
            ("path", "M 34 19.5 L 26 28.5"),
        ],
    },
    "android": {
        "name": "Android",
        "category": "Platforms & Tooling",
        "elements": [
            ("path", "M 11 25 A 13 13 0 0 1 37 25 Z"),
            ("path", "M 17 13 L 13.5 7.5"),
            ("path", "M 31 13 L 34.5 7.5"),
            ("circle", (18.5, 19.5, 1.5)),
            ("circle", (29.5, 19.5, 1.5)),
            ("path", "M 11 28 H 37"),
        ],
    },
    "git": {
        "name": "Git",
        "category": "Platforms & Tooling",
        "elements": [
            ("path", "M 21.5 9.5 L 38.5 26.5 C 39.8 27.8 39.8 30 38.5 31.3 L 31.3 38.5 C 30 39.8 27.8 39.8 26.5 38.5 L 9.5 21.5 C 8.2 20.2 8.2 18 9.5 16.7 L 16.7 9.5 C 18 8.2 20.2 8.2 21.5 9.5 Z"),
            ("path", "M 19 24 H 28"),
            ("path", "M 24 24 V 17"),
            ("circle", (17, 24, 2.2)),
            ("circle", (30, 24, 2.2)),
            ("circle", (24, 15, 2.2)),
        ],
    },
    "github": {
        "name": "GitHub",
        "category": "Platforms & Tooling",
        "elements": [
            ("path", "M 24 6 C 14.06 6 6 14.06 6 24 C 6 31.95 11.16 38.7 18.32 41.08 C 19.22 41.25 19.55 40.69 19.55 40.21 C 19.55 39.79 19.53 38.25 19.53 36.7 C 14.53 37.78 13.48 34.58 13.48 34.58 C 12.66 32.5 11.48 31.95 11.48 31.95 C 9.85 30.84 11.6 30.86 11.6 30.86 C 13.4 30.99 14.35 32.72 14.35 32.72 C 15.95 35.46 18.55 34.67 19.57 34.21 C 19.73 33.05 20.2 32.25 20.71 31.81 C 16.72 31.36 12.52 29.81 12.52 22.91 C 12.52 20.94 13.22 19.33 14.37 18.07 C 14.18 17.61 13.56 15.78 14.55 13.31 C 14.55 13.31 16.06 12.83 19.5 15.16 C 20.94 14.76 22.47 14.56 24 14.55 C 25.53 14.56 27.06 14.76 28.5 15.16 C 31.94 12.83 33.45 13.31 33.45 13.31 C 34.44 15.78 33.82 17.61 33.63 18.07 C 34.78 19.33 35.48 20.94 35.48 22.91 C 35.48 29.83 31.27 31.35 27.27 31.8 C 27.91 32.35 28.48 33.44 28.48 35.12 C 28.48 37.53 28.46 39.48 28.46 40.21 C 28.46 40.7 28.78 41.27 29.69 41.08 C 36.84 38.69 42 31.95 42 24 C 42 14.06 33.94 6 24 6 Z"),
        ],
    },
    "linux": {
        "name": "Linux",
        "category": "Platforms & Tooling",
        "elements": [
            ("path", "M 20 14 C 20 10 28 10 28 14"),
            ("path", "M 21 16 L 24 19 L 27 16 Z"),
            ("circle", (22, 13, 1)),
            ("circle", (26, 13, 1)),
            ("path", "M 20 14 C 15 17 12 24 12 32 C 12 37 14 40 19 40 C 22 40 26 40 29 40 C 34 40 36 37 36 32 C 36 24 33 17 28 14"),
            ("path", "M 12 27 C 8 29 7 33 10 35 C 13 36 14 33 14 30"),
            ("path", "M 36 27 C 40 29 41 33 38 35 C 35 36 34 33 34 30"),
            ("path", "M 18 28 C 18 24 30 24 30 28 C 30 35 18 35 18 28"),
            ("path", "M 15 40 C 13 42 16 43 19 42"),
            ("path", "M 33 40 C 35 42 32 43 29 42"),
        ],
    },
}


def generate_static_svg(key: str, data: dict) -> str:
    elements_xml = []
    for elem in data["elements"]:
        etype = elem[0]
        if etype == "path":
            elements_xml.append(f'  <path d="{elem[1]}" />')
        elif etype == "circle":
            cx, cy, r = elem[1]
            elements_xml.append(f'  <circle cx="{cx}" cy="{cy}" r="{r}" />')
        elif etype == "ellipse":
            cx, cy, rx, ry, deg = elem[1]
            rot = f' transform="rotate({deg} {cx} {cy})"' if deg != 0 else ""
            elements_xml.append(f'  <ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{rot} />')

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" '
        f'fill="none" stroke="#2F80ED" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" aria-label="{data["name"]}">\n'
        + "\n".join(elements_xml)
        + "\n</svg>"
    )


def generate_animated_svg(key: str, data: dict, delay_ms: int = 0) -> str:
    delay_s = delay_ms / 1000.0
    bg_xml = []
    anim_xml = []

    for i, elem in enumerate(data["elements"]):
        elem_delay = delay_s + (i * 0.08)
        elem_delay_ms = int(elem_delay * 1000)
        etype = elem[0]

        if etype == "path":
            attrs = f'path d="{elem[1]}"'
        elif etype == "circle":
            cx, cy, r = elem[1]
            attrs = f'circle cx="{cx}" cy="{cy}" r="{r}"'
        elif etype == "ellipse":
            cx, cy, rx, ry, deg = elem[1]
            rot = f' transform="rotate({deg} {cx} {cy})"' if deg != 0 else ""
            attrs = f'ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}"{rot}'
        else:
            continue

        tag = attrs.split(" ", 1)[0]
        bg_xml.append(f'    <{attrs} class="blueprint-bg" />')
        anim_xml.append(
            f"""    <{attrs} class="blueprint-draw" pathLength="100">
      <animate attributeName="stroke-dashoffset" values="0; 0; 100; 0; 0" keyTimes="0; 0.55; 0.68; 0.90; 1" dur="4.6s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
      <animate attributeName="opacity" values="0.95; 1; 0.35; 1; 0.95" keyTimes="0; 0.55; 0.68; 0.90; 1" dur="4.6s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
      <animate attributeName="stroke" values="#2F80ED; #38BDF8; #2F80ED; #10B981; #2F80ED" keyTimes="0; 0.35; 0.6; 0.85; 1" dur="4.6s" repeatCount="indefinite" begin="{elem_delay:.2f}s" />
    </{tag}>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" width="48" height="48" fill="none" stroke="#2F80ED" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-label="{data["name"]}">
  <style>
    .blueprint-bg {{
      stroke: #2F80ED;
      opacity: 0.35;
      stroke-width: 1.8;
    }}
    .blueprint-draw {{
      stroke: #38BDF8;
      stroke-width: 2.1;
      stroke-dasharray: 100;
      stroke-dashoffset: 0;
    }}
    @media (prefers-reduced-motion: reduce) {{
      .blueprint-bg {{ display: none; }}
      .blueprint-draw {{ stroke: #2F80ED; stroke-dashoffset: 0; opacity: 1; }}
    }}
  </style>
  <g class="blueprint-base">
{chr(10).join(bg_xml)}
  </g>
  <g class="blueprint-active">
{chr(10).join(anim_xml)}
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# Hero Banner: Floodlight Tactical Pitch HUD
# ---------------------------------------------------------------------------
def generate_hero_banner(telemetry: dict) -> str:
    pass_path = "M 546 138 Q 600 84 648 86 Q 684 128 712 168 Q 765 152 806 126"
    mowing_stripes = "\n".join(
        f'      <rect x="{40 * i}" y="0" width="40" height="240" fill="{"#0D1118" if i % 2 == 0 else "#0A0D13"}" opacity="0.65" />'
        for i in range(22)
    )
    repos_count = telemetry.get("public_repos", 8)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 240" width="100%" height="240" fill="none">
  <defs>
    <clipPath id="heroClip">
      <rect x="1" y="1" width="878" height="238" rx="12" />
    </clipPath>
    <linearGradient id="heroBg" x1="0" y1="0" x2="880" y2="240" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0B0D13" />
      <stop offset="100%" stop-color="#080A0E" />
    </linearGradient>
    <radialGradient id="floodLeft" cx="18%" cy="-10%" r="55%">
      <stop offset="0%" stop-color="#2F80ED" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#2F80ED" stop-opacity="0" />
    </radialGradient>
    <radialGradient id="floodRight" cx="82%" cy="0%" r="55%">
      <stop offset="0%" stop-color="#10B981" stop-opacity="0.13" />
      <stop offset="100%" stop-color="#10B981" stop-opacity="0" />
    </radialGradient>
    <linearGradient id="sweepBar" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2F80ED" stop-opacity="0" />
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.95" />
      <stop offset="100%" stop-color="#10B981" stop-opacity="0" />
    </linearGradient>
    <filter id="glowBlue" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.5" result="blur" />
      <feMerge>
        <feMergeNode in="blur" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
    <style>
      .pass-trace {{
        stroke-dasharray: 280;
        stroke-dashoffset: 280;
        animation: tracePass 5.5s ease-in-out infinite;
      }}
      @keyframes tracePass {{
        0% {{ stroke-dashoffset: 280; opacity: 0.25; }}
        55% {{ stroke-dashoffset: 0; opacity: 0.95; }}
        85% {{ stroke-dashoffset: 0; opacity: 0.7; }}
        100% {{ stroke-dashoffset: -280; opacity: 0.25; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .pass-trace {{ animation: none; stroke-dashoffset: 0; opacity: 0.85; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="878" height="238" rx="12" fill="url(#heroBg)" stroke="#222630" stroke-width="1.5" />

  <g clip-path="url(#heroClip)">
    <!-- Subtle night-match pitch mowing stripes -->
    <g>
{mowing_stripes}
    </g>
    <!-- Stadium Floodlight Glows -->
    <rect x="1" y="1" width="878" height="238" fill="url(#floodLeft)" />
    <rect x="1" y="1" width="878" height="238" fill="url(#floodRight)" />
  </g>

  <!-- Top Telemetry Header -->
  <g font-family="'Geist Mono', 'SF Mono', 'Fira Code', monospace" letter-spacing="0.8">
    <rect x="28" y="20" width="194" height="22" rx="4" fill="#11151E" stroke="#222834" stroke-width="1" />
    <circle cx="40" cy="31" r="3.5" fill="#10B981" filter="url(#glowBlue)">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite" />
    </circle>
    <text x="50" y="34.5" fill="#CBD5E1" font-size="9.5" font-weight="600">MATCHDAY // 2026 · IN PLAY</text>
    <text x="852" y="34.5" text-anchor="end" fill="#64748B" font-size="9.5">GCELT FC · KOLKATA [22.57°N, 88.36°E]</text>
  </g>

  <!-- Left Editorial Bio -->
  <g transform="translate(28, 76)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', 'SF Mono', monospace" font-size="11" font-weight="600" letter-spacing="1.4">TACTICAL PROFILE · #10 PLAYMAKER</text>
    <text x="0" y="38" fill="#F5F5F7" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="34" font-weight="700" letter-spacing="-0.6">SWARNENDU ROY</text>
    <text x="0" y="66" fill="#94A3B8" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="13.5" font-weight="400">
      Software Engineer <tspan fill="#334155">|</tspan> Product Builder &amp; Systems Architect
    </text>
    <text x="0" y="94" fill="#CBD5E1" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="12.5" font-weight="400">
      "Precision over noise. Build real products, ship with tactical clarity."
    </text>
  </g>

  <!-- Bottom Left Match Sheet Pills -->
  <g transform="translate(28, 192)" font-family="'Geist Mono', monospace" font-size="9" font-weight="600">
    <rect x="0" y="0" width="174" height="22" rx="4" fill="#11151E" stroke="#222834" stroke-width="1" />
    <text x="87" y="14.5" text-anchor="middle" fill="#94A3B8">POS: FULL-STACK &amp; ANDROID</text>

    <rect x="182" y="0" width="116" height="22" rx="4" fill="#11151E" stroke="#222834" stroke-width="1" />
    <text x="240" y="14.5" text-anchor="middle" fill="#10B981">FORM: W · W · D · W</text>

    <rect x="306" y="0" width="112" height="22" rx="4" fill="#11151E" stroke="#222834" stroke-width="1" />
    <text x="362" y="14.5" text-anchor="middle" fill="#38BDF8">{repos_count} PUBLIC REPOS</text>
  </g>

  <!-- Right Tactical Half-Pitch & Animated Playmaker Pass Sequence -->
  <g>
    <!-- Pitch Box -->
    <rect x="500" y="54" width="352" height="158" rx="4" fill="#0B1016" fill-opacity="0.72" stroke="#243242" stroke-width="1.2" />
    <!-- Halfway Arc & Center Spot (left edge of half-pitch) -->
    <path d="M 500 98 A 35 35 0 0 1 500 168" stroke="#243242" stroke-width="1.2" />
    <circle cx="500" cy="133" r="2.2" fill="#334155" />
    <!-- Right Penalty Box, 6-yard box, penalty spot, D-arc, corner arcs, goal net -->
    <rect x="780" y="83" width="72" height="100" stroke="#243242" stroke-width="1.2" />
    <rect x="828" y="109" width="24" height="48" stroke="#243242" stroke-width="1.2" />
    <circle cx="802" cy="133" r="2" fill="#334155" />
    <path d="M 780 109 A 28 28 0 0 0 780 157" stroke="#243242" stroke-width="1.2" />
    <path d="M 844 54 A 8 8 0 0 0 852 62" stroke="#243242" stroke-width="1" />
    <path d="M 844 212 A 8 8 0 0 1 852 204" stroke="#243242" stroke-width="1" />
    <rect x="852" y="120" width="7" height="26" rx="1" stroke="#2F80ED" stroke-opacity="0.65" stroke-width="1" />

    <!-- Tactical Pitch Zone Labels -->
    <text x="510" y="68" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">TACTICAL::4-3-3</text>
    <text x="844" y="204" text-anchor="end" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">xG // SHIP_RATE</text>

    <!-- Supporting Squad Formation Nodes -->
    <circle cx="534" cy="86" r="3" fill="#1E293B" stroke="#334155" stroke-width="1" />
    <circle cx="534" cy="182" r="3" fill="#1E293B" stroke="#334155" stroke-width="1" />
    <circle cx="622" cy="138" r="3.5" fill="#1E293B" stroke="#334155" stroke-width="1" />
    <circle cx="718" cy="84" r="3.5" fill="#1E293B" stroke="#334155" stroke-width="1" />

    <!-- Active Playmaker Nodes along Pass Sequence -->
    <circle cx="546" cy="138" r="6" fill="#0F172A" stroke="#2F80ED" stroke-width="1.5" />
    <circle cx="546" cy="138" r="2.5" fill="#2F80ED" />
    <text x="546" y="155" text-anchor="middle" fill="#38BDF8" font-family="'Geist Mono', monospace" font-size="7.5" font-weight="600">#10</text>

    <circle cx="648" cy="86" r="4" fill="#111827" stroke="#38BDF8" stroke-width="1.2" />
    <circle cx="712" cy="168" r="4" fill="#111827" stroke="#38BDF8" stroke-width="1.2" />

    <!-- Target Box Sonar Pulse -->
    <circle cx="806" cy="126" r="4" fill="#10B981" fill-opacity="0.25" stroke="#10B981" stroke-width="1">
      <animate attributeName="r" values="4;15;4" dur="2.75s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.9;0;0.9" dur="2.75s" repeatCount="indefinite" />
    </circle>
    <circle cx="806" cy="126" r="3.5" fill="#10B981" />

    <!-- Ghost Pass Route + Animated Blueprint Pass Trace -->
    <path d="{pass_path}" stroke="#1E3A5F" stroke-width="1.2" stroke-dasharray="3 3" />
    <path d="{pass_path}" stroke="#38BDF8" stroke-width="1.8" class="pass-trace" stroke-linecap="round" />

    <!-- Animated Football traveling along Pass Sequence -->
    <g filter="url(#glowBlue)">
      <circle cx="0" cy="0" r="4.8" fill="#F5F5F7" stroke="#2F80ED" stroke-width="1.3" />
      <polygon points="0,-2.1 2,-0.6 1.2,1.8 -1.2,1.8 -2,-0.6" fill="#0B0D13" />
      <animateMotion dur="5.5s" repeatCount="indefinite" path="{pass_path}" />
    </g>
  </g>

  <!-- Bottom Stadium Touchline & Animated Momentum Sweep -->
  <line x1="28" y1="229" x2="852" y2="229" stroke="#1A1E26" stroke-width="1.5" />
  <line x1="28" y1="229" x2="112" y2="229" stroke="#2F80ED" stroke-width="2" />
  <rect x="28" y="227.5" width="110" height="3" rx="1.5" fill="url(#sweepBar)">
    <animate attributeName="x" values="28;742;28" dur="6.5s" repeatCount="indefinite" />
  </rect>
</svg>"""


# ---------------------------------------------------------------------------
# Divider: Halfway Line & Animated Match Telemetry Pulse
# ---------------------------------------------------------------------------
def generate_divider_svg() -> str:
    return """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 26" width="100%" height="26" fill="none">
  <defs>
    <linearGradient id="divSweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2F80ED" stop-opacity="0" />
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.85" />
      <stop offset="100%" stop-color="#2F80ED" stop-opacity="0" />
    </linearGradient>
  </defs>
  <line x1="8" y1="13" x2="872" y2="13" stroke="#222630" stroke-width="1" />
  <path d="M 8 7 V 19 M 14 13 H 2" stroke="#334155" stroke-width="1" />
  <path d="M 872 7 V 19 M 878 13 H 866" stroke="#334155" stroke-width="1" />

  <!-- Animated pass beam along halfway line -->
  <rect x="20" y="12" width="76" height="2" rx="1" fill="url(#divSweep)">
    <animate attributeName="x" values="16;788" dur="5.2s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="0;1;1;0" keyTimes="0;0.12;0.88;1" dur="5.2s" repeatCount="indefinite" />
  </rect>

  <!-- Center Circle & Spot -->
  <circle cx="440" cy="13" r="9" fill="#0A0A0C" stroke="#253344" stroke-width="1.2" />
  <circle cx="440" cy="13" r="2.2" fill="#2F80ED">
    <animate attributeName="r" values="2;3.2;2" dur="3s" repeatCount="indefinite" />
    <animate attributeName="opacity" values="1;0.45;1" dur="3s" repeatCount="indefinite" />
  </circle>
</svg>"""


# ---------------------------------------------------------------------------
# Activity 01: Football Pitch Contribution Heatmap (53 x 7 Matrix)
# ---------------------------------------------------------------------------
def generate_pitch_heatmap_svg(telemetry: dict) -> str:
    total_weeks = max(telemetry.get("total_weeks", 53), 1)
    active_cells = telemetry.get("active_cells", [])
    total_contribs = telemetry.get("total_contributions", 0)
    active_days = telemetry.get("active_days", 0)
    peak = telemetry.get("peak_day", {"label": "-", "count": 0})
    top_month = telemetry.get("top_month", {"label": "-", "count": 0})
    window_label = telemetry.get("window_label", "53-WEEK WINDOW")
    weekday_totals = telemetry.get("weekday_totals", [])

    # Pitch bounds inside 880x370 card
    px, py, pw, ph = 34.0, 74.0, 600.0, 224.0
    x_start = px + 14.0
    col_step = (pw - 28.0) / max(total_weeks - 1, 1)
    y_start = py + 18.0
    row_step = (ph - 36.0) / 6.0

    # 12 mowing stripes across pitch
    stripe_w = pw / 12.0
    stripes_xml = "\n".join(
        f'      <rect x="{px + i * stripe_w:.1f}" y="{py:.1f}" width="{stripe_w + 0.5:.1f}" height="{ph:.1f}" fill="{"#0B1016" if i % 2 == 0 else "#0E141C"}" />'
        for i in range(12)
    )

    # Subtle background turf grid dots for all 53 x 7 slots
    active_lookup = {(c["week"], c["row"]): c for c in active_cells}
    grid_dots_xml = []
    for w in range(total_weeks):
        for r in range(7):
            if (w, r) not in active_lookup:
                cx = x_start + w * col_step
                cy = y_start + r * row_step
                grid_dots_xml.append(
                    f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="1.35" fill="#1E2836" opacity="0.65" />'
                )

    # Thermal heatmap blobs + crisp tactical nodes
    heat_blobs_xml = []
    heat_nodes_xml = []
    pulse_rings_xml = []

    def thermal_style(count: int, level: int) -> tuple[str, str, float, float]:
        if count >= 15:
            return ("#EF4444", "#F97316", 42.0, 0.92)
        if count >= 6 or level == 4:
            return ("#F97316", "#F59E0B", 26.0, 0.74)
        if count >= 3 or level == 3:
            return ("#F59E0B", "#10B981", 21.0, 0.64)
        if count >= 2 or level == 2:
            return ("#10B981", "#38BDF8", 17.0, 0.56)
        return ("#2F80ED", "#38BDF8", 14.0, 0.50)

    # Sort so hotter blobs paint on top
    sorted_active = sorted(active_cells, key=lambda c: c.get("count", 0))
    for idx, cell in enumerate(sorted_active):
        w = cell["week"]
        r = cell["row"]
        count = cell.get("count", 1)
        level = cell.get("level", 1)
        cx = x_start + w * col_step
        cy = y_start + r * row_step
        outer_col, inner_col, rad, op = thermal_style(count, level)

        heat_blobs_xml.append(
            f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad:.1f}" fill="{outer_col}" fill-opacity="{op:.2f}" />'
        )
        if count >= 15:
            heat_blobs_xml.append(
                f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad * 0.58:.1f}" fill="#F97316" fill-opacity="0.88" />'
            )
            heat_blobs_xml.append(
                f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad * 0.28:.1f}" fill="#FACC15" fill-opacity="0.82" />'
            )
        elif count >= 4:
            heat_blobs_xml.append(
                f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{rad * 0.50:.1f}" fill="{inner_col}" fill-opacity="0.76" />'
            )

        node_r = 5.5 if count >= 15 else (4.0 if count >= 4 else 3.1)
        node_fill = "#EF4444" if count >= 15 else inner_col
        heat_nodes_xml.append(
            f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{node_r:.1f}" fill="{node_fill}" stroke="#090C11" stroke-width="1.1" />'
        )
        if count >= 15:
            heat_nodes_xml.append(
                f'    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="2.1" fill="#FEF08A" />'
            )

        # Sonar pulse on notable matchdays (>= 5 commits)
        if count >= 5:
            delay = (idx % 4) * 0.45
            max_r = 22 if count >= 15 else 14
            pulse_rings_xml.append(
                f"""    <circle cx="{cx:.1f}" cy="{cy:.1f}" r="{node_r:.1f}" stroke="{outer_col}" stroke-width="1.3" fill="none">
      <animate attributeName="r" values="{node_r:.1f};{max_r};{node_r:.1f}" dur="3.2s" begin="{delay:.2f}s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.9;0;0.9" dur="3.2s" begin="{delay:.2f}s" repeatCount="indefinite" />
    </circle>"""
            )

    # Attacking trajectory path connecting key season bursts across the pitch
    key_clusters = []
    for target_w in (11, 32, 40, 52):
        matches = [c for c in active_cells if c["week"] == target_w]
        if matches:
            best = max(matches, key=lambda m: m["count"])
            key_clusters.append((x_start + best["week"] * col_step, y_start + best["row"] * row_step))
    if len(key_clusters) >= 2:
        pts = " ".join(f"{'M' if i == 0 else 'L'} {x:.1f} {y:.1f}" for i, (x, y) in enumerate(key_clusters))
        trajectory_xml = f"""    <path d="{pts}" stroke="#38BDF8" stroke-opacity="0.32" stroke-width="1.2" stroke-dasharray="3 3" />
    <circle cx="0" cy="0" r="2.6" fill="#F5F5F7" filter="url(#softGlow)">
      <animateMotion dur="6.8s" repeatCount="indefinite" path="{pts}" />
    </circle>"""
    else:
        trajectory_xml = ""

    # Peak callout badge inside pitch (placed cleanly above/below node with dark badge)
    peak_callout = ""
    if active_cells:
        p_cell = max(active_cells, key=lambda c: c.get("count", 0))
        pcx = x_start + p_cell["week"] * col_step
        pcy = y_start + p_cell["row"] * row_step
        box_w = 104.0
        box_x = min(max(pcx - box_w - 10, px + 8), px + pw - box_w - 8)
        box_y = max(py + 6, pcy - 28) if pcy > py + 36 else pcy + 12
        peak_callout = (
            f'    <rect x="{box_x:.1f}" y="{box_y:.1f}" width="{box_w}" height="17" rx="3.5" fill="#0A0D13" fill-opacity="0.92" stroke="#EF4444" stroke-opacity="0.75" stroke-width="0.9" />\n'
            f'    <text x="{box_x + box_w / 2:.1f}" y="{box_y + 11.5:.1f}" text-anchor="middle" '
            f'fill="#FDE047" font-family="\'Geist Mono\', monospace" font-size="8" font-weight="700">'
            f'PEAK: {p_cell["count"]} ({peak["label"]})</text>'
        )

    # Right sidebar 7-channel (Sun..Sat) distribution bars
    max_wd = max((v for _, v in weekday_totals), default=1) or 1
    wd_bars_xml = []
    for idx, (dname, dval) in enumerate(weekday_totals):
        ry = 196 + idx * 14.5
        bw = max((dval / max_wd) * 86.0, 2.0) if dval > 0 else 2.0
        bar_col = "#EF4444" if dval == max_wd else ("#2F80ED" if dval >= 10 else "#38BDF8")
        wd_bars_xml.append(
            f'    <text x="668" y="{ry + 7:.1f}" fill="#8E96A4" font-family="\'Geist Mono\', monospace" font-size="8">{dname}</text>\n'
            f'    <rect x="698" y="{ry:.1f}" width="86" height="7" rx="2" fill="#181E29" />\n'
            f'    <rect x="698" y="{ry:.1f}" width="{bw:.1f}" height="7" rx="2" fill="{bar_col}" />\n'
            f'    <text x="840" y="{ry + 7:.1f}" text-anchor="end" fill="#CBD5E1" font-family="\'Geist Mono\', monospace" font-size="8">{dval}</text>'
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 370" width="100%" height="370" fill="none">
  <defs>
    <clipPath id="pitchClip">
      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" />
    </clipPath>
    <linearGradient id="cardFrame" x1="0" y1="0" x2="880" y2="370" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#0E1117" />
      <stop offset="100%" stop-color="#0A0C11" />
    </linearGradient>
    <linearGradient id="varSweep" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#38BDF8" stop-opacity="0" />
      <stop offset="50%" stop-color="#38BDF8" stop-opacity="0.16" />
      <stop offset="100%" stop-color="#38BDF8" stop-opacity="0" />
    </linearGradient>
    <filter id="heatBlur" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="11" />
    </filter>
    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5" result="b" />
      <feMerge>
        <feMergeNode in="b" />
        <feMergeNode in="SourceGraphic" />
      </feMerge>
    </filter>
  </defs>

  <rect x="1" y="1" width="878" height="368" rx="10" fill="url(#cardFrame)" stroke="#222630" stroke-width="1.2" />

  <!-- Header -->
  <g transform="translate(34, 28)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="10" font-weight="600" letter-spacing="1.2">OPTICS // PITCH CONTRIBUTION HEATMAP</text>
    <text x="0" y="21" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="16" font-weight="700">Season Activity &amp; Tactical Zone Intensity</text>
  </g>

  <g transform="translate(620, 22)">
    <rect x="0" y="0" width="234" height="22" rx="4" fill="#121620" stroke="#222834" stroke-width="1" />
    <circle cx="13" cy="11" r="3" fill="#10B981">
      <animate attributeName="opacity" values="1;0.35;1" dur="2.2s" repeatCount="indefinite" />
    </circle>
    <text x="23" y="14.5" fill="#CBD5E1" font-family="'Geist Mono', monospace" font-size="9" font-weight="600">{total_contribs} TOUCHES · {window_label}</text>
  </g>

  <!-- Tactical Zone Headers above Pitch -->
  <g font-family="'Geist Mono', monospace" font-size="8.5" font-weight="600" fill="#525866">
    <text x="134" y="66" text-anchor="middle">DEFENSIVE THIRD (DEC–MAR)</text>
    <text x="334" y="66" text-anchor="middle">MIDFIELD ENGINE (APR–AUG)</text>
    <text x="534" y="66" text-anchor="middle" fill="#64748B">FINAL THIRD / BOX (SEP–DEC)</text>
  </g>

  <!-- Pitch Canvas -->
  <g clip-path="url(#pitchClip)">
{stripes_xml}
    <!-- Third Zone Dividers -->
    <line x1="234" y1="{py}" x2="234" y2="{py + ph}" stroke="#1E293B" stroke-width="0.8" stroke-dasharray="3 4" />
    <line x1="434" y1="{py}" x2="434" y2="{py + ph}" stroke="#1E293B" stroke-width="0.8" stroke-dasharray="3 4" />

    <!-- FIFA Pitch Chalk Markings -->
    <line x1="334" y1="{py}" x2="334" y2="{py + ph}" stroke="#243344" stroke-width="1.2" />
    <circle cx="334" cy="186" r="36" stroke="#243344" stroke-width="1.2" />
    <circle cx="334" cy="186" r="2.5" fill="#334155" />

    <!-- Left Box -->
    <rect x="34" y="118" width="82" height="136" stroke="#243344" stroke-width="1.2" />
    <rect x="34" y="150" width="28" height="72" stroke="#243344" stroke-width="1.2" />
    <circle cx="92" cy="186" r="2" fill="#334155" />
    <path d="M 116 153 A 35 35 0 0 1 116 219" stroke="#243344" stroke-width="1.2" />

    <!-- Right Attacking Box -->
    <rect x="552" y="118" width="82" height="136" stroke="#243344" stroke-width="1.2" />
    <rect x="606" y="150" width="28" height="72" stroke="#243344" stroke-width="1.2" />
    <circle cx="576" cy="186" r="2" fill="#334155" />
    <path d="M 552 153 A 35 35 0 0 0 552 219" stroke="#243344" stroke-width="1.2" />

    <!-- Corner Arcs -->
    <path d="M 34 82 A 8 8 0 0 0 42 74" stroke="#243344" stroke-width="1" />
    <path d="M 42 298 A 8 8 0 0 0 34 290" stroke="#243344" stroke-width="1" />
    <path d="M 626 74 A 8 8 0 0 0 634 82" stroke="#243344" stroke-width="1" />
    <path d="M 634 290 A 8 8 0 0 0 626 298" stroke="#243344" stroke-width="1" />

    <!-- Inactive Matrix Turf Dots -->
{chr(10).join(grid_dots_xml)}

    <!-- Thermal Heatmap Blur Layer -->
    <g filter="url(#heatBlur)">
{chr(10).join(heat_blobs_xml)}
    </g>

    <!-- Animated VAR Tactical Scanline -->
    <rect x="34" y="{py}" width="44" height="{ph}" fill="url(#varSweep)">
      <animate attributeName="x" values="0;634" dur="8.5s" repeatCount="indefinite" />
    </rect>
  </g>

  <!-- Outer Pitch Touchline & Goals -->
  <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="6" stroke="#2B3B4E" stroke-width="1.4" />
  <rect x="26" y="158" width="8" height="56" rx="1" stroke="#2B3B4E" stroke-width="1.2" />
  <rect x="634" y="158" width="8" height="56" rx="1" stroke="#2B3B4E" stroke-width="1.2" />

  <!-- Attack Progression Vector, Active Nodes & Peak Callout -->
  <g>
{trajectory_xml}
{chr(10).join(pulse_rings_xml)}
{chr(10).join(heat_nodes_xml)}
{peak_callout}
  </g>

  <!-- Right Sidebar: Season KPI & Day-of-Week Pitch Channel Split -->
  <g>
    <rect x="652" y="74" width="202" height="224" rx="8" fill="#11151E" stroke="#222834" stroke-width="1" />
    <text x="668" y="94" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="9" font-weight="600" letter-spacing="1">MATCH REPORT</text>

    <text x="668" y="121" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="22" font-weight="700">{total_contribs}</text>
    <text x="708" y="116" fill="#8E96A4" font-family="'Geist Mono', monospace" font-size="8.5">TOTAL PUBLIC</text>
    <text x="708" y="127" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">CONTRIBUTIONS</text>

    <text x="668" y="152" fill="#38BDF8" font-family="'Geist', 'Inter', sans-serif" font-size="16" font-weight="700">{active_days}</text>
    <text x="668" y="164" fill="#64748B" font-family="'Geist Mono', monospace" font-size="8">MATCHDAYS</text>

    <text x="752" y="152" fill="#EF4444" font-family="'Geist', 'Inter', sans-serif" font-size="16" font-weight="700">{peak["count"]}</text>
    <text x="752" y="164" fill="#64748B" font-family="'Geist Mono', monospace" font-size="8">PEAK ({peak["label"]})</text>

    <line x1="668" y1="173" x2="840" y2="173" stroke="#1E2430" stroke-width="1" />
    <text x="668" y="187" fill="#525866" font-family="'Geist Mono', monospace" font-size="8" font-weight="600">PITCH CHANNELS (DAY)</text>

{chr(10).join(wd_bars_xml)}
  </g>

  <!-- Bottom Footer & Thermal Intensity Scale -->
  <g font-family="'Geist Mono', monospace" font-size="8.5">
    <text x="34" y="340" fill="#525866">TOP MONTH: <tspan fill="#CBD5E1">{top_month["label"]} ({top_month["count"]})</tspan>  ·  SOURCE: GITHUB PUBLIC CONTRIBUTIONS</text>

    <g transform="translate(596, 332)">
      <text x="0" y="8" fill="#64748B">THERMAL</text>
      <circle cx="52" cy="5" r="3.5" fill="#1E2836" />
      <text x="60" y="8" fill="#64748B">0</text>
      <circle cx="80" cy="5" r="4" fill="#2F80ED" />
      <text x="89" y="8" fill="#94A3B8">LOW</text>
      <circle cx="122" cy="5" r="4" fill="#10B981" />
      <text x="131" y="8" fill="#94A3B8">BUILD</text>
      <circle cx="174" cy="5" r="4" fill="#F59E0B" />
      <text x="183" y="8" fill="#94A3B8">HOT</text>
      <circle cx="216" cy="5" r="4.5" fill="#EF4444" />
      <text x="225" y="8" fill="#FDE047" font-weight="600">PEAK</text>
    </g>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# Activity 02: Latest Language Share ("Possession Split")
# ---------------------------------------------------------------------------
def generate_languages_card_svg(telemetry: dict) -> str:
    langs = telemetry.get("languages", [])
    orig_repos = telemetry.get("original_repos", 7)
    total_mb = telemetry.get("total_bytes", 0) / 1_000_000.0

    # Composite stacked possession bar (total width 386)
    # Full widths are rendered by default so bars never look empty at t=0,
    # while a subtle pulse + broadcast sheen animates across the bar.
    bar_x = 22.0
    total_w = 386.0
    gap = 2.0
    usable_w = total_w - gap * max(len(langs) - 1, 0)
    seg_xml = []
    cur_x = bar_x
    for i, lang in enumerate(langs):
        w = max((lang["pct"] / 100.0) * usable_w, 4.0)
        if i == len(langs) - 1:
            w = max((bar_x + total_w) - cur_x, 4.0)
        rx = ' rx="3"' if i in (0, len(langs) - 1) else ""
        seg_xml.append(
            f'    <rect x="{cur_x:.1f}" y="68" width="{w:.1f}" height="10"{rx} fill="{lang["color"]}">\n'
            f'      <animate attributeName="fill-opacity" values="0.92;1;0.92" dur="3.4s" begin="{i * 0.25:.2f}s" repeatCount="indefinite" />\n'
            f'    </rect>'
        )
        cur_x += w + gap

    short_names = {
        "Web (HTML/CSS/JS)": "Web Stack",
    }
    short_notes = {
        "Kotlin": "ArrowJam +2",
        "TypeScript": "BracketX Web",
        "Web (HTML/CSS/JS)": "Portfolio UI",
        "PLpgSQL": "Supabase RLS",
        "Python": "MinimalPlayer",
    }

    # Language stat rows (5 cleanly spaced columns: label | bar | pct | repo tag)
    rows_xml = []
    for i, lang in enumerate(langs):
        ry = 102 + i * 24
        mini_w = max((lang["pct"] / 100.0) * 124.0, 5.0)
        disp_name = short_names.get(lang["name"], lang["name"]).replace("&", "&amp;")
        disp_note = short_notes.get(lang["name"], lang["note"]).replace("&", "&amp;")
        if len(disp_note) > 15:
            disp_note = disp_note[:14] + "…"
        rows_xml.append(
            f"""  <g transform="translate(22, {ry})">
    <circle cx="4" cy="-3.5" r="3.5" fill="{lang["color"]}" />
    <text x="15" y="0" fill="#F5F5F7" font-family="'Geist Mono', monospace" font-size="10" font-weight="600">{disp_name}</text>
    <rect x="108" y="-7" width="124" height="6" rx="3" fill="#181E2A" />
    <rect x="108" y="-7" width="{mini_w:.1f}" height="6" rx="3" fill="{lang["color"]}">
      <animate attributeName="fill-opacity" values="0.88;1;0.88" dur="3.2s" begin="{i * 0.2:.2f}s" repeatCount="indefinite" />
    </rect>
    <text x="242" y="0" fill="#CBD5E1" font-family="'Geist Mono', monospace" font-size="9.5" font-weight="600">{lang["pct"]:.1f}%</text>
    <text x="386" y="0" text-anchor="end" fill="#64748B" font-family="'Geist Mono', monospace" font-size="8.5">{disp_note}</text>
  </g>"""
        )

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 245" width="100%" height="245" fill="none">
  <defs>
    <linearGradient id="langBg" x1="0" y1="0" x2="430" y2="245" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#11141C" />
      <stop offset="100%" stop-color="#0B0D13" />
    </linearGradient>
    <linearGradient id="sheenGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0" />
      <stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.3" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </linearGradient>
    <clipPath id="possClip">
      <rect x="22" y="68" width="386" height="10" rx="5" />
    </clipPath>
  </defs>

  <rect x="1" y="1" width="428" height="243" rx="8" fill="url(#langBg)" stroke="#222630" stroke-width="1" />

  <g transform="translate(22, 26)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="9.5" font-weight="600" letter-spacing="1.1">POSSESSION SPLIT // {orig_repos} ORIGINAL REPOS</text>
    <text x="0" y="22" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="15.5" font-weight="700">Latest Language Share</text>
  </g>

  <!-- Possession Split Track -->
  <rect x="22" y="68" width="386" height="10" rx="5" fill="#181E29" />
  <g clip-path="url(#possClip)">
{chr(10).join(seg_xml)}
    <rect x="-80" y="68" width="80" height="10" fill="url(#sheenGrad)">
      <animate attributeName="x" values="-80;440" dur="3.8s" repeatCount="indefinite" />
    </rect>
  </g>

  <!-- Language Rows -->
{chr(10).join(rows_xml)}

  <!-- Footer -->
  <g transform="translate(22, 228)">
    <text x="0" y="0" fill="#525866" font-family="'Geist Mono', monospace" font-size="8.5">METRIC::GITHUB_API · {total_mb:.2f} MB ANALYZED (EXCL. FORKS)</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# Activity 03: Season Form & Momentum Sparkline
# ---------------------------------------------------------------------------
def generate_activity_card_svg(telemetry: dict) -> str:
    active_repos = telemetry.get("active_repos_label", "BracketX · ArrowJam").replace("&", "&amp;")
    last_match = telemetry.get("last_match_label", "Dec 07, 2026")
    peak_cnt = telemetry.get("peak_day", {}).get("count", 35)
    total_contribs = telemetry.get("total_contributions", 83)
    public_repos = telemetry.get("public_repos", 8)
    m_series = telemetry.get("monthly_series", [])

    # Build sparkline coordinates inside x=26..404, y=156..202
    sx0, sx1 = 26.0, 404.0
    sy_top, sy_bot = 154.0, 202.0
    max_val = max((v for _, _, v in m_series), default=1) or 1
    n = max(len(m_series) - 1, 1)

    pts = []
    for i, (_, lbl, val) in enumerate(m_series):
        x = sx0 + (i / n) * (sx1 - sx0)
        y = sy_bot - (val / max_val) * (sy_bot - sy_top)
        pts.append((x, y, lbl, val))

    poly_str = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    area_d = f"M {sx0:.1f} {sy_bot:.1f} " + " ".join(f"L {x:.1f} {y:.1f}" for x, y, _, _ in pts) + f" L {sx1:.1f} {sy_bot:.1f} Z"
    path_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y, _, _ in pts)

    # Highlight non-zero dots and selected axis labels
    dots_xml = []
    for i, (x, y, lbl, val) in enumerate(pts):
        if val > 0:
            col = "#EF4444" if val == max_val else ("#F59E0B" if val >= 20 else "#38BDF8")
            r = 3.5 if val == max_val else 2.5
            dots_xml.append(f'    <circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" />')
        if i in (0, 3, 6, 9, len(pts) - 1):
            dots_xml.append(
                f'    <text x="{x:.1f}" y="213" text-anchor="{"start" if i == 0 else ("end" if i == len(pts) - 1 else "middle")}" '
                f'fill="#525866" font-family="\'Geist Mono\', monospace" font-size="7.5">{lbl}</text>'
            )

    last_x, last_y, _, _ = pts[-1] if pts else (sx1, sy_top, "", 0)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 430 245" width="100%" height="245" fill="none">
  <defs>
    <linearGradient id="cadBg" x1="0" y1="0" x2="430" y2="245" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#11141C" />
      <stop offset="100%" stop-color="#0B0D13" />
    </linearGradient>
    <linearGradient id="sparkFill" x1="0" y1="154" x2="0" y2="204" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#2F80ED" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#2F80ED" stop-opacity="0" />
    </linearGradient>
    <style>
      .spark-line {{
        stroke-dasharray: 520;
        stroke-dashoffset: 0;
        animation: drawSpark 4.8s ease-in-out infinite;
      }}
      @keyframes drawSpark {{
        0% {{ stroke-dashoffset: 0; opacity: 1; }}
        55% {{ stroke-dashoffset: 0; opacity: 1; }}
        72% {{ stroke-dashoffset: 520; opacity: 0.45; }}
        96% {{ stroke-dashoffset: 0; opacity: 1; }}
        100% {{ stroke-dashoffset: 0; opacity: 1; }}
      }}
      @media (prefers-reduced-motion: reduce) {{
        .spark-line {{ animation: none; stroke-dashoffset: 0; opacity: 1; }}
      }}
    </style>
  </defs>

  <rect x="1" y="1" width="428" height="243" rx="8" fill="url(#cadBg)" stroke="#222630" stroke-width="1" />

  <g transform="translate(22, 26)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="9.5" font-weight="600" letter-spacing="1.1">MATCH FORM // SEASON TELEMETRY</text>
    <text x="0" y="22" fill="#F5F5F7" font-family="'Geist', 'Inter', sans-serif" font-size="15.5" font-weight="700">Active Squad &amp; Momentum</text>
  </g>

  <!-- Tactical Form Rows -->
  <g transform="translate(22, 72)" font-family="'Geist Mono', monospace" font-size="10">
    <text x="0" y="0" fill="#8E96A4">IN FORM</text>
    <text x="112" y="0" fill="#F5F5F7" font-weight="600">{active_repos}</text>
    <rect x="322" y="-11" width="64" height="16" rx="3" fill="#10B981" fill-opacity="0.14" stroke="#10B981" stroke-width="0.8" />
    <circle cx="332" cy="-3" r="2.2" fill="#10B981">
      <animate attributeName="opacity" values="1;0.3;1" dur="2s" repeatCount="indefinite" />
    </circle>
    <text x="360" y="0" text-anchor="middle" fill="#10B981" font-size="8.5" font-weight="600">IN PLAY</text>

    <text x="0" y="24" fill="#8E96A4">LAST MATCH</text>
    <text x="112" y="24" fill="#CBD5E1">{last_match}</text>
    <text x="386" y="24" text-anchor="end" fill="#F59E0B" font-size="9.5" font-weight="600">{peak_cnt} COMMITS</text>

    <text x="0" y="48" fill="#8E96A4">TACTICS</text>
    <text x="112" y="48" fill="#CBD5E1">Kotlin · Compose · TS · Supabase</text>
  </g>

  <!-- Momentum Area Chart -->
  <g>
    <text x="22" y="144" fill="#525866" font-family="'Geist Mono', monospace" font-size="8" font-weight="600">MONTHLY OUTPUT MOMENTUM (13M)</text>
    <line x1="26" y1="202" x2="404" y2="202" stroke="#1E2532" stroke-width="1" />
    <path d="{area_d}" fill="url(#sparkFill)" />
    <polyline points="{poly_str}" stroke="#1E3A5F" stroke-width="1.4" />
    <path d="{path_d}" stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" class="spark-line" />
{chr(10).join(dots_xml)}
    <!-- Pulsing Peak Beacon -->
    <circle cx="{last_x:.1f}" cy="{last_y:.1f}" r="4" stroke="#EF4444" stroke-width="1.2">
      <animate attributeName="r" values="4;11;4" dur="2.5s" repeatCount="indefinite" />
      <animate attributeName="opacity" values="0.9;0;0.9" dur="2.5s" repeatCount="indefinite" />
    </circle>
  </g>

  <!-- Footer -->
  <g transform="translate(22, 228)">
    <text x="0" y="0" fill="#525866" font-family="'Geist Mono', monospace" font-size="8.5">{total_contribs} PUBLIC COMMITS · {public_repos} REPOS · BUILD 200 OK</text>
  </g>
</svg>"""


# ---------------------------------------------------------------------------
# Project Showcase Match Cards (880 x 156, Animated Tactical Diagrams)
# ---------------------------------------------------------------------------
def generate_project_card_svg(
    number: str,
    name: str,
    category: str,
    desc: str,
    tags: list[str],
    is_flagship: bool = False,
) -> str:
    card_bg = "#121620" if is_flagship else "#0E1118"
    border_col = "#2F80ED" if is_flagship else "#222630"
    stroke_w = "1.4" if is_flagship else "1"

    clean_cat = category.replace("&", "&amp;")
    clean_desc = desc.replace("&", "&amp;")
    clean_name = name.replace("&", "&amp;")

    tag_pills = []
    x_off = 28.0
    for tag in tags:
        pill_w = len(tag) * 6.8 + 16
        tag_pills.append(
            f'    <rect x="{x_off:.1f}" y="112" width="{pill_w:.1f}" height="21" rx="3.5" fill="#151A25" stroke="#252C3B" stroke-width="1" />\n'
            f'    <text x="{x_off + pill_w / 2:.1f}" y="126" text-anchor="middle" fill="#94A3B8" font-family="\'Geist Mono\', monospace" font-size="8.5" font-weight="600">{tag}</text>'
        )
        x_off += pill_w + 8

    visual_svg = ""
    if "BRACKETX" in name:
        visual_svg = """
  <!-- Animated Knockout Cup Bracket -->
  <g transform="translate(642, 20)">
    <rect x="0" y="0" width="210" height="116" rx="6" fill="#090C11" stroke="#222938" stroke-width="1.2" />
    <!-- QF Lines -->
    <path d="M 16 24 H 46 V 42 H 16" stroke="#334155" stroke-width="1.4" />
    <path d="M 16 24 H 46 V 33 H 84" stroke="#2F80ED" stroke-width="1.6" />
    <path d="M 16 74 H 46 V 92 H 16" stroke="#334155" stroke-width="1.4" />
    <path d="M 16 92 H 46 V 83 H 84" stroke="#2F80ED" stroke-width="1.6" />
    <!-- SF to Final -->
    <path d="M 84 33 V 83" stroke="#2F80ED" stroke-width="1.6" />
    <path d="M 84 58 H 126" stroke="#38BDF8" stroke-width="2" />
    <!-- Animated progression pulse along bracket path -->
    <circle cx="0" cy="0" r="3" fill="#38BDF8">
      <animateMotion dur="3.4s" repeatCount="indefinite" path="M 16 24 H 46 V 33 H 84 V 58 H 126" />
    </circle>
    <!-- Trophy Box -->
    <rect x="130" y="34" width="64" height="48" rx="5" fill="#111622" stroke="#2F80ED" stroke-width="1.3" />
    <path d="M 152 46 H 172 V 54 C 172 59 167 62 162 62 C 157 62 152 59 152 54 Z" fill="#2F80ED" fill-opacity="0.22" stroke="#38BDF8" stroke-width="1.2" />
    <line x1="162" y1="62" x2="162" y2="69" stroke="#38BDF8" stroke-width="1.2" />
    <line x1="155" y1="69" x2="169" y2="69" stroke="#38BDF8" stroke-width="1.2" />
    <circle cx="162" cy="52" r="2" fill="#10B981">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite" />
    </circle>
    <text x="105" y="106" text-anchor="middle" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">CUP DRAW ENGINE · LIVE SYNC</text>
  </g>"""
    elif "ARROW JAM" in name:
        visual_svg = """
  <!-- Animated Tactile Arrow Escape Grid -->
  <g transform="translate(642, 20)">
    <rect x="0" y="0" width="210" height="116" rx="6" fill="#090C11" stroke="#222938" stroke-width="1.2" />
    <!-- Subtle 3x3 Puzzle Grid -->
    <line x1="70" y1="14" x2="70" y2="86" stroke="#19202C" stroke-width="1" />
    <line x1="140" y1="14" x2="140" y2="86" stroke="#19202C" stroke-width="1" />
    <line x1="22" y1="38" x2="188" y2="38" stroke="#19202C" stroke-width="1" />
    <line x1="22" y1="62" x2="188" y2="62" stroke="#19202C" stroke-width="1" />

    <!-- Static Interlocking Arrows -->
    <g stroke="#475569" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 46 66 V 80 M 41 75 L 46 80 L 51 75" />
      <path d="M 105 20 V 34 M 100 25 L 105 20 L 110 25" />
    </g>

    <!-- Dashed Trajectory Sightline -->
    <line x1="46" y1="26" x2="174" y2="26" stroke="#2F80ED" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3 3" />
    <!-- Animated Escaping Arrow 1 (Right dash) -->
    <g stroke="#38BDF8" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 32 26 H 52 M 46 21 L 52 26 L 46 31">
        <animateTransform attributeName="transform" type="translate" values="0,0; 124,0; 124,0; 0,0" keyTimes="0; 0.45; 0.75; 1" dur="3.4s" repeatCount="indefinite" />
        <animate attributeName="opacity" values="1; 1; 0.15; 1" keyTimes="0; 0.45; 0.75; 1" dur="3.4s" repeatCount="indefinite" />
      </path>
    </g>

    <!-- Animated Escaping Arrow 2 (Left dash) -->
    <line x1="168" y1="50" x2="34" y2="50" stroke="#10B981" stroke-opacity="0.35" stroke-width="1.2" stroke-dasharray="3 3" />
    <g stroke="#10B981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 164 50 H 144 M 150 45 L 144 50 L 150 55">
        <animateTransform attributeName="transform" type="translate" values="0,0; 0,0; -112,0; 0,0" keyTimes="0; 0.25; 0.72; 1" dur="3.4s" repeatCount="indefinite" />
      </path>
    </g>

    <text x="105" y="106" text-anchor="middle" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">SPATIAL PUZZLE · COMPOSE CANVAS</text>
  </g>"""
    elif "ANNOTA" in name:
        visual_svg = """
  <!-- Animated PDF Workspace & Vector Highlight -->
  <g transform="translate(642, 20)">
    <rect x="0" y="0" width="210" height="116" rx="6" fill="#090C11" stroke="#2F80ED" stroke-opacity="0.65" stroke-width="1.2" />
    <!-- Document Sheet -->
    <rect x="26" y="12" width="114" height="78" rx="3" fill="#0E131D" stroke="#253244" stroke-width="1" />
    <line x1="38" y1="24" x2="84" y2="24" stroke="#2F80ED" stroke-width="2" />
    <line x1="38" y1="35" x2="128" y2="35" stroke="#242E3D" stroke-width="1.5" />
    <line x1="38" y1="45" x2="128" y2="45" stroke="#242E3D" stroke-width="1.5" />
    <!-- Animated Highlight Bar -->
    <rect x="36" y="52" width="84" height="12" rx="2" fill="#2F80ED" fill-opacity="0.2" stroke="#38BDF8" stroke-width="1">
      <animate attributeName="width" values="10;84;84;10" keyTimes="0;0.45;0.85;1" dur="4s" repeatCount="indefinite" />
    </rect>
    <line x1="38" y1="74" x2="106" y2="74" stroke="#242E3D" stroke-width="1.5" />

    <!-- Margin Note Card -->
    <rect x="148" y="44" width="42" height="28" rx="3" fill="#131926" stroke="#10B981" stroke-width="1" />
    <line x1="154" y1="54" x2="184" y2="54" stroke="#10B981" stroke-width="1.2" />
    <line x1="154" y1="62" x2="176" y2="62" stroke="#64748B" stroke-width="1.2" />
    <line x1="120" y1="58" x2="148" y2="58" stroke="#10B981" stroke-dasharray="2 2" stroke-width="1" />

    <text x="105" y="106" text-anchor="middle" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">OFFLINE-FIRST · VECTOR PDF</text>
  </g>"""
    else:
        visual_svg = """
  <!-- Animated Tactical Formation Web Canvas -->
  <g transform="translate(642, 20)">
    <rect x="0" y="0" width="210" height="116" rx="6" fill="#090C11" stroke="#222938" stroke-width="1.2" />
    <line x1="0" y1="20" x2="210" y2="20" stroke="#1B2230" stroke-width="1" />
    <circle cx="12" cy="10" r="2.2" fill="#334155" />
    <circle cx="21" cy="10" r="2.2" fill="#334155" />
    <circle cx="30" cy="10" r="2.2" fill="#334155" />

    <!-- Formation Node Mesh -->
    <line x1="48" y1="42" x2="105" y2="58" stroke="#253244" stroke-width="1.2" />
    <line x1="162" y1="42" x2="105" y2="58" stroke="#253244" stroke-width="1.2" />
    <line x1="105" y1="58" x2="105" y2="86" stroke="#253244" stroke-width="1.2" />
    <circle cx="48" cy="42" r="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1" />
    <circle cx="162" cy="42" r="4" fill="#1E293B" stroke="#38BDF8" stroke-width="1" />
    <circle cx="105" cy="86" r="4" fill="#1E293B" stroke="#10B981" stroke-width="1" />

    <circle cx="105" cy="58" r="11" fill="#111622" stroke="#2F80ED" stroke-width="1.2">
      <animate attributeName="r" values="10;14;10" dur="3s" repeatCount="indefinite" />
      <animate attributeName="stroke-opacity" values="1;0.35;1" dur="3s" repeatCount="indefinite" />
    </circle>
    <circle cx="105" cy="58" r="4" fill="#2F80ED" />

    <!-- Traveling Packet -->
    <circle cx="0" cy="0" r="2.5" fill="#38BDF8">
      <animateMotion dur="4.2s" repeatCount="indefinite" path="M 48 42 L 105 58 L 162 42 L 105 58 L 105 86 Z" />
    </circle>

    <text x="105" y="106" text-anchor="middle" fill="#525866" font-family="'Geist Mono', monospace" font-size="8">DESIGN TOKENS · VANILLA WEB</text>
  </g>"""

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 156" width="100%" height="156" fill="none">
  <rect x="1" y="1" width="878" height="154" rx="8" fill="{card_bg}" stroke="{border_col}" stroke-width="{stroke_w}" />

  <g transform="translate(28, 30)">
    <text x="0" y="0" fill="#2F80ED" font-family="'Geist Mono', monospace" font-size="10.5" font-weight="600" letter-spacing="1.1">{number} / {clean_cat}</text>
  </g>

  <g transform="translate(28, 58)">
    <text x="0" y="0" fill="#F5F5F7" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="22" font-weight="700" letter-spacing="-0.3">{clean_name}</text>
  </g>

  <g transform="translate(28, 86)">
    <text x="0" y="0" fill="#8E96A4" font-family="'Geist', 'Inter', -apple-system, sans-serif" font-size="13" font-weight="400">{clean_desc}</text>
  </g>

  <g>
{chr(10).join(tag_pills)}
  </g>
{visual_svg}
</svg>"""


# ---------------------------------------------------------------------------
# Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    parser = argparse.ArgumentParser(description="Generate SVG assets for stackbyRoy profile README.")
    parser.add_argument("--fetch", action="store_true", help="Fetch latest live data from GitHub API & contributions graph.")
    args = parser.parse_args()

    telemetry = DEFAULT_TELEMETRY
    if args.fetch:
        print("Fetching live GitHub telemetry for stackbyRoy...")
        telemetry = fetch_live_telemetry("stackbyRoy")
        print(
            f"Fetched: {telemetry['total_contributions']} contributions, "
            f"{telemetry['original_repos']} original repos, "
            f"{telemetry['total_bytes']} bytes."
        )

    os.makedirs("assets/icons/static", exist_ok=True)
    os.makedirs("assets/icons/animated", exist_ok=True)
    os.makedirs("assets/branding", exist_ok=True)
    os.makedirs("assets/cards", exist_ok=True)
    os.makedirs("assets/activity", exist_ok=True)

    # 1. Tech Icons (Static + Animated)
    for idx, (key, data) in enumerate(ICONS_DATA.items()):
        with open(f"assets/icons/static/{key}.svg", "w", encoding="utf-8") as f:
            f.write(generate_static_svg(key, data))
        delay_ms = (idx % 4) * 120
        with open(f"assets/icons/animated/{key}.svg", "w", encoding="utf-8") as f:
            f.write(generate_animated_svg(key, data, delay_ms=delay_ms))
    print(f"Generated {len(ICONS_DATA)} static & animated tech icons.")

    # 2. Hero Banner & Pitch Divider
    with open("assets/branding/hero_header.svg", "w", encoding="utf-8") as f:
        f.write(generate_hero_banner(telemetry))
    with open("assets/branding/divider.svg", "w", encoding="utf-8") as f:
        f.write(generate_divider_svg())
    print("Generated hero banner and pitch divider.")

    # 3. Project Match Cards
    cards = [
        (
            "bracketx_card.svg",
            "01",
            "TOURNAMENT ENGINE · ANDROID & WEB",
            "BRACKETX",
            "Mobile-first tournament platform with automated draws, live standings, and real-time sync.",
            ["KOTLIN", "COMPOSE", "TYPESCRIPT", "SUPABASE"],
            True,
        ),
        (
            "arrowjam_card.svg",
            "02",
            "LATEST SIGNING · ANDROID PUZZLE GAME",
            "ARROW JAM",
            "Spatial puzzle game with procedural level generation, PCM audio synthesis, and tactile haptics.",
            ["KOTLIN", "COMPOSE", "SQLITE", "PROCEDURAL AUDIO"],
            False,
        ),
        (
            "annota_card.svg",
            "03",
            "FLAGSHIP UTILITY · OFFLINE-FIRST",
            "ANNOTA",
            "Distraction-free native Android PDF workspace storing vector annotations cleanly outside the file.",
            ["KOTLIN", "ANDROID SDK", "ROOM DB", "COROUTINES"],
            False,
        ),
        (
            "portfolio_card.svg",
            "04",
            "CLUB MANIFESTO · WEB ARCHITECTURE",
            "PORTFOLIO",
            "Personal developer portfolio engineered in vanilla web standards with dark design-token discipline.",
            ["HTML5", "VANILLA CSS", "ES6+ JS"],
            False,
        ),
    ]
    for filename, num, cat, name, desc, tags, flagship in cards:
        with open(f"assets/cards/{filename}", "w", encoding="utf-8") as f:
            f.write(generate_project_card_svg(num, name, cat, desc, tags, is_flagship=flagship))
    print("Generated 4 animated project cards.")

    # 4. Pitch Heatmap & Telemetry Cards
    with open("assets/activity/heatmap.svg", "w", encoding="utf-8") as f:
        f.write(generate_pitch_heatmap_svg(telemetry))
    with open("assets/activity/languages.svg", "w", encoding="utf-8") as f:
        f.write(generate_languages_card_svg(telemetry))
    with open("assets/activity/cadence.svg", "w", encoding="utf-8") as f:
        f.write(generate_activity_card_svg(telemetry))
    print("Generated pitch heatmap, language share, and match form SVGs.")


if __name__ == "__main__":
    main()
