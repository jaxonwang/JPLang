#!/usr/bin/env python3
"""Trim an over-length article down to <=MAX_CHARS without losing any assigned
vocab/grammar coverage. Greedy: repeatedly drop the sentence whose removal keeps
full coverage and yields the largest size reduction, until under the cap.

Usage: python3 scripts/trim.py N3-03 [TARGET_CHARS]
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_CHARS = 2000
JP_BLOCK = re.compile(r"```japanese\s*(.*?)```", re.DOTALL)


def load_assign(aid):
    lv = aid.split("-")[0]
    m = json.loads((ROOT / "reference/manifest.json").read_text(encoding="utf-8"))
    for a in m[lv]["articles"]:
        if a["id"] == aid:
            return a
    raise SystemExit("no such article")


def covered(body, art):
    for k, r in art["vocab"]:
        if not ((k and k in body) or (r and r in body)):
            return False
    for g in art["grammar"]:
        if g["cores"] and not any(c in body for c in g["cores"]):
            return False
    return True


def chars(body):
    return len(re.sub(r"\s", "", body))


def main():
    aid = sys.argv[1].upper()
    target = int(sys.argv[2]) if len(sys.argv) > 2 else MAX_CHARS
    p = ROOT / f"articles/{aid}.md"
    text = p.read_text(encoding="utf-8")
    m = JP_BLOCK.search(text)
    body = m.group(1).strip()
    art = load_assign(aid)

    if not covered(body, art):
        print(f"{aid}: NOT fully covered before trim — aborting (fix coverage first)")
        return
    # split into sentences keeping the delimiter
    sents = re.findall(r"[^。！？\n]*[。！？]|\n+|[^。！？\n]+", body)
    sents = [s for s in sents if s.strip()]

    changed = True
    while chars("".join(sents)) > target and changed:
        changed = False
        best = None  # (size_after, index)
        for i in range(len(sents)):
            trial = sents[:i] + sents[i+1:]
            tb = "".join(trial)
            if covered(tb, art):
                size = chars(tb)
                if best is None or size < best[0]:
                    best = (size, i)
        if best is not None:
            del sents[best[1]]
            changed = True

    new_body = "".join(sents).strip()
    final = chars(new_body)
    if not covered(new_body, art):
        print(f"{aid}: trim would break coverage; aborted")
        return
    new_block = "```japanese\n" + new_body + "\n```"
    text = text[:m.start()] + new_block + text[m.end():]
    p.write_text(text, encoding="utf-8")
    print(f"{aid}: trimmed to {final} chars, coverage intact "
          f"({'OK' if final <= MAX_CHARS else 'STILL OVER'})")


if __name__ == "__main__":
    main()
