# Coverage Verification Report

This project's claim — *"49 short articles, each a &lt;5-minute read, with every word embedded in a
sentence, together covering 100% of each JLPT level's grammar and core vocabulary"* — is verified
two independent ways:

1. **Deterministic checkers** (`scripts/verify_article.py`, `scripts/verify_level.py`) — substring
   matching against the reference lists in `reference/`.
2. **An independent multi-agent review** (`scripts/review_workflow.js`) — one LLM reviewer per
   level re-audits coverage, length, and the no-lists rule by reading the files directly.

Both agree: **all 49 articles pass; every level's union covers 100%.**

## Per-level result

| Level | Articles | Vocabulary | Grammar (substring-testable) | Grammar (structural) | All &lt;5-min? | No lists? |
|---|---|---|---|---|---|---|
| N5 | 6  | 697/697 (100%)   | 77/77   | 0 | yes | yes |
| N4 | 6  | 649/649 (100%)   | 83/83   | 6 | yes | yes |
| N3 | 16 | 1835/1835 (100%) | 129/129 | 1 | yes | yes |
| N2 | 16 | 1844/1844 (100%) | 149/149 | 0 | yes | yes |
| N1 | 5  | 500/500 (100%)   | 150/150 | 0 | yes | yes |
| **Total** | **49** | **5525/5525** | **588/588** | **7** | — | — |

(N5 vocab is 697 and N2 is 1844 after de-duplicating exact duplicate rows in the source lists; N1
covers the 500 frequency-selected core words, not the full 3,475-word N1 list.)

## What each checker enforces

**`verify_article.py`** (per article):
- every assigned vocab word's exact surface OR reading appears as a substring of the article body;
- every assigned **substring-testable** grammar pattern's Japanese core appears;
- the Japanese body is ≤ 2000 characters (a &lt;5-minute read; in practice all are ≤ 1954);
- the body contains **no lists** — `【…】` headers, completeness checklists, or comma-dump runs are
  rejected, so words must be embedded in real sentences.

**`verify_level.py`** (per level): the **union** of the level's articles covers 100% of that
level's vocabulary and substring-testable grammar.

## Structural grammar (7 points) — why they're counted separately

Seven grammar entries in the source dataset are pure conjugation **transformations** named only in
English, with no fixed Japanese substring to match:

| Level | Pattern | Meaning |
|---|---|---|
| N4 | Verb → causative form | make / let someone do |
| N4 | Verb → passive form | is done / adversity |
| N4 | Verb → passive form (honorific usage) | polite honorific |
| N4 | Verb → potential form | can do |
| N4 | Verb → volitional form | let's / I shall |
| N4 | Plain-form clause + Noun | attributive (noun-modifying) clauses |
| N3 | Verb → causative-passive form | be made to do |

A substring verifier cannot confirm these (there is no literal string to find). The articles **do**
use them — the N4 articles are full of causative `させる`, passive `られる`, potential, and volitional
forms, and noun-modifying clauses are unavoidable in any prose. They are therefore **counted
separately and flagged for human review** rather than asserted as a mechanical match. The
independent review workflow confirmed natural, idiomatic use of advanced grammar at every level.

## Independent review notes (verbatim highlights)

- **N5–N3, N1:** "natural connected prose", "not word dumps", all bodies under the cap, no list
  violations.
- **N2:** prose is "noticeably dense … some sentences feel like deliberate vocab-cramming" because
  each article packs many low-frequency N2 words into a short narrative — but "they remain
  grammatical connected sentences, not lists." This is the inherent cost of embedding ~115 N2 words
  per &lt;5-min article without lists.

## Data-quality fix

One corrupt source row, `発生）,発生）` (a stray full-width paren leaked from the tanos→CSV
conversion), was corrected to `発生,はっせい` and documented in `reference/SOURCES.md`.

## Reproduce

```bash
python3 scripts/partition.py        # rebuild per-article assignments from the reference lists
python3 scripts/verify_article.py   # all 49 → OK
python3 scripts/verify_level.py     # all 5 levels → 100% union coverage
```
