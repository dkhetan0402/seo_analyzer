"""Scorer. Weighted aggregation of analyzer results. Weights re-normalize when analyzers
are skipped (e.g. LLM off, readability missing textstat).
"""
from __future__ import annotations

from seo_analyzer.models import AnalyzerResult


def aggregate(results: list[AnalyzerResult], weights: dict[str, float]) -> float:
    """Return weighted overall score (0-100). Skips analyzers with score == 0 if they had
    INFO-only findings (i.e. they didn't actually run)."""
    eligible = []
    for r in results:
        # If a result is all-INFO and score is 0, treat as "did not run"
        if r.score == 0 and all(f.severity == "INFO" for f in r.findings):
            r.weight = 0
            continue
        w = weights.get(r.analyzer, 0)
        r.weight = w
        eligible.append((r, w))

    total_w = sum(w for _, w in eligible)
    if total_w == 0:
        return 0.0
    return sum(r.score * w for r, w in eligible) / total_w
