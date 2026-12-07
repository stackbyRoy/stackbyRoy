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

CACHE_TTL_SECONDS = 1800
_TELEMETRY_CACHE: dict[str, tuple[float, dict]] = {}
_VALID_USER_RE = re.compile(r"^[A-Za-z0-9](?:[A-Za-z0-9-]{0,37}[A-Za-z0-9])?$")

_CARD_RENDERERS = {
    "heatmap": generate_pitch_heatmap_svg,
    "hitmap": generate_pitch_heatmap_svg,
    "streak": generate_streak_card_svg,
    "honours": generate_streak_card_svg,
    "languages": generate_languages_card_svg,
    "cadence": generate_activity_card_svg,
    "hero": generate_hero_banner,
}


def get_telemetry_cached(username: str) -> dict:
    """Return cached live GitHub telemetry for warm serverless instances."""
    now = time.time()
    cached = _TELEMETRY_CACHE.get(username.lower())
    if cached and (now - cached[0]) < CACHE_TTL_SECONDS:
        return cached[1]
    try:
        data = fetch_live_telemetry(username)
    except Exception:
        data = DEFAULT_TELEMETRY
    _TELEMETRY_CACHE[username.lower()] = (now, data)
    return data


def render_svg_card(card: str, username: str) -> tuple[int, str]:
    renderer = _CARD_RENDERERS.get(card)
    if renderer is None:
        return (
            400,
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 420 60" width="420" height="60">'
            '<rect width="420" height="60" rx="8" fill="#0E1117" stroke="#EF4444"/>'
            '<text x="20" y="35" fill="#F5F5F7" font-family="monospace" font-size="12">'
            'Invalid card. Use: heatmap, streak, languages, cadence, hero</text></svg>',
        )
    telemetry = get_telemetry_cached(username)
    return (200, renderer(telemetry))


class handler(BaseHTTPRequestHandler):
    """Vercel Python serverless HTTP entrypoint."""

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        params = parse_qs(parsed.query)
        card = params.get("card", ["streak"])[0].strip().lower()
        raw_user = params.get("user", [os.environ.get("GITHUB_USERNAME", "stackbyRoy")])[0].strip()
        username = raw_user if _VALID_USER_RE.match(raw_user) else "stackbyRoy"

        status, svg_body = render_svg_card(card, username)
        payload = svg_body.encode("utf-8")

        self.send_response(status)
        self.send_header("Content-Type", "image/svg+xml; charset=utf-8")
        self.send_header("Cache-Control", "public, max-age=0, s-maxage=1800, stale-while-revalidate=3600")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args) -> None:
        # Suppress default stderr HTTP noise in serverless logs
        return
