#!/usr/bin/env python3
"""Partition each level's grammar + vocabulary into article-sized chunks.

Design goals (from the new spec):
  - Every word must be embeddable inside a real sentence (no separated lists).
  - Each article must be a <5-minute read -> we cap the JP body and keep the
    per-article vocab load small (~VOCAB_PER_ARTICLE new words).
  - Multiple articles per level; their UNION covers 100% of the level's
    grammar + vocabulary.

Output: reference/manifest.json
  {
    "N5": {
      "articles": [
        {"id": "N5-01", "vocab": [[kanji,reading],...], "grammar": [{id,pattern,core},...]},
        ...
      ]
    }, ...
  }
"""
import csv
import json
import math
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["N5", "N4", "N3", "N2", "N1"]
VOCAB_PER_ARTICLE = 120  # new words embedded per article (keeps read < 5 min)


def load_vocab(level):
    fn = "n1_core.csv" if level == "N1" else f"{level.lower()}_vocab.csv"
    rows = []
    seen = set()
    with (ROOT / f"reference/vocab/{fn}").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k, r = row["Kanji"].strip(), row["Reading"].strip()
            key = (k, r)
            if key in seen:
                continue
            seen.add(key)
            rows.append([k, r])
    return rows


def grammar_core(pattern):
    frags = re.findall(r"[ぁ-んァ-ヶー一-龯〆ヶ]+", pattern)
    out = []
    for fr in frags:
        fr = fr.strip("〜～").strip()
        if fr:
            out.append(fr)
    return out


def load_grammar(level):
    g = json.loads((ROOT / "reference/grammar/grammar_by_level.json"
                    ).read_text(encoding="utf-8"))[level]
    return [{"id": p["id"], "pattern": p["pattern"],
             "meaning_en": p.get("meaning_en", ""),
             "cores": grammar_core(p["pattern"])} for p in g]


def main():
    manifest = {}
    for lv in LEVELS:
        vocab = load_vocab(lv)
        grammar = load_grammar(lv)
        n_articles = max(1, math.ceil(len(vocab) / VOCAB_PER_ARTICLE))
        # even-sized vocab slices
        per = math.ceil(len(vocab) / n_articles)
        vchunks = [vocab[i:i + per] for i in range(0, len(vocab), per)]
        n_articles = len(vchunks)
        # distribute grammar round-robin so each article carries some grammar
        gchunks = [[] for _ in range(n_articles)]
        for i, g in enumerate(grammar):
            gchunks[i % n_articles].append(g)
        arts = []
        for i in range(n_articles):
            arts.append({
                "id": f"{lv}-{i+1:02d}",
                "vocab": vchunks[i],
                "grammar": gchunks[i],
            })
        manifest[lv] = {
            "articles": arts,
            "vocab_total": len(vocab),
            "grammar_total": len(grammar),
        }
    (ROOT / "reference/manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # summary
    for lv in LEVELS:
        m = manifest[lv]
        sizes = [len(a["vocab"]) for a in m["articles"]]
        gsizes = [len(a["grammar"]) for a in m["articles"]]
        print(f"{lv}: {len(m['articles'])} articles, "
              f"vocab/art={min(sizes)}-{max(sizes)} (tot {m['vocab_total']}), "
              f"grammar/art={min(gsizes)}-{max(gsizes)} (tot {m['grammar_total']})")


if __name__ == "__main__":
    main()
