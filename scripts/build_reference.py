#!/usr/bin/env python3
"""Process downloaded source data into clean per-level reference lists.

Inputs (already downloaded into reference/):
  - reference/grammar/grammar.json            (jkindrix/japanese-language-data, CC-BY-SA)
  - reference/vocab/n{5..1}_vocab.csv         (Bluskyo/JLPT_Vocabulary, tanos.co.uk)
  - reference/frequency/ja_frequency_opensubtitles2018.txt (hermitdave/FrequencyWords)

Outputs:
  - reference/grammar/grammar_N{level}.md     human-readable grammar list per level
  - reference/grammar/grammar_by_level.json   {level: [patterns...]}
  - reference/vocab/n1_core.csv               N1 words that also appear in the
                                              frequency list, ranked by frequency
  - reference/coverage_targets.json           machine-readable targets the verifier uses
"""
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAMMAR_JSON = ROOT / "reference/grammar/grammar.json"
FREQ_FILE = ROOT / "reference/frequency/ja_frequency_opensubtitles2018.txt"
VOCAB_DIR = ROOT / "reference/vocab"
LEVELS = ["N5", "N4", "N3", "N2", "N1"]

# How many N1 words to keep as "core" (top by corpus frequency).
N1_CORE_COUNT = 500


def load_grammar_by_level():
    data = json.loads(GRAMMAR_JSON.read_text(encoding="utf-8"))
    points = data["grammar_points"]
    by_level = {lv: [] for lv in LEVELS}
    for p in points:
        lv = p.get("level")
        if lv in by_level:
            by_level[lv].append(p)
    return by_level


def write_grammar_lists(by_level):
    out = {}
    for lv in LEVELS:
        pts = sorted(by_level[lv], key=lambda x: x["id"])
        out[lv] = [{"id": p["id"], "pattern": p["pattern"],
                    "meaning_en": p.get("meaning_en", "")} for p in pts]
        md = [f"# JLPT {lv} Grammar Points ({len(pts)})",
              "",
              "Source: jkindrix/japanese-language-data (CC-BY-SA 4.0)",
              "",
              "| # | Pattern | Meaning |",
              "|---|---|---|"]
        for i, p in enumerate(pts, 1):
            pat = p["pattern"].replace("|", "\\|")
            mean = p.get("meaning_en", "").replace("|", "\\|")
            md.append(f"| {i} | {pat} | {mean} |")
        (ROOT / f"reference/grammar/grammar_{lv}.md").write_text(
            "\n".join(md) + "\n", encoding="utf-8")
    (ROOT / "reference/grammar/grammar_by_level.json").write_text(
        json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return out


def load_freq_rank():
    """Return {surface: rank} where rank 1 == most frequent."""
    rank = {}
    with FREQ_FILE.open(encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            parts = line.split()
            if not parts:
                continue
            rank[parts[0]] = i
    return rank


def load_vocab(level):
    rows = []
    with (VOCAB_DIR / f"{level.lower()}_vocab.csv").open(encoding="utf-8") as f:
        r = csv.DictReader(f)
        for row in r:
            rows.append((row["Kanji"].strip(), row["Reading"].strip()))
    return rows


def select_n1_core(freq_rank):
    """N1 words ranked by how frequently they appear in the corpus.

    Honesty rules so "N1 core" really means *N1*:
      1. Match on the WRITTEN SURFACE (Kanji column), not the reading. Matching
         on reading inflates rare kanji whose kana form is a common lower-level
         word (e.g. 貴女 borrowing the frequency of あなた, which is N5).
      2. Exclude any N1 entry whose surface OR reading already appears at a
         lower level (N5-N2) — cumulative lists must not re-introduce words.
    """
    lower_surfaces = set()
    lower_readings = set()
    for lv in ["N5", "N4", "N3", "N2"]:
        for kanji, reading in load_vocab(lv):
            lower_surfaces.add(kanji)
            lower_readings.add(reading)

    n1 = load_vocab("N1")
    scored = []
    for kanji, reading in n1:
        if kanji in lower_surfaces or reading in lower_readings:
            continue  # already taught at a lower level
        if kanji in freq_rank:
            scored.append((freq_rank[kanji], kanji, reading))
    scored.sort()
    core = scored[:N1_CORE_COUNT]
    with (VOCAB_DIR / "n1_core.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["Kanji", "Reading", "FreqRank"])
        for rankv, kanji, reading in core:
            w.writerow([kanji, reading, rankv])
    return core, len(n1)


def main():
    by_level = load_grammar_by_level()
    grammar_out = write_grammar_lists(by_level)
    freq_rank = load_freq_rank()
    n1_core, n1_total = select_n1_core(freq_rank)

    targets = {
        "grammar_counts": {lv: len(grammar_out[lv]) for lv in LEVELS},
        "vocab_counts": {lv: len(load_vocab(lv)) for lv in LEVELS},
        "n1_core_count": len(n1_core),
        "n1_total": n1_total,
        "freq_entries": len(freq_rank),
    }
    (ROOT / "reference/coverage_targets.json").write_text(
        json.dumps(targets, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(targets, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
