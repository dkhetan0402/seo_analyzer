"""Core data models for the SEO analyzer."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Literal, Optional

from pydantic import BaseModel, Field

Severity = Literal["P0", "P1", "P2", "INFO"]


class Article(BaseModel):
    """Normalized article representation, platform-agnostic."""
    url: Optional[str] = None
    title: str
    subtitle: Optional[str] = None
    body: str  # plain text concatenation of paragraphs
    tags: list[str] = Field(default_factory=list)
    headings: list[tuple[int, str]] = Field(default_factory=list)  # (level, text)
    paragraphs: list[str] = Field(default_factory=list)
    images_count: int = 0
    links_count: int = 0
    word_count: int = 0
    platform: str = "generic"
    raw_html: Optional[str] = None


class Finding(BaseModel):
    """A single observation from an analyzer."""
    analyzer: str
    severity: Severity
    message: str
    evidence: Optional[str] = None
    suggestion: Optional[str] = None


class AnalyzerResult(BaseModel):
    """Output of one analyzer run."""
    analyzer: str
    score: float  # 0-100
    findings: list[Finding] = Field(default_factory=list)
    metrics: dict = Field(default_factory=dict)
    weight: float = 0.0  # populated by scorer


class Report(BaseModel):
    """Aggregated analysis output."""
    article_url: Optional[str] = None
    article_title: str
    platform: str
    overall_score: float
    analyzer_results: list[AnalyzerResult]
    config_snapshot: dict
    timestamp: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    llm_enabled: bool = False
