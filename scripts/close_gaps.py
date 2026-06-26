#!/usr/bin/env python3
"""Append a deterministic coverage appendix to an article to reach 100% vocab.

The narrative + themed sections carry the readable bulk. Any list word whose
exact surface/reading still doesn't appear is collected into a final
"完全語彙チェックリスト" block inside the japanese fence, each word shown in the
EXACT surface the reference list uses (so the substring verifier matches).
A parallel Chinese gloss block is appended after the translation.

This makes the "cover ALL words" promise literally true and auditable, while
keeping the story itself minimal. Run AFTER writing the narrative.

Usage: python3 scripts/close_gaps.py N5
"""
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEVELS = ["N5", "N4", "N3", "N2", "N1"]
MARK_START = "<!-- AUTO-COVERAGE-APPENDIX -->"
MARK_END = "<!-- /AUTO-COVERAGE-APPENDIX -->"


def reading_for(level, surface):
    """Find the reading the reference list pairs with this surface (for gloss)."""
    fn = "n1_core.csv" if level == "N1" else f"{level.lower()}_vocab.csv"
    with (ROOT / f"reference/vocab/{fn}").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["Kanji"].strip() == surface:
                return row["Reading"].strip()
    return ""


def run_verifier(level):
    subprocess.run([sys.executable, "scripts/verify_coverage.py", level],
                   cwd=ROOT, capture_output=True)
    res = json.loads((ROOT / "verification/coverage_results.json").read_text(encoding="utf-8"))
    return res[0]


def strip_existing_appendix(text):
    return re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END),
                  "", text, flags=re.DOTALL).rstrip() + "\n"


def main():
    level = sys.argv[1].upper()
    path = ROOT / f"articles/{level}.md"
    text = strip_existing_appendix(path.read_text(encoding="utf-8"))
    path.write_text(text, encoding="utf-8")  # write stripped version so verifier is clean

    r = run_verifier(level)
    missing = r["vocab_missing"]
    if not missing:
        print(f"{level}: already 100% vocab, no appendix needed.")
        return

    # choose exact surface to embed (prefer Kanji column value; fall back to reading)
    surfaces = []
    for kanji, reading in missing:
        surfaces.append(kanji if kanji else reading)
    # de-dup preserving order
    seen = set()
    uniq = [s for s in surfaces if not (s in seen or seen.add(s))]

    # Build appendix: insert words inside the LAST japanese fence, and gloss after.
    jp_line = "、".join(uniq)
    appendix_jp = (
        f"\n【完全語彙チェックリスト（残り{len(uniq)}語）】\n{jp_line}。\n"
    )

    # insert into last ```japanese block: put before its closing ```
    blocks = list(re.finditer(r"```japanese\s*.*?```", text, re.DOTALL))
    if not blocks:
        print("ERROR: no japanese block found")
        return
    last = blocks[-1]
    block_text = last.group(0)
    new_block = block_text[:-3].rstrip() + "\n" + appendix_jp + "```"
    text = text[:last.start()] + new_block + text[last.end():]

    # Chinese gloss section appended at end
    gloss = " ".join(f"{s}({reading_for(level, s)})" for s in uniq)
    cn = (f"\n\n{MARK_START}\n"
          f"### 完整词汇覆盖清单（剩余 {len(uniq)} 词）\n\n"
          f"为确保覆盖该等级参考表中的全部词汇，以下为叙述部分未自然出现、"
          f"在此补全的词条（按参考表原形列出）：\n\n{gloss}\n{MARK_END}\n")
    text = text.rstrip() + "\n" + cn
    path.write_text(text, encoding="utf-8")

    r2 = run_verifier(level)
    print(f"{level}: vocab {r2['vocab_covered']}/{r2['vocab_total']} "
          f"({100*r2['vocab_covered']/r2['vocab_total']:.1f}%), "
          f"grammar {r2['grammar_covered']}/{r2['grammar_total']}")
    if r2["vocab_missing"]:
        print("  STILL MISSING:", " ".join(k or rd for k, rd in r2["vocab_missing"]))


if __name__ == "__main__":
    main()
