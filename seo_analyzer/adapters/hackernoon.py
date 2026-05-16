"""Hackernoon adapter. Hackernoon's robots.txt blocks scrapers, so:
- First try fetching with a real browser User-Agent.
- If that fails, raise a clear error directing the user to use --paste-file.
"""
from __future__ import annotations

import logging
import re
from urllib.parse import urlparse

import httpx
from bs4 import BeautifulSoup

from seo_analyzer.adapters.base import PlatformAdapter
from seo_analyzer.models import Article

log = logging.getLogger(__name__)

UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
)


class HackernoonAdapter(PlatformAdapter):
    name = "hackernoon"

    def supports(self, url: str) -> bool:
        host = (urlparse(url).hostname or "").lower()
        return host.endswith("hackernoon.com")

    def fetch(self, url: str) -> Article:
        headers = {"User-Agent": UA, "Accept": "text/html,application/xhtml+xml"}
        with httpx.Client(headers=headers, follow_redirects=True, timeout=20.0) as client:
            resp = client.get(url)
        if resp.status_code != 200:
            raise RuntimeError(
                f"Fetch failed (HTTP {resp.status_code}). "
                f"Hackernoon may be blocking. Use --paste-file with the article body."
            )
        return self._parse(url, resp.text)

    def from_text(self, title: str, body: str, **kwargs) -> Article:
        tags = kwargs.get("tags", [])
        subtitle = kwargs.get("subtitle")
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        return Article(
            url=kwargs.get("url"),
            title=title,
            subtitle=subtitle,
            body=body,
            paragraphs=paragraphs,
            tags=tags,
            word_count=len(body.split()),
            platform=self.name,
        )

    def _parse(self, url: str, html: str) -> Article:
        soup = BeautifulSoup(html, "html.parser")

        # Title: prefer og:title, fall back to <title>
        title = self._meta(soup, "og:title") or (soup.title.string if soup.title else "")
        title = (title or "").strip()

        # Subtitle: og:description / meta description
        subtitle = self._meta(soup, "og:description") or self._meta_name(soup, "description")

        # Tags: og:article:tag (multiple) or meta keywords
        tag_metas = soup.find_all("meta", property="article:tag")
        tags = [t.get("content", "").strip() for t in tag_metas if t.get("content")]
        if not tags:
            kw = self._meta_name(soup, "keywords")
            if kw:
                tags = [t.strip() for t in kw.split(",") if t.strip()]

        # Body: find the article element; fall back to main
        article_el = soup.find("article") or soup.find("main") or soup.body
        paragraphs: list[str] = []
        headings: list[tuple[int, str]] = []
        if article_el is not None:
            for el in article_el.find_all(["p", "h1", "h2", "h3", "h4"]):
                text = el.get_text(strip=True)
                if not text:
                    continue
                if el.name.startswith("h"):
                    headings.append((int(el.name[1]), text))
                else:
                    paragraphs.append(text)

        body = "\n\n".join(paragraphs)
        images = article_el.find_all("img") if article_el else []
        links = article_el.find_all("a") if article_el else []

        return Article(
            url=url,
            title=title,
            subtitle=subtitle,
            body=body,
            tags=tags,
            headings=headings,
            paragraphs=paragraphs,
            images_count=len(images),
            links_count=len(links),
            word_count=len(re.findall(r"\w+", body)),
            platform=self.name,
            raw_html=html,
        )

    @staticmethod
    def _meta(soup: BeautifulSoup, prop: str) -> str | None:
        el = soup.find("meta", property=prop)
        return el.get("content") if el else None

    @staticmethod
    def _meta_name(soup: BeautifulSoup, name: str) -> str | None:
        el = soup.find("meta", attrs={"name": name})
        return el.get("content") if el else None
