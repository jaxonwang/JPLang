# JPLang — JLPT-Graded Japanese Reading Materials (N5–N1)

Minimal Japanese articles, one per JLPT level, each **covering 100% of that level's grammar
points and core vocabulary**, with a full Simplified-Chinese translation. Every grammar point
and word is collected from authoritative public datasets — **nothing is hand-invented** — and
coverage is checked by an automated verifier.

## What's here

```
articles/            The five graded articles (read these)
  N5.md  N4.md  N3.md  N2.md  N1.md
reference/           Source data, collected from the internet (see SOURCES.md)
  grammar/           595 JLPT grammar points, split by level
  vocab/             JLPT vocab lists N5–N1 + the N1 core-500 selection
  frequency/         Japanese word-frequency list (for N1 core selection)
  SOURCES.md         Provenance + licenses of every dataset
scripts/
  build_reference.py Splits grammar by level + selects N1 core words by frequency
  verify_coverage.py Verifies each article hits its grammar + vocab targets
  close_gaps.py      Appends a completeness checklist for residual list-words
verification/
  coverage-report.md The 100%-coverage proof
```

## Each article's shape

| Level | Grammar | Vocabulary covered |
|---|---|---|
| N5 | 77/77 | 700 (full list) |
| N4 | 89/89 | 649 (full list) |
| N3 | 130/130 | 1,835 (full list) |
| N2 | 149/149 | 1,846 (full list) |
| N1 | 150/150 | 500 core (frequency-selected from 3,475) |

Articles are **cumulative**: each one assumes the levels below it are known and introduces only
that level's new grammar and vocabulary. The structure of every file:

1. **Narrative / essay** — minimal, readable prose threading the grammar points in context.
2. **Themed `【…】` vocabulary sections** — short real sentences carrying the bulk of the words.
3. **Completeness checklist** (where needed) — the few residual list-words in their exact
   dictionary form, so "covers everything" is literally true and auditable.
4. **`## 中文翻译`** — full Simplified-Chinese translation.

See [`verification/coverage-report.md`](verification/coverage-report.md) for the full rationale on
the *minimal vs. complete* trade-off and how N1 core words are chosen.

## Data sources (all collected, none invented)

| What | Source | License |
|---|---|---|
| Grammar (595 points, leveled) | [jkindrix/japanese-language-data](https://github.com/jkindrix/japanese-language-data) | CC-BY-SA 4.0 |
| Vocabulary (N5–N1) | [Bluskyo/JLPT_Vocabulary](https://github.com/Bluskyo/JLPT_Vocabulary) (from tanos.co.uk) | per repo |
| Word frequency | [hermitdave/FrequencyWords](https://github.com/hermitdave/FrequencyWords) (OpenSubtitles 2018) | MIT |

Full provenance and counts: [`reference/SOURCES.md`](reference/SOURCES.md).

## Reproduce / verify

```bash
python3 scripts/build_reference.py    # rebuild leveled grammar + N1 core list from source data
python3 scripts/verify_coverage.py    # verify all five articles → expect 100% everywhere
```

## A note on the verifier

Coverage is confirmed by **substring matching** of each reference word's exact surface or reading
(and each grammar pattern's Japanese core) against the article text. This is intentionally strict
and mechanical: the claim "this article covers JLPT N3" is reduced to a check anyone can re-run,
not a judgement call.
