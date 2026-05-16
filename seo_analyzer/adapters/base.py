"""Platform adapter interface. Each platform implements fetch/parse to produce an Article."""
from __future__ import annotations

from abc import ABC, abstractmethod

from seo_analyzer.models import Article


class PlatformAdapter(ABC):
    name: str

    @abstractmethod
    def supports(self, url: str) -> bool:
        """Return True if this adapter handles the given URL."""

    @abstractmethod
    def fetch(self, url: str) -> Article:
        """Fetch the article from the URL. Raise on failure."""

    @abstractmethod
    def from_text(self, title: str, body: str, **kwargs) -> Article:
        """Build an Article from pasted text (fallback path)."""
