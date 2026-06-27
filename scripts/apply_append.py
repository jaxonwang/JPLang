#!/usr/bin/env python3
"""Apply append-only repairs: insert added_jp into the article's japanese block
and added_zh into the translation section.

Input: JSON array of {id, added_jp, added_zh} (argv[1]).
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def apply_one(o):
    aid = o["id"]
    p = ROOT / f"articles/{aid}.md"
    text = p.read_text(encoding="utf-8")
    added_jp = o.get("added_jp", "").strip()
    added_zh = o.get("added_zh", "").strip()
    if not added_jp:
        return False
    added_jp = re.sub(r"^```\w*\s*", "", added_jp)
    added_jp = re.sub(r"\s*```$", "", added_jp).strip()

    # insert before the closing ``` of the LAST japanese block
    m = list(re.finditer(r"```japanese\s*.*?```", text, re.DOTALL))[-1]
    block = m.group(0)
    new_block = block[:-3].rstrip() + "\n\n" + added_jp + "\n```"
    text = text[:m.start()] + new_block + text[m.end():]

    # append translation
    if added_zh:
        text = text.rstrip() + "\n\n" + added_zh + "\n"

    p.write_text(text, encoding="utf-8")
    return True


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [data]
    n = sum(1 for o in data if o and apply_one(o))
    print(f"applied appends to {n} articles")


if __name__ == "__main__":
    main()
