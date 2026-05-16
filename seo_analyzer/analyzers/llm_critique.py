"""LLM critique analyzer. Provider-agnostic — works with Anthropic, OpenAI, or Gemini.
Returns structured findings so it composes cleanly with rules-based analyzers.
"""
from __future__ import annotations

import json
import logging
import re

from seo_analyzer.analyzers.base import Analyzer
from seo_analyzer.llm.base import LLMProvider
from seo_analyzer.models import AnalyzerResult, Article, Finding

log = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert editor for technical blogging platforms (Hackernoon, dev.to, DZone).
Critique the supplied article for discoverability and reader appeal. Be specific and concrete.
Return ONLY a valid JSON object matching this schema:

{
  "title_appeal": {"score": <0-100>, "comment": "<one sentence>", "suggested_rewrite": "<optional alternative title or null>"},
  "hook_strength": {"score": <0-100>, "comment": "<one sentence>", "suggestion": "<what would make the hook more appealing? A couple of sentence"},
  "narrative_flow": {"score": <0-100>, "comment": "<one sentence>", "suggestion": "<couple of sentence on how would you write it?>"},
  "top_3_fixes": ["<actionable fix 1>", "<fix 2>", "<fix 3>"]
}

Provide unbiased assessment. Do not pad. Do not output anything outside the JSON object."""


class LLMCritiqueAnalyzer(Analyzer):
    name = "llm_critique"

    def __init__(self, provider: LLMProvider, model: str | None = None):
        self.provider = provider
        self.model = model  # None → provider's default

    def analyze(self, article: Article, config: dict) -> AnalyzerResult:
        cfg = config.get("llm_critique", {})
        max_body_chars = cfg.get("max_body_chars", 8000)

        body_excerpt = article.body[:max_body_chars]
        if len(article.body) > max_body_chars:
            body_excerpt += "\n\n[... truncated for analysis ...]"

        user_msg = (
            f"Title: {article.title}\n"
            f"Subtitle: {article.subtitle or '(none)'}\n"
            f"Tags: {', '.join(article.tags) if article.tags else '(none)'}\n"
            f"Word count: {article.word_count}\n\n"
            f"Body:\n{body_excerpt}"
        )

        try:
            text = self.provider.critique(SYSTEM_PROMPT, user_msg, model=self.model)
            data = self._extract_json(text)
        except Exception as e:
            log.warning("LLM critique failed: %s", e)
            return AnalyzerResult(
                analyzer=self.name, score=0,
                findings=[Finding(analyzer=self.name, severity="INFO",
                                  message=f"LLM critique skipped ({self.provider.name}): {e}")],
            )

        findings: list[Finding] = []
        sub_scores = []
        for key in ("title_appeal", "hook_strength", "narrative_flow"):
            section = data.get(key, {})
            s = float(section.get("score", 0))
            sub_scores.append(s)
            sev = "P1" if s < 60 else ("P2" if s < 80 else "INFO")
            findings.append(Finding(
                analyzer=self.name, severity=sev,
                message=f"{key.replace('_', ' ').title()} ({s:.0f}/100): {section.get('comment', '')}",
                suggestion=section.get("suggested_rewrite") if key == "title_appeal" else
                section.get("suggestion") if key == "title_appeal" else None,
            ))

        for fix in data.get("top_3_fixes", []):
            findings.append(Finding(
                analyzer=self.name, severity="P1",
                message="LLM suggested fix.", suggestion=fix,
            ))

        overall = sum(sub_scores) / len(sub_scores) if sub_scores else 0
        return AnalyzerResult(
            analyzer=self.name,
            score=overall,
            findings=findings,
            metrics={
                "provider": self.provider.name,
                "model": self.model or self.provider.default_model,
                "sub_scores": dict(zip(
                    ("title_appeal", "hook_strength", "narrative_flow"), sub_scores)),
            },
        )

    @staticmethod
    def _extract_json(text: str) -> dict:
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip(), flags=re.MULTILINE)
        m = re.search(r"\{.*\}", text, re.DOTALL)
        if not m:
            raise ValueError("No JSON object in LLM response.")
        return json.loads(m.group(0))
