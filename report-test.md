# SEO Audit: Test

**Platform:** generic  
**Generated:** 2026-05-16T18:59:31.006951+00:00  
**LLM critique:** on

## Overall score: 86.1 / 100

## Analyzer scores

| Analyzer | Score | Weight | Findings |
|---|---:|---:|---:|
| title | 55.0 | 0.20 | 4 |
| tags | 100.0 | 0.20 | 1 |
| structure | 95.0 | 0.15 | 1 |
| keywords | 100.0 | 0.15 | 0 |
| readability | 0.0 | 0.00 | 1 |

## Findings (sorted by priority)


### 🟠 P1

- **[title]** Title is short (4 chars).
  - *Evidence:* Test
  - *Suggestion:* Expand to 40-70 chars; longer titles signal depth and capture more keywords.
- **[title]** Title does not reference any tag keywords.
  - *Suggestion:* Search ranking benefits when the title contains at least one primary tag keyword.

### 🟡 P2

- **[title]** No numbers in title.
  - *Suggestion:* Titles with numbers (e.g. '7 lessons...', '3 patterns...') consistently outperform on click-through.
- **[title]** No emotional/power words in title.
  - *Suggestion:* Consider words like: lessons, mistakes, secrets, why, how, real, honest, untold, ultimate.
- **[structure]** Only 0 images.
  - *Suggestion:* Add at least one supporting image/diagram. Hackernoon ranks higher visual articles.

### ℹ️  INFO

- **[tags]** Trending tag data unavailable; skipped trending check.
- **[readability]** Readability skipped: 
**********************************************************************
  Resource 'cmudict' not found.
  Please use the NLTK Downloader to obtain the resource:

  >>> import nltk
  >>> nltk.download('cmudict')

  For more information see: https://www.nltk.org/data.html

  Attempted to load 'corpora/cmudict'

  Searched in:
    - '/root/nltk_data'
    - '/usr/nltk_data'
    - '/usr/share/nltk_data'
    - '/usr/lib/nltk_data'
    - '/usr/share/nltk_data'
    - '/usr/local/share/nltk_data'
    - '/usr/lib/nltk_data'
    - '/usr/local/lib/nltk_data'
**********************************************************************

  - *Suggestion:* Run `python -c "import nltk; nltk.download('cmudict'); nltk.download('punkt')"` to enable.

## Metrics (appendix)


### title

```json
{
  "length": 4,
  "has_number": false,
  "power_words_hit": [],
  "tags_in_title": []
}
```

### tags

```json
{
  "count": 4,
  "tags": [
    "a",
    "b",
    "c",
    "d"
  ],
  "irrelevant_tags": [],
  "trending_overlap": []
}
```

### structure

```json
{
  "word_count": 1750,
  "paragraph_count": 41,
  "heading_count": 7,
  "image_count": 0,
  "avg_paragraph_words": 43.1219512195122
}
```

### keywords

```json
{
  "total_tokens": 868,
  "top_terms": [
    {
      "term": "test",
      "count": 15,
      "density_pct": 1.73
    },
    {
      "term": "testing",
      "count": 10,
      "density_pct": 1.15
    },
    {
      "term": "every",
      "count": 10,
      "density_pct": 1.15
    },
    {
      "term": "quality",
      "count": 9,
      "density_pct": 1.04
    },
    {
      "term": "time",
      "count": 9,
      "density_pct": 1.04
    },
    {
      "term": "actually",
      "count": 8,
      "density_pct": 0.92
    },
    {
      "term": "real",
      "count": 8,
      "density_pct": 0.92
    },
    {
      "term": "automation",
      "count": 8,
      "density_pct": 0.92
    },
    {
      "term": "software",
      "count": 7,
      "density_pct": 0.81
    },
    {
      "term": "something",
      "count": 7,
      "density_pct": 0.81
    },
    {
      "term": "tests",
      "count": 7,
      "density_pct": 0.81
    },
    {
      "term": "cost",
      "count": 6,
      "density_pct": 0.69
    }
  ],
  "weak_tag_density": []
}
```