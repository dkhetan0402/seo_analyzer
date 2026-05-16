# SEO Audit: The QA Lessons You Only Learn When the Stakes Are High

**Platform:** generic  
**Generated:** 2026-05-16T19:51:35.122134+00:00  
**LLM critique:** off

## Overall score: 89.7 / 100

## Analyzer scores

| Analyzer | Score | Weight | Findings |
|---|---:|---:|---:|
| title | 80.0 | 0.20 | 2 |
| tags | 90.0 | 0.20 | 2 |
| structure | 95.0 | 0.15 | 1 |
| keywords | 90.0 | 0.15 | 1 |
| readability | 100.0 | 0.10 | 0 |

## Findings (sorted by priority)


### 🟠 P1

- **[title]** Title does not reference any tag keywords.
  - *Suggestion:* Search ranking benefits when the title contains at least one primary tag keyword.
- **[tags]** Tags not reflected in body: programming
  - *Suggestion:* Either remove these tags or strengthen the body to support them.
- **[keywords]** 2 tag(s) under-represented in body.
  - *Evidence:* programming (0.0%), qa-engineering (0.23%)
  - *Suggestion:* Either drop the tag or work the keyword into the body at >=0.3% density.

### 🟡 P2

- **[title]** No numbers in title.
  - *Suggestion:* Titles with numbers (e.g. '7 lessons...', '3 patterns...') consistently outperform on click-through.
- **[tags]** 9 tags is above the recommended max (8).
  - *Suggestion:* Trim to the most relevant tags; over-tagging dilutes topic signal.
- **[structure]** Only 0 images.
  - *Suggestion:* Add at least one supporting image/diagram. Hackernoon ranks higher visual articles.

## Metrics (appendix)


### title

```json
{
  "length": 54,
  "has_number": false,
  "power_words_hit": [
    "lessons"
  ],
  "tags_in_title": []
}
```

### tags

```json
{
  "count": 9,
  "tags": [
    "programming",
    "software-testing",
    "qa-engineering",
    "test-automation",
    "agile-software-development",
    "quality-assurance",
    "shift-left-testing",
    "cicd-testing",
    "qa-leadership"
  ],
  "irrelevant_tags": [
    "programming"
  ],
  "trending_overlap": [
    "programming"
  ]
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
  "weak_tag_density": [
    [
      "programming",
      0.0
    ],
    [
      "qa-engineering",
      0.23
    ]
  ]
}
```

### readability

```json
{
  "flesch_ease": 57.4,
  "flesch_kincaid_grade": 9.0,
  "sentence_count": 115,
  "word_count": 1736,
  "avg_sentence_words": 15.1
}
```