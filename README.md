# JPLang — JLPT-Graded Japanese Reading Materials (N5–N1)

A set of **short Japanese reading articles** (each a **&lt;5-minute read**), grouped by JLPT level.
Every word lives **inside a real sentence** — no separated word lists — and the **union of a
level's articles covers 100% of that level's grammar points and core vocabulary**. Each article
has a full Simplified-Chinese translation. Every grammar point and word is collected from
authoritative public datasets — **nothing is hand-invented** — and coverage is checked by an
automated verifier.

## What's here

```
articles/            49 short articles: N5-01.md … N5-06, N4-01…06, N3-01…16, N2-01…16, N1-01…05
reference/           Source data, collected from the internet (see SOURCES.md)
  grammar/           595 JLPT grammar points, split by level
  vocab/             JLPT vocab lists N5–N1 + the N1 core-500 selection
  frequency/         Japanese word-frequency list (for N1 core selection)
  manifest.json      Which exact vocab + grammar each article must embed
  assignments.json   Same, keyed by article id (used by the generator)
  SOURCES.md         Provenance + licenses of every dataset
scripts/
  partition.py       Splits each level into <5-min article chunks (~120 words each)
  verify_article.py  Per-article check: assigned items embedded, <2000 chars, no lists
  verify_level.py    Per-level check: union of articles covers 100%
  gen_workflow.js    Multi-agent generator (one agent per article)
  repair_*.js / compress_workflow.js  Multi-agent repair/compress passes
  review_workflow.js Independent multi-agent coverage review
verification/
  coverage-report.md The coverage proof
  level_results.json Machine-readable per-level results
```

## Structure

- **Multiple short articles per level.** Each article embeds ~100–120 of that level's words plus a
  share of its grammar, as a coherent mini-story or essay. Every article is a **&lt;5-minute read**
  (Japanese body &lt; ~1,900 characters).
- **Cumulative.** A level assumes the levels below it are known; it introduces only that level's
  *new* grammar and vocabulary (lower-level words still appear freely as connective tissue).
- **Words embedded in sentences.** There are no `【…】` themed dumps or trailing word lists — the
  verifier actively rejects them. Coverage is achieved inside readable prose.
- Each file: an H1 title, a fenced ` ```japanese ` body, and a `## 中文翻译` translation.

## Coverage (verified)

| Level | Articles | Vocabulary | Grammar (substring-testable + structural) | Avg / Max chars |
|---|---|---|---|---|
| N5 | 6  | 697/697   | 77/77   + 0 structural | 1499 / 1932 |
| N4 | 6  | 649/649   | 83/83   + 6 structural | 1902 / 1954 |
| N3 | 16 | 1835/1835 | 129/129 + 1 structural | 1494 / 1944 |
| N2 | 16 | 1844/1844 | 149/149 + 0 structural | 1513 / 1922 |
| N1 | 5  | 500/500   | 150/150 + 0 structural | 1427 / 1873 |

All 49 articles pass per-article checks; every level's union covers 100%. See
[`verification/coverage-report.md`](verification/coverage-report.md).

### "Structural" grammar points
7 grammar entries are pure conjugation **transformations** described only in English in the source
dataset — "Verb → causative form", "Verb → passive form", "Verb → potential / volitional /
causative-passive form", and "Plain-form clause + Noun" (attributive clauses). These have no fixed
Japanese substring to match, so they can't be verified mechanically. The articles **do** use them
(e.g. the N4 articles are full of させる causatives and られる passives), and they are flagged for
human review rather than claimed as a substring match — see the coverage report.

## Vocabulary scope per level
- **N5–N2** cover the *full* level vocabulary list.
- **N1** covers the **500 core words** selected by corpus frequency from the full 3,475-word list
  (excluding anything already taught at N5–N2). See [`reference/SOURCES.md`](reference/SOURCES.md).

## Data sources (all collected, none invented)

| What | Source | License |
|---|---|---|
| Grammar (595 points, leveled) | [jkindrix/japanese-language-data](https://github.com/jkindrix/japanese-language-data) | CC-BY-SA 4.0 |
| Vocabulary (N5–N1) | [Bluskyo/JLPT_Vocabulary](https://github.com/Bluskyo/JLPT_Vocabulary) (from tanos.co.uk) | per repo |
| Word frequency | [hermitdave/FrequencyWords](https://github.com/hermitdave/FrequencyWords) (OpenSubtitles 2018) | MIT |

Two malformed source surfaces were corrected and documented: `発生）` (stray paren) → `発生`, and
`楽む` (impossible okurigana for たのしむ) → `楽しむ`. See [`reference/SOURCES.md`](reference/SOURCES.md).

## How it was built (two workflows, as requested)

1. **Generation workflow** (`gen_workflow.js`) — fans out one agent per article; each reads its
   assignment from `reference/assignments.json` and writes an embedded-vocab mini-story.
2. Deterministic **verify → repair** loop (`verify_article.py` + `repair_*`/`compress` workflows)
   until every article hits 100% of its assignment under the length cap.
3. **Review workflow** (`review_workflow.js`) — independent agents re-audit each level's coverage,
   length, and the no-lists rule, cross-checking the deterministic verifier.

## Reproduce / verify

```bash
python3 scripts/partition.py        # rebuild the per-article assignment manifest
python3 scripts/verify_article.py   # check every article (expect all OK)
python3 scripts/verify_level.py     # check each level's union covers 100%
```
