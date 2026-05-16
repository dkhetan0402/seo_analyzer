"""Readability analyzer. Uses textstat for Flesch Reading Ease and Flesch-Kincaid Grade.
Targets calibrated to technical-but-accessible writing (Hackernoon audience).
"""
from __future__ import annotations

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.models import AnalyzerResult, Article, Finding

try:
    import textstat
    _HAS_TEXTSTAT = True
except Exception:
    _HAS_TEXTSTAT = False


class ReadabilityAnalyzer(Analyzer):
    name = "readability"

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("readability", {})
        ease_lo, ease_hi = cfg.get("flesch_ease_range", [50, 70])
        grade_lo, grade_hi = cfg.get("flesch_grade_range", [8, 12])

        if not _HAS_TEXTSTAT:
            return AnalyzerResult(
                analyzer=self.name, score=0,
                findings=[Finding(analyzer=self.name, severity="INFO",
                                  message="textstat not installed; readability skipped.")],
            )

        body = article.body or ""
        if not body.strip():
            return AnalyzerResult(
                analyzer=self.name, score=0,
                findings=[Finding(analyzer=self.name, severity="P0",
                                  message="No body to score.")],
            )

        try:
            ease = textstat.flesch_reading_ease(body)
            grade = textstat.flesch_kincaid_grade(body)
            sentences = textstat.sentence_count(body)
            words = textstat.lexicon_count(body)
        except Exception as e:
            return AnalyzerResult(
                analyzer=self.name, score=0,
                findings=[Finding(
                    analyzer=self.name, severity="INFO",
                    message=f"Readability skipped: {e}",
                    suggestion="Run `python -c \"import nltk; nltk.download('cmudict'); nltk.download('punkt')\"` to enable.")],
            )
        avg_sent = words / sentences if sentences else 0

        findings: list[Finding] = []
        score = 100.0

        if ease < ease_lo:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Flesch Ease {ease:.1f} — text reads as dense/academic.",
                suggestion=f"Shorten sentences and simplify vocabulary to land in {ease_lo}-{ease_hi}."))
            score -= 15
        elif ease > ease_hi:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message=f"Flesch Ease {ease:.1f} — text may read as too casual for the audience.",
                suggestion=f"Target {ease_lo}-{ease_hi} for a technical-but-readable feel."))
            score -= 5

        if grade < grade_lo:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message=f"Grade level {grade:.1f} — possibly below target audience.",
                suggestion=f"Target grade {grade_lo}-{grade_hi}."))
            score -= 5
        elif grade > grade_hi:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Grade level {grade:.1f} — hard to read for general dev audience.",
                suggestion=f"Trim long sentences. Target grade {grade_lo}-{grade_hi}."))
            score -= 10

        if avg_sent > 25:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Average sentence is {avg_sent:.0f} words.",
                suggestion="Mix short and long sentences; aim for an average under 20."))
            score -= 10

        score = max(0.0, score)
        return AnalyzerResult(
            analyzer=self.name,
            score=score,
            findings=findings,
            metrics={
                "flesch_ease": round(ease, 2),
                "flesch_kincaid_grade": round(grade, 2),
                "sentence_count": sentences,
                "word_count": words,
                "avg_sentence_words": round(avg_sent, 2),
            },
        )
