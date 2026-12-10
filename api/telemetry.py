"""
Vercel Serverless Function for on-the-fly dynamic football telemetry SVGs.

Query parameters:
  card : heatmap | streak | languages | cadence | hero (default: streak)
  user : GitHub username (default: stackbyRoy)
"""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import parse_qs, urlparse

ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from scripts.generate_assets import (  # noqa: E402
    DEFAULT_TELEMETRY,
    fetch_live_telemetry,
    generate_activity_card_svg,
    generate_hero_banner,
    generate_languages_card_svg,
    generate_pitch_heatmap_svg,
    generate_streak_card_svg,
)

CACHE_TTL_SECONDS = max(0, int(os.environ.get("TELEMETRY_CACHE_TTL", "0")))
_TELEMETRY_CACHE: dict[tuple[str, str], tuple[float, dict]] = {}
_LAST_GOOD_CACHE: dict[tuple[str, str], dict] = {}
_VALID_USER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")

_CARD_SPECS: dict[str, tuple] = {
    "heatmap": (
        generate_pitch_heatmap_svg,
        "contrib_rolling",
        {"include_repos": False, "include_languages": False, "include_contributions": True, "include_history": False},
    ),
    "hitmap": (
        generate_pitch_heatmap_svg,
        "contrib_rolling",
        {"include_repos": False, "include_languages": False, "include_contributions": True, "include_history": False},
    ),
    "streak": (
        generate_streak_card_svg,
        "contrib_history",
        {"include_repos": False, "include_languages": False, "include_contributions": True, "include_history": True},
    ),
    "honours": (
        generate_streak_card_svg,
        "contrib_history",
        {"include_repos": False, "include_languages": False, "include_contributions": True, "include_history": True},
    ),
    "languages": (
        generate_languages_card_svg,
        "repos_langs",
        {"include_repos": True, "include_languages": True, "include_contributions": False, "include_history": False},
    ),
    "cadence": (
        generate_activity_card_svg,
        "cadence_repos",
        {"include_repos": True, "include_languages": False, "include_contributions": True, "include_history": False},
    ),
    "hero": (
        generate_hero_banner,
        "repos_summary",
        {"include_repos": True, "include_languages": False, "include_contributions": False, "include_history": False},
    ),
}


def get_telemetry_live(username: str, scope: str, fetch_kwargs: dict, bypass_cache: bool = False) -> dict:
    """Fetch live GitHub telemetry in real time, falling back only on upstream failure."""
    key = (username.lower(), scope)
    now = time.time()
    if not bypass_cache and CACHE_TTL_SECONDS > 0:
        cached = _TELEMETRY_CACHE.get(key)
        if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
            return cached[1]
    try:
        data = fetch_live_telemetry(username, **fetch_kwargs)
        _LAST_GOOD_CACHE[key] = data
        if CACHE_TTL_SECONDS > 0:
            _TELEMETRY_CACHE[key] = (now, data)
        return data
    except Exception:
        return _LAST_GOOD_CACHE.get(key, DEFAULT_TELEMETRY)


def render_svg_card(card: str, username: str, bypass_cache: bool = False) -> tuple[int, str]:
    spec = _CARD_SPECS.get(card)
    if spec is None:
        return (
            400,
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 60" width="420" height="60">'
            '<rect width="420" height="60" rx="8" fill="#0E1117" stroke="#EF4444"/>'
            '<text x="20" y="35" fill="#F5F5F7" font-family="monospace" font-size="12">'
            'Invalid card. Use: heatmap, streak, languages, cadence, hero</text></svg>',
        )
    renderer, scope, fetch_kwargs = spec
    telemetry = get_telemetry_live(username, scope, fetch_kwargs, bypass_cache=bypass_cache)
    return (200, renderer(telemetry))


class handler(BaseHTTPRequestHandler):
    """Vercel Python serverless HTTP entrypoint."""

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        card = params.get("card", ["streak"])[0].strip().lower()
        raw_user = params.get("user", [os.environ.get("GITHUB_USERNAME", "stackbyRoy")])[0].strip()
        username = raw_user if _VALID_USER_RE.match(raw_user) else "stackbyRoy"
        bypass_cache = params.get("fresh", params.get("nocache", ["0"]))[0].strip().lower() in ("1", "true", "yes")

        status, svg_body = render_svg_card(card, username, bypass_cache=bypass_cache)
        payload = svg_body.encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", "no-cache, no-store, max-age=0, s-maxage=0, must-revalidate")
        self.send_header("CDN-Cache-Control", "no-store")
        self.send_header("Vercel-CDN-Cache-Control", "no-store")
        self.send_header("Pragma", "no-cache")
        self.send_header("Expires", "0")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args) -> None:
        # Suppress default stderr HTTP noise in serverless logs
        return
