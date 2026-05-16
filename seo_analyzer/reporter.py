"""Reporter. Emits a structured JSON report and a human-readable Markdown summary."""
from __future__ import annotations

from seo_analyzer.models import Finding, Report

SEVERITY_ORDER = {"P0": 0, "P1": 1, "P2": 2, "INFO": 3}
SEVERITY_LABEL = {"P0": "🔴 P0", "P1": "🟠 P1", "P2": "🟡 P2", "INFO": "ℹ️  INFO"}


def to_json(report: Report) -> str:
    return report.model_dump_json(indent=2)


def to_markdown(report: Report) -> str:
    lines: list[str] = []
    lines.append(f"# SEO Audit: {report.article_title}\n")
    if report.article_url:
        lines.append(f"**URL:** {report.article_url}\n")
    lines.append(f"**Platform:** {report.platform}  ")
    lines.append(f"**Generated:** {report.timestamp}  ")
    lines.append(f"**LLM critique:** {'on' if report.llm_enabled else 'off'}\n")
    lines.append(f"## Overall score: {report.overall_score:.1f} / 100\n")

    # Per-analyzer summary table
    lines.append("## Analyzer scores\n")
    lines.append("| Analyzer | Score | Weight | Findings |")
    lines.append("|---|---:|---:|---:|")
    for r in report.analyzer_results:
        lines.append(f"| {r.analyzer} | {r.score:.1f} | {r.weight:.2f} | {len(r.findings)} |")
    lines.append("")

    # Prioritized findings across all analyzers
    all_findings: list[tuple[Finding, str]] = []
    for r in report.analyzer_results:
        for f in r.findings:
            all_findings.append((f, r.analyzer))
    all_findings.sort(key=lambda pair: SEVERITY_ORDER[pair[0].severity])

    lines.append("## Findings (sorted by priority)\n")
    current_sev = None
    for f, analyzer in all_findings:
        if f.severity != current_sev:
            current_sev = f.severity
            lines.append(f"\n### {SEVERITY_LABEL[current_sev]}\n")
        lines.append(f"- **[{analyzer}]** {f.message}")
        if f.evidence:
            lines.append(f"  - *Evidence:* {f.evidence}")
        if f.suggestion:
            lines.append(f"  - *Suggestion:* {f.suggestion}")

    # Metrics appendix
    lines.append("\n## Metrics (appendix)\n")
    for r in report.analyzer_results:
        if not r.metrics:
            continue
        lines.append(f"\n### {r.analyzer}\n")
        lines.append("```json")
        import json
        lines.append(json.dumps(r.metrics, indent=2, default=str))
        lines.append("```")

    return "\n".join(lines)
