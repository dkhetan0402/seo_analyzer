# SEO Analyzer (v1)

Audits a blog article for discoverability and reader appeal. Designed for Hackernoon
but extensible to DZone, dev.to, Medium via the adapter pattern.

## Install

```bash
pip install -r requirements.txt
```

Optional, for LLM critique — set the key for whichever provider(s) you use:
```bash
export ANTHROPIC_API_KEY=sk-ant-...     # Claude
export OPENAI_API_KEY=sk-...            # GPT
export GOOGLE_API_KEY=...               # Gemini
```

## Use

By URL (Hackernoon blocks scrapers — may fail; use paste fallback if so):
```bash
python -m seo_analyzer.cli analyze --url <link to the article>
```

By pasted text (always works). article.txt contains the body of the article:
```bash
python -m seo_analyzer.cli analyze \
  --paste-file article.txt \
  --title "<title of the article>" \
  --tags "<comma separated list of tags"
```

With LLM critique:
```bash
python -m seo_analyzer.cli analyze --paste-file article.txt --title "..." --tags "..." --llm
# auto-picks first provider whose key is set (anthropic > openai > gemini)

# force a specific provider:
python -m seo_analyzer.cli analyze ... --llm --llm-provider openai

# override the model:
python -m seo_analyzer.cli analyze ... --llm --llm-provider anthropic --llm-model claude-opus-4-7
```

Outputs `report-<slug>.json` and `report-<slug>.md` in the working directory.

## What it checks

| Analyzer | Checks |
|---|---|
| `title` | Length (40–70), numbers, power words, tag-keyword presence |
| `tags` | Count (4–8), body relevance, overlap with live Hackernoon trending |
| `structure` | Word count, paragraph count/length, heading hierarchy, intro hook, images |
| `keywords` | Top terms, tag-density, over-stuffing |
| `readability` | Flesch Reading Ease, Flesch–Kincaid grade, sentence length |
| `llm_critique` (optional) | Title appeal, hook strength, narrative flow + top-3 fixes |

## Architecture

- `adapters/` — `PlatformAdapter` interface + Hackernoon and Generic implementations
- `analyzers/` — `Analyzer` interface; each rule is its own module
- `trending.py` — live Hackernoon tag fetcher with static fallback
- `scorer.py` — weighted aggregation
- `reporter.py` — JSON + Markdown emitters
- `config.yaml` — all thresholds

Add a new platform: implement `PlatformAdapter`, register in `cli.py:ADAPTERS`.
Add a new rule: implement `Analyzer`, register in `cli.py:analyze()`.

## Notes

- Hackernoon's robots.txt blocks scrapers; the adapter attempts a real-browser UA but
  may still 403. Use `--paste-file` if fetch fails.
- Audit store and structured observability are deferred to v2.
- LLM critique uses Claude Sonnet by default; override via `LLMCritiqueAnalyzer(model=...)`.
