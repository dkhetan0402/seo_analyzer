"""Title analyzer. Checks length, number presence (listicles), power words, and tag keyword
overlap. SEO research (Backlinko, HubSpot title studies) consistently identifies these
as the highest-leverage title features.
"""
from __future__ import annotations

import re

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.models import AnalyzerResult, Article, Finding


class TitleAnalyzer(Analyzer):
    name = "title"

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("title", {})
        min_len = cfg.get("min_length", 40)
        max_len = cfg.get("max_length", 70)
        power_words = set(w.lower() for w in cfg.get("power_words", []))

        findings: list[Finding] = []
        title = article.title.strip()
        length = len(title)
        score = 100.0

        # Length checks
        if length == 0:
            findings.append(Finding(
                analyzer=self.name, severity="P0",
                message="Title is empty.",
                suggestion="Add a title between 40-70 characters."))
            score = 0
        elif length < min_len:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Title is short ({length} chars).",
                evidence=title,
                suggestion=f"Expand to {min_len}-{max_len} chars; longer titles signal depth and capture more keywords."))
            score -= 20
        elif length > max_len:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Title is long ({length} chars) — risk of truncation in search results.",
                evidence=title,
                suggestion=f"Trim to <={max_len} chars."))
            score -= 15

        # Number presence (listicles, '5 ways to...', etc.)
        has_number = bool(re.search(r"\d", title))
        if not has_number:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message="No numbers in title.",
                suggestion="Titles with numbers (e.g. '7 lessons...', '3 patterns...') consistently outperform on click-through."))
            score -= 5

        # Power words
        title_lower = title.lower()
        power_hits = [w for w in power_words if w in title_lower]
        if power_words and not power_hits:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message="No emotional/power words in title.",
                suggestion="Consider words like: lessons, mistakes, secrets, why, how, real, honest, untold, ultimate."))
            score -= 5

        # Tag-keyword overlap
        tag_overlap = []
        if article.tags:
            for tag in article.tags:
                tag_norm = tag.lower().replace("-", " ").replace("_", " ")
                # check if any token of the tag is in the title
                if any(tok in title_lower for tok in tag_norm.split() if len(tok) > 3):
                    tag_overlap.append(tag)
            if not tag_overlap:
                findings.append(Finding(
                    analyzer=self.name, severity="P1",
                    message="Title does not reference any tag keywords.",
                    suggestion="Search ranking benefits when the title contains at least one primary tag keyword."))
                score -= 15

        score = max(0.0, score)
        return AnalyzerResult(
            analyzer=self.name,
            score=score,
            findings=findings,
            metrics={
                "length": length,
                "has_number": has_number,
                "power_words_hit": power_hits,
                "tags_in_title": tag_overlap,
            },
        )
