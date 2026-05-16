"""Analyzer interface. Every rule module implements this."""
from __future__ import annotations

from abc import ABC, abstractmethod

from seo_analyzer.models import Article, AnalyzerResult


class Analyzer(ABC):
    name: str

    @abstractmethod
    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        """Analyze the article. Returns AnalyzerResult with score 0-100 and findings."""
