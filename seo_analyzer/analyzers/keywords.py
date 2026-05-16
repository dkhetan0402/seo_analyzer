"""Keywords analyzer. Extracts top terms by frequency (with stopword filtering) and
checks tag-keyword density. No sklearn dep — basic Python.
"""
from __future__ import annotations

import re
from collections import Counter

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.models import AnalyzerResult, Article, Finding

STOPWORDS = {
    "the", "a", "an", "and", "or", "but", "if", "then", "else", "of", "to", "in", "on", "at",
    "by", "for", "with", "as", "is", "was", "are", "were", "be", "been", "being", "have",
    "has", "had", "do", "does", "did", "this", "that", "these", "those", "i", "you", "he",
    "she", "it", "we", "they", "what", "which", "who", "whom", "whose", "where", "when",
    "why", "how", "all", "any", "both", "each", "few", "more", "most", "other", "some",
    "such", "no", "nor", "not", "only", "own", "same", "so", "than", "too", "very", "can",
    "will", "just", "don", "should", "now", "from", "into", "out", "up", "down", "over",
    "under", "again", "further", "once", "here", "there", "about", "after", "before",
    "between", "during", "through", "above", "below", "would", "could", "may", "might",
    "must", "shall", "also", "your", "our", "their", "my", "his", "her", "its", "them",
    "us", "me", "him", "got", "get", "gets", "getting",
}


class KeywordsAnalyzer(Analyzer):
    name = "keywords"

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("keywords", {})
        top_n = cfg.get("top_n", 10)
        min_density_pct = cfg.get("min_tag_density_pct", 0.3)
        max_density_pct = cfg.get("max_density_pct", 3.0)
        min_word_len = cfg.get("min_word_len", 4)

        findings: list[Finding] = []
        tokens = [w.lower() for w in re.findall(r"[a-zA-Z][a-zA-Z\-]+", article.body)]
        tokens = [w for w in tokens if w not in STOPWORDS and len(w) >= min_word_len]
        total = len(tokens)
        score = 100.0

        if total == 0:
            return AnalyzerResult(
                analyzer=self.name, score=0,
                findings=[Finding(analyzer=self.name, severity="P0",
                                  message="No body content to analyze.")],
            )

        freq = Counter(tokens)
        top = freq.most_common(top_n)
        top_terms = [{"term": t, "count": c, "density_pct": round(100 * c / total, 2)}
                     for t, c in top]

        # Over-stuffing check
        for term in top_terms:
            if term["density_pct"] > max_density_pct:
                findings.append(Finding(
                    analyzer=self.name, severity="P2",
                    message=f"'{term['term']}' density {term['density_pct']}% — risks keyword stuffing.",
                    suggestion=f"Reduce repetition; aim for <{max_density_pct}%."))
                score -= 5

        # Tag keyword density: each tag should appear at least min_density_pct of total tokens
        weak_tags = []
        for tag in article.tags:
            tag_norm = tag.lower().replace("-", " ").replace("_", " ")
            tag_tokens = [t for t in tag_norm.split() if len(t) >= min_word_len]
            if not tag_tokens:
                continue
            total_count = sum(freq.get(t, 0) for t in tag_tokens)
            density = 100 * total_count / total if total else 0
            if density < min_density_pct:
                weak_tags.append((tag, round(density, 2)))
        if weak_tags:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"{len(weak_tags)} tag(s) under-represented in body.",
                evidence=", ".join(f"{t} ({d}%)" for t, d in weak_tags),
                suggestion=f"Either drop the tag or work the keyword into the body at >={min_density_pct}% density."))
            score -= 5 * len(weak_tags)

        score = max(0.0, score)
        return AnalyzerResult(
            analyzer=self.name,
            score=score,
            findings=findings,
            metrics={
                "total_tokens": total,
                "top_terms": top_terms,
                "weak_tag_density": weak_tags,
            },
        )
