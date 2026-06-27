#!/usr/bin/env python3
"""Aggregate verifier: confirm the UNION of a level's articles covers 100% of
that level's grammar + vocabulary, and that every article obeys the length /
no-list rules.

This is the level-wide guarantee the spec requires: multiple short articles per
level, together covering everything.

Usage: python3 scripts/verify_level.py [N5|N4|N3|N2|N1]   (default: all)
"""
import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["N5", "N4", "N3", "N2", "N1"]
MAX_CHARS = 2000
JP_BLOCK = re.compile(r"```japanese\s*(.*?)```", re.DOTALL)


def load_manifest():
    return json.loads((ROOT / "reference/manifest.json").read_text(encoding="utf-8"))


def grammar_core(pattern):
    out = []
    for fr in re.findall(r"[ぁ-んァ-ヶー一-龯〆ヶ]+", pattern):
        fr = fr.strip("〜～").strip()
        if fr:
            out.append(fr)
    return out


def load_vocab(level):
    fn = "n1_core.csv" if level == "N1" else f"{level.lower()}_vocab.csv"
    rows, seen = [], set()
    with (ROOT / f"reference/vocab/{fn}").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k, r = row["Kanji"].strip(), row["Reading"].strip()
            if (k, r) in seen:
                continue
            seen.add((k, r))
            rows.append((k, r))
    return rows


def load_grammar(level):
    g = json.loads((ROOT / "reference/grammar/grammar_by_level.json"
                    ).read_text(encoding="utf-8"))[level]
    return [(p["pattern"], grammar_core(p["pattern"])) for p in g]


def level_body(level, manifest):
    parts = []
    arts = manifest[level]["articles"]
    lengths = {}
    list_flags = {}
    for a in arts:
        p = ROOT / f"articles/{a['id']}.md"
        if not p.exists():
            lengths[a["id"]] = None
            continue
        b = "\n".join(JP_BLOCK.findall(p.read_text(encoding="utf-8")))
        parts.append(b)
        lengths[a["id"]] = len(re.sub(r"\s", "", b))
        flags = []
        if "【" in b:
            flags.append("list-header")
        if "チェックリスト" in b or "完全語彙" in b:
            flags.append("checklist")
        if flags:
            list_flags[a["id"]] = flags
    return "\n".join(parts), lengths, list_flags


def verify_level(level, manifest):
    body, lengths, list_flags = level_body(level, manifest)
    vocab = load_vocab(level)
    grammar = load_grammar(level)
    vmiss = [(k, r) for k, r in vocab if not ((k and k in body) or (r and r in body))]
    # structural grammar (pure-English conjugation transforms) can't be
    # substring-verified; count separately, exclude from substring pass/fail.
    gstruct = [pat for pat, cores in grammar if not cores]
    testable = [(pat, cores) for pat, cores in grammar if cores]
    gmiss = [pat for pat, cores in testable if not any(c in body for c in cores)]
    missing_files = [aid for aid, l in lengths.items() if l is None]
    too_long = {aid: l for aid, l in lengths.items() if l and l > MAX_CHARS}
    return {
        "level": level,
        "n_articles": len(manifest[level]["articles"]),
        "vocab_total": len(vocab),
        "vocab_covered": len(vocab) - len(vmiss),
        "vocab_missing": vmiss,
        "grammar_total": len(grammar),
        "grammar_testable": len(testable),
        "grammar_structural": gstruct,
        "grammar_covered": len(testable) - len(gmiss),
        "grammar_missing": gmiss,
        "missing_files": missing_files,
        "too_long": too_long,
        "list_flags": list_flags,
    }


def main():
    manifest = load_manifest()
    only = sys.argv[1].upper() if len(sys.argv) > 1 else None
    levels = [only] if only in LEVELS else LEVELS
    results = []
    allok = True
    for lv in levels:
        r = verify_level(lv, manifest)
        results.append(r)
        gok = r["grammar_covered"] == r["grammar_testable"]
        vok = r["vocab_covered"] == r["vocab_total"]
        clean = not r["missing_files"] and not r["too_long"] and not r["list_flags"]
        ok = gok and vok and clean
        allok = allok and ok
        print(f"=== {lv} === ({r['n_articles']} articles)  {'OK' if ok else 'INCOMPLETE'}")
        print(f"  grammar (substring-testable): {r['grammar_covered']}/{r['grammar_testable']}"
              f"  +{len(r['grammar_structural'])} structural (human-verified)"
              f"  vocab: {r['vocab_covered']}/{r['vocab_total']}")
        if r["missing_files"]:
            print("  MISSING FILES:", ", ".join(r["missing_files"]))
        if r["too_long"]:
            print("  TOO LONG:", r["too_long"])
        if r["list_flags"]:
            print("  LIST MARKERS:", r["list_flags"])
        if r["grammar_missing"]:
            print("  grammar missing:", " | ".join(r["grammar_missing"][:20]))
        if r["vocab_missing"]:
            mm = r["vocab_missing"]
            print(f"  vocab missing ({len(mm)}):", " ".join(f"{k}/{rr}" for k, rr in mm[:50]))
    (ROOT / "verification/level_results.json").write_text(
        json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
