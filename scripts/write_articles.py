#!/usr/bin/env python3
"""Write article markdown files from a JSON array of workflow results.

Each result object: {id, title_jp, title_en, body_jp, translation_zh}
Input JSON path is given as argv[1] (a file containing the array).
Writes articles/<id>.md in the standard format with a ```japanese fenced body.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def write_one(o):
    aid = o["id"]
    body = o["body_jp"].strip()
    # safety: strip any stray code fences the model may have added
    body = re.sub(r"^```\w*\s*", "", body)
    body = re.sub(r"\s*```$", "", body).strip()
    md = (
        f"# JLPT {aid} — {o.get('title_jp','').strip()} "
        f"({o.get('title_en','').strip()})\n\n"
        f"```japanese\n{body}\n```\n\n"
        f"## 中文翻译\n\n{o.get('translation_zh','').strip()}\n"
    )
    (ROOT / f"articles/{aid}.md").write_text(md, encoding="utf-8")
    return aid


def main():
    data = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    if isinstance(data, dict):
        data = [data]
    n = 0
    for o in data:
        if o and o.get("id") and o.get("body_jp"):
            write_one(o)
            n += 1
    print(f"wrote {n} article files")


if __name__ == "__main__":
    main()
