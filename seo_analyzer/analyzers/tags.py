"""Tags analyzer. Validates tag count, relevance to body, and overlap with trending tags.
Trending tags are passed in via config (populated by trending.py fetcher upstream).
"""
from __future__ import annotations

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.models import AnalyzerResult, Article, Finding


class TagsAnalyzer(Analyzer):
    name = "tags"

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("tags", {})
        min_count = cfg.get("min_count", 4)
        max_count = cfg.get("max_count", 8)
        trending: list[str] = cfg.get("_trending_runtime", [])  # injected by orchestrator

        findings: list[Finding] = []
        tags = [t.lower().strip() for t in article.tags if t.strip()]
        body_lower = article.body.lower()
        score = 100.0

        # Count
        n = len(tags)
        if n == 0:
            findings.append(Finding(
                analyzer=self.name, severity="P0",
                message="No tags set.",
                suggestion=f"Add {min_count}-{max_count} tags."))
            score = 0
        elif n < min_count:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Only {n} tags (recommended {min_count}-{max_count}).",
                suggestion="Add more tags to improve discoverability across topic pages."))
            score -= 15
        elif n > max_count:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message=f"{n} tags is above the recommended max ({max_count}).",
                suggestion="Trim to the most relevant tags; over-tagging dilutes topic signal."))
            score -= 5

        # Relevance: each tag should appear (or its tokens should appear) in the body
        irrelevant = []
        for tag in tags:
            tag_norm = tag.replace("-", " ").replace("_", " ")
            tokens = [t for t in tag_norm.split() if len(t) > 3]
            if tokens and not any(t in body_lower for t in tokens):
                irrelevant.append(tag)
        if irrelevant:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Tags not reflected in body: {', '.join(irrelevant)}",
                suggestion="Either remove these tags or strengthen the body to support them."))
            score -= 5 * len(irrelevant)

        # Trending overlap
        trending_overlap = []
        if trending:
            trending_lower = [t.lower() for t in trending]
            trending_overlap = [t for t in tags if t in trending_lower]
            if not trending_overlap:
                findings.append(Finding(
                    analyzer=self.name, severity="P2",
                    message="No overlap with currently trending tags.",
                    evidence=f"Trending sample: {', '.join(trending[:8])}",
                    suggestion="If genuinely relevant, swap in 1-2 trending tags for broader reach."))
                score -= 10
        else:
            findings.append(Finding(
                analyzer=self.name, severity="INFO",
                message="Trending tag data unavailable; skipped trending check."))

        score = max(0.0, score)
        return AnalyzerResult(
            analyzer=self.name,
            score=score,
            findings=findings,
            metrics={
                "count": n,
                "tags": tags,
                "irrelevant_tags": irrelevant,
                "trending_overlap": trending_overlap,
            },
        )
