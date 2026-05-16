"""CLI entry point.

Examples:
  python -m seo_analyzer.cli analyze --url https://hackernoon.com/some-article
  python -m seo_analyzer.cli analyze --paste-file article.txt --title "My title" --tags "ai,testing"
  python -m seo_analyzer.cli analyze --url ... --llm   # enables LLM critique
"""
from __future__ import annotations

import json
import logging
import sys
from pathlib import Path
from typing import Optional

import typer
import yaml

from seo_analyzer.adapters.generic import GenericAdapter
from seo_analyzer.adapters.hackernoon import HackernoonAdapter
from seo_analyzer.analyzers.keywords import KeywordsAnalyzer
from seo_analyzer.analyzers.llm_critique import LLMCritiqueAnalyzer
from seo_analyzer.analyzers.readability import ReadabilityAnalyzer
from seo_analyzer.analyzers.structure import StructureAnalyzer
from seo_analyzer.analyzers.tags import TagsAnalyzer
from seo_analyzer.analyzers.title import TitleAnalyzer
from seo_analyzer.llm.factory import get_provider
from seo_analyzer.models import Article, Report
from seo_analyzer.reporter import to_json, to_markdown
from seo_analyzer.scorer import aggregate
from seo_analyzer.trending import fetch_hackernoon_trending

app = typer.Typer(add_completion=False, help="SEO + discoverability analyzer for blog articles.")


@app.callback()
def _root():
    """Root callback (forces subcommand mode)."""


ADAPTERS = [HackernoonAdapter(), GenericAdapter()]
DEFAULT_CONFIG = Path(__file__).parent.parent / "config.yaml"


def _pick_adapter(url: str | None):
    if url:
        for a in ADAPTERS:
            if a.supports(url) and a.name != "generic":
                return a
    return GenericAdapter()


def _load_config(path: Path) -> dict:
    if not path.exists():
        raise typer.BadParameter(f"Config not found: {path}")
    with path.open() as f:
        return yaml.safe_load(f) or {}


def _build_article(
    url: Optional[str],
    paste_file: Optional[Path],
    title: Optional[str],
    subtitle: Optional[str],
    tags: Optional[str],
) -> Article:
    if paste_file:
        if not title:
            raise typer.BadParameter("--title is required with --paste-file")
        text = paste_file.read_text(encoding="utf-8")
        adapter = _pick_adapter(url)
        return adapter.from_text(
            title=title, body=text,
            subtitle=subtitle,
            tags=[t.strip() for t in (tags or "").split(",") if t.strip()],
            url=url,
        )
    if url:
        adapter = _pick_adapter(url)
        return adapter.fetch(url)
    raise typer.BadParameter("Provide either --url or --paste-file (+ --title).")


@app.command()
def analyze(
    url: Optional[str] = typer.Option(None, "--url", help="Article URL (Hackernoon supported)."),
    paste_file: Optional[Path] = typer.Option(None, "--paste-file", help="Plain text file of the article body."),
    title: Optional[str] = typer.Option(None, "--title", help="Required with --paste-file."),
    subtitle: Optional[str] = typer.Option(None, "--subtitle"),
    tags: Optional[str] = typer.Option(None, "--tags", help="Comma-separated tags (used with --paste-file)."),
    config: Path = typer.Option(DEFAULT_CONFIG, "--config", help="YAML config path."),
    llm: bool = typer.Option(False, "--llm", help="Enable LLM qualitative critique."),
    llm_provider: str = typer.Option("auto", "--llm-provider",
        help="LLM provider: auto | anthropic | openai | gemini. Auto picks the first one with a key set."),
    llm_model: Optional[str] = typer.Option(None, "--llm-model",
        help="Override the provider's default model (e.g. claude-opus-4-7, gpt-4o, gemini-1.5-pro)."),
    no_trending: bool = typer.Option(False, "--no-trending", help="Skip trending tag fetch."),
    output_dir: Path = typer.Option(Path("."), "--output-dir"),
    log_level: str = typer.Option("INFO", "--log-level"),
):
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    log = logging.getLogger("seo_analyzer")

    cfg = _load_config(config)
    article = _build_article(url, paste_file, title, subtitle, tags)
    log.info("Article: %s | tags=%s | words=%d", article.title, article.tags, article.word_count)

    # Trending tags (injected into tags analyzer config)
    if not no_trending:
        trending, src = fetch_hackernoon_trending()
        log.info("Trending tags source=%s count=%d", src, len(trending))
        cfg.setdefault("tags", {})["_trending_runtime"] = trending

    # Run analyzers
    analyzers = [
        TitleAnalyzer(), TagsAnalyzer(), StructureAnalyzer(),
        KeywordsAnalyzer(), ReadabilityAnalyzer(),
    ]
    if llm:
        try:
            provider = get_provider(llm_provider)
            log.info("LLM provider: %s | model: %s", provider.name, llm_model or provider.default_model)
            analyzers.append(LLMCritiqueAnalyzer(provider=provider, model=llm_model))
        except Exception as e:
            log.error("LLM critique disabled: %s", e)

    results = []
    for a in analyzers:
        log.info("Running analyzer: %s", a.name)
        results.append(a.analyze(article, cfg))

    # Score
    weights = cfg.get("scorer", {}).get("weights", {})
    overall = aggregate(results, weights)

    report = Report(
        article_url=article.url,
        article_title=article.title,
        platform=article.platform,
        overall_score=overall,
        analyzer_results=results,
        config_snapshot={k: v for k, v in cfg.items() if k != "tags" or "_trending_runtime" not in cfg.get("tags", {})},
        llm_enabled=llm,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    safe = (article.title or "article")[:40].lower().replace(" ", "-")
    safe = "".join(c for c in safe if c.isalnum() or c == "-")
    json_path = output_dir / f"report-{safe}.json"
    md_path = output_dir / f"report-{safe}.md"
    json_path.write_text(to_json(report), encoding="utf-8")
    md_path.write_text(to_markdown(report), encoding="utf-8")

    typer.echo(f"\nOverall score: {overall:.1f} / 100")
    typer.echo(f"JSON: {json_path}")
    typer.echo(f"Markdown: {md_path}")


if __name__ == "__main__":
    app()
