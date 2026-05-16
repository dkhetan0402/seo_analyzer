"""Generic adapter. Always matches; accepts pasted text. Used as fallback for any platform
or when robots.txt blocks scraping.
"""
from __future__ import annotations

import re

from seo_analyzer.adapters.base import PlatformAdapter
from seo_analyzer.models import Article


class GenericAdapter(PlatformAdapter):
    name = "generic"

    def supports(self, url: str) -> bool:
        return True  # fallback for everything

    def fetch(self, url: str) -> Article:
        raise NotImplementedError(
            "Generic adapter cannot fetch. Use --paste-file or a platform-specific adapter."
        )

    def from_text(self, title: str, body: str, **kwargs) -> Article:
        paragraphs = [p.strip() for p in body.split("\n\n") if p.strip()]
        # crude heading detection: lines that look like markdown headings
        headings: list[tuple[int, str]] = []
        for p in paragraphs:
            m = re.match(r"^(#{1,4})\s+(.+)$", p)
            if m:
                headings.append((len(m.group(1)), m.group(2).strip()))
        return Article(
            url=kwargs.get("url"),
            title=title,
            subtitle=kwargs.get("subtitle"),
            body=body,
            paragraphs=paragraphs,
            headings=headings,
            tags=kwargs.get("tags", []),
            word_count=len(re.findall(r"\w+", body)),
            platform=self.name,
        )
