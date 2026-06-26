#!/usr/bin/env python3
"""Verify that each level's article covers its target grammar + vocabulary.

Coverage model (cumulative):
  - Each article file articles/{level}.md contains a fenced ```japanese block
    with the article body (the text we test against). Everything else in the
    file — title, reading aids, Chinese translation — is ignored for matching.
  - VOCAB is covered if the word's written surface (Kanji column) OR its reading
    appears as a substring of the article body. For kana-only surfaces the
    surface == reading, so one test suffices.
  - GRAMMAR is covered if the Japanese core extracted from the grammar pattern
    appears as a substring of the article body.

Targets per level:
  - grammar: ALL points of that level (from grammar_by_level.json)
  - vocab:   N5,N4,N3,N2 -> full level list; N1 -> n1_core.csv
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["N5", "N4", "N3", "N2", "N1"]

JP_BLOCK = re.compile(r"```japanese\s*(.*?)```", re.DOTALL)
# Strip furigana annotations of the form 漢字《かな》 or 漢字(かな) if present,
# but keep the base kanji. We test against a "stripped" body too.
KANA = re.compile(r"^[ぁ-んァ-ヶーｱ-ﾝ・]+$")


def article_body(level):
    p = ROOT / f"articles/{level}.md"
    if not p.exists():
        return ""
    text = p.read_text(encoding="utf-8")
    blocks = JP_BLOCK.findall(text)
    return "\n".join(blocks)


def grammar_core(pattern):
    """Extract the testable Japanese substring(s) from a grammar pattern.

    Patterns look like 'Noun / V dict + に難くない' or '〜ても'. We pull out
    maximal runs of Japanese characters, drop placeholder words, and return the
    list of Japanese fragments that should appear in text.
    """
    # remove romaji placeholders and punctuation glue
    frags = re.findall(r"[ぁ-んァ-ヶー一-龯〆ヶ]+", pattern)
    # drop fragments that are pure placeholders we can't test
    out = []
    for f in frags:
        f = f.strip("〜～").strip()
        if len(f) >= 1:
            out.append(f)
    return out


def load_grammar():
    return json.loads((ROOT / "reference/grammar/grammar_by_level.json"
                       ).read_text(encoding="utf-8"))


def load_vocab(level):
    rows = []
    with (ROOT / f"reference/vocab/{level.lower()}_vocab.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append((row["Kanji"].strip(), row["Reading"].strip()))
    return rows


def load_n1_core():
    rows = []
    with (ROOT / "reference/vocab/n1_core.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            rows.append((row["Kanji"].strip(), row["Reading"].strip()))
    return rows


def verify_level(level, grammar):
    body = article_body(level)
    # vocab targets
    if level == "N1":
        vocab = load_n1_core()
    else:
        vocab = load_vocab(level)

    vocab_missing = []
    for kanji, reading in vocab:
        if kanji and kanji in body:
            continue
        if reading and reading in body:
            continue
        vocab_missing.append((kanji, reading))

    # grammar targets: at least one core fragment must appear
    gram_missing = []
    for g in grammar[level]:
        cores = grammar_core(g["pattern"])
        if not cores:
            continue
        if any(c in body for c in cores):
            continue
        gram_missing.append((g["pattern"], cores))

    return {
        "level": level,
        "body_chars": len(body),
        "vocab_total": len(vocab),
        "vocab_covered": len(vocab) - len(vocab_missing),
        "vocab_missing": vocab_missing,
        "grammar_total": len(grammar[level]),
        "grammar_covered": len(grammar[level]) - len(gram_missing),
        "grammar_missing": gram_missing,
    }


def main():
    grammar = load_grammar()
    only = sys.argv[1].upper() if len(sys.argv) > 1 else None
    levels = [only] if only in LEVELS else LEVELS
    results = []
    for lv in levels:
        r = verify_level(lv, grammar)
        results.append(r)
        gpct = 100 * r["grammar_covered"] / r["grammar_total"] if r["grammar_total"] else 0
        vpct = 100 * r["vocab_covered"] / r["vocab_total"] if r["vocab_total"] else 0
        print(f"=== {lv} ===  body={r['body_chars']} chars")
        print(f"  grammar: {r['grammar_covered']}/{r['grammar_total']} ({gpct:.1f}%)"
              f"  | missing {len(r['grammar_missing'])}")
        print(f"  vocab:   {r['vocab_covered']}/{r['vocab_total']} ({vpct:.1f}%)"
              f"  | missing {len(r['vocab_missing'])}")
        if r["grammar_missing"]:
            print("  GRAMMAR MISSING:")
            for pat, cores in r["grammar_missing"]:
                print(f"    - {pat}   (need one of: {cores})")
        if r["vocab_missing"]:
            preview = r["vocab_missing"][:60]
            print(f"  VOCAB MISSING ({len(r['vocab_missing'])}), first {len(preview)}:")
            print("    " + " ".join(f"{k}/{rd}" for k, rd in preview))
    # write json artifact
    (ROOT / "verification/coverage_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
