"""Structure analyzer. Checks heading hierarchy, paragraph length, intro hook strength,
images, total word count.
"""
from __future__ import annotations

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.models import AnalyzerResult, Article, Finding


class StructureAnalyzer(Analyzer):
    name = "structure"

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("structure", {})
        min_words = cfg.get("min_words", 1200)
        max_words = cfg.get("max_words", 3500)
        min_paragraphs = cfg.get("min_paragraphs", 8)
        max_avg_paragraph_words = cfg.get("max_avg_paragraph_words", 80)
        min_headings = cfg.get("min_headings", 3)
        min_images = cfg.get("min_images", 1)
        hook_words = set(w.lower() for w in cfg.get("hook_words", []))

        findings: list[Finding] = []
        wc = article.word_count
        paragraphs = article.paragraphs
        headings = article.headings
        score = 100.0

        # Word count
        if wc < min_words:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Article is {wc} words (recommended {min_words}+).",
                suggestion="Long-form content (1500+ words) gets more time-on-page and search visibility for technical topics."))
            score -= 15
        elif wc > max_words:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message=f"Article is {wc} words ({max_words}+ may lose readers).",
                suggestion="Consider splitting into a series for better completion rates."))
            score -= 5

        # Paragraphs
        n_para = len(paragraphs)
        if n_para < min_paragraphs:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Only {n_para} paragraphs.",
                suggestion=f"Break content into at least {min_paragraphs} paragraphs for scannability."))
            score -= 10

        # Average paragraph length
        if paragraphs:
            avg_p_words = sum(len(p.split()) for p in paragraphs) / len(paragraphs)
            if avg_p_words > max_avg_paragraph_words:
                findings.append(Finding(
                    analyzer=self.name, severity="P1",
                    message=f"Paragraphs average {avg_p_words:.0f} words — too dense.",
                    suggestion=f"Target <{max_avg_paragraph_words} words/paragraph for web reading."))
                score -= 10
        else:
            avg_p_words = 0

        # Headings
        if len(headings) < min_headings:
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message=f"Only {len(headings)} headings.",
                suggestion=f"Add at least {min_headings} H2/H3 headings to break up sections."))
            score -= 10

        # Heading hierarchy: avoid skipping levels (e.g. H1 → H3)
        if headings:
            levels = [h[0] for h in headings]
            for i in range(1, len(levels)):
                if levels[i] > levels[i - 1] + 1:
                    findings.append(Finding(
                        analyzer=self.name, severity="P2",
                        message=f"Heading hierarchy skip: H{levels[i-1]} → H{levels[i]}.",
                        evidence=headings[i][1],
                        suggestion="Use sequential heading levels for accessibility and SEO."))
                    score -= 3
                    break

        # Intro hook: first paragraph should be punchy and contain a hook word
        if paragraphs:
            first = paragraphs[0]
            first_lower = first.lower()
            first_words = len(first.split())
            if first_words > 100:
                findings.append(Finding(
                    analyzer=self.name, severity="P1",
                    message=f"Intro paragraph is long ({first_words} words).",
                    suggestion="Open with a short, hooky paragraph (<60 words) to drop the reader straight in."))
                score -= 10
            if hook_words and not any(w in first_lower for w in hook_words):
                findings.append(Finding(
                    analyzer=self.name, severity="P2",
                    message="Intro lacks a clear hook signal.",
                    suggestion="Open with a concrete moment, a question, or a counterintuitive claim."))
                score -= 5

        # Images
        if article.images_count < min_images:
            findings.append(Finding(
                analyzer=self.name, severity="P2",
                message=f"Only {article.images_count} images.",
                suggestion="Add at least one supporting image/diagram. Hackernoon ranks higher visual articles."))
            score -= 5

        score = max(0.0, score)
        return AnalyzerResult(
            analyzer=self.name,
            score=score,
            findings=findings,
            metrics={
                "word_count": wc,
                "paragraph_count": n_para,
                "heading_count": len(headings),
                "image_count": article.images_count,
                "avg_paragraph_words": avg_p_words,
            },
        )
