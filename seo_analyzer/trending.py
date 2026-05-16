"""Trending tag fetcher. Tries Hackernoon's public listing pages with a browser UA.
On failure, falls back to a curated static list (kept generic — refresh quarterly).
"""
from __future__ import annotations

import logging
import re

import httpx
from bs4 import BeautifulSoup

log = logging.getLogger(__name__)

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)

# Static fallback. Refresh periodically. Source: Hackernoon top-tag pages.
STATIC_FALLBACK = [
    "ai", "artificial-intelligence", "machine-learning", "llm", "chatgpt", "openai",
    "python", "javascript", "typescript", "rust", "golang",
    "software-engineering", "programming", "web-development", "coding", "software-testing",
    "qa-engineering", "test-automation", "devops", "cicd", "kubernetes", "docker",
    "cybersecurity", "data-science", "blockchain", "cryptocurrency", "startups",
    "productivity", "career-advice", "future-of-work",
]


def fetch_hackernoon_trending(limit: int = 30) -> tuple[list[str], str]:
    """Return (tags, source). source = 'live' | 'fallback'."""
    headers = {"User-Agent": UA}
    candidates = [
        "https://hackernoon.com/tagged",
        "https://hackernoon.com/",
    ]
    for url in candidates:
        try:
            with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as client:
                resp = client.get(url)
            if resp.status_code != 200:
                continue
            tags = _extract_tags_from_html(resp.text)
            if tags:
                log.info("Fetched %d trending tags from %s", len(tags), url)
                log.info("Tags fetched::%s", tags)
                return tags[:limit], "live"
        except Exception as e:
            log.warning("Trending fetch failed for %s: %s", url, e)
    log.info("Falling back to static trending list.")
    return STATIC_FALLBACK[:limit], "fallback"


def _extract_tags_from_html(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    tags: list[str] = []
    # Hackernoon tag URLs follow /tagged/<slug> or /c/<slug>
    for a in soup.find_all("a", href=True):
        href = a["href"]
        m = re.match(r"^/(?:tagged|c)/([a-z0-9\-]+)/?$", href)
        if m:
            tag = m.group(1)
            if tag not in tags and len(tag) > 1:
                tags.append(tag)
    return tags
