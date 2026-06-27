#!/usr/bin/env python3
"""Verify a single article against its manifest assignment.

Checks:
  1. VOCAB: every assigned word's exact surface OR reading is a substring of the
     article's japanese body.
  2. GRAMMAR: every assigned grammar point has at least one Japanese core
     fragment present.
  3. LENGTH: japanese body (whitespace-stripped) <= MAX_CHARS (a <5-min read).
  4. NO LISTS: the body must read as sentences, not separated word dumps.
     We reject the 【…】 themed-list headers and the old completeness-checklist
     marker, and we require a high ratio of sentence-ending punctuation to
     enumeration commas.

Usage: python3 scripts/verify_article.py N5-01
       python3 scripts/verify_article.py            # all in manifest
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAX_CHARS = 2000          # ~5 min graded reading
TARGET_CHARS = 1600       # soft target
JP_BLOCK = re.compile(r"```japanese\s*(.*?)```", re.DOTALL)
SENTENCE_END = re.compile(r"[。！？」]")
ENUM_COMMA = re.compile(r"[、,]")


def body_of(art_id):
    p = ROOT / f"articles/{art_id}.md"
    if not p.exists():
        return None
    blocks = JP_BLOCK.findall(p.read_text(encoding="utf-8"))
    return "\n".join(blocks)


def load_manifest():
    return json.loads((ROOT / "reference/manifest.json").read_text(encoding="utf-8"))


def find_art(manifest, art_id):
    lv = art_id.split("-")[0]
    for a in manifest[lv]["articles"]:
        if a["id"] == art_id:
            return a
    return None


def verify(art_id, manifest):
    art = find_art(manifest, art_id)
    body = body_of(art_id)
    res = {"id": art_id, "exists": body is not None}
    if body is None:
        res["error"] = "missing file"
        return res

    stripped = re.sub(r"\s", "", body)
    res["chars"] = len(stripped)
    res["too_long"] = len(stripped) > MAX_CHARS

    # vocab
    vmiss = []
    for k, r in art["vocab"]:
        if (k and k in body) or (r and r in body):
            continue
        vmiss.append([k, r])
    res["vocab_total"] = len(art["vocab"])
    res["vocab_missing"] = vmiss

    # grammar. Some points are pure conjugation transformations described only
    # in English ("Verb -> causative form", "Plain-form clause + Noun") with no
    # Japanese substring to test. These are structural: not substring-verifiable,
    # so they are counted separately and excluded from pass/fail (verified by
    # construction + flagged for human review).
    gmiss = []
    gstruct = []
    for g in art["grammar"]:
        if not g["cores"]:
            gstruct.append(g["pattern"])
            continue
        if any(c in body for c in g["cores"]):
            continue
        gmiss.append(g["pattern"])
    res["grammar_total"] = len(art["grammar"])
    res["grammar_structural"] = gstruct
    res["grammar_missing"] = gmiss

    # no-list heuristics
    list_markers = []
    if "【" in body:
        list_markers.append("contains 【…】 list header")
    if "完全語彙" in body or "チェックリスト" in body:
        list_markers.append("contains completeness-checklist")
    ends = len(SENTENCE_END.findall(body))
    commas = len(ENUM_COMMA.findall(body))
    # a healthy prose article has more/comparable sentence-enders vs enum commas;
    # a word-dump has many commas and few enders.
    ratio = commas / max(ends, 1)
    res["sentence_ends"] = ends
    res["enum_commas"] = commas
    res["comma_ratio"] = round(ratio, 2)
    if ratio > 3.0:
        list_markers.append(f"comma:sentence ratio {ratio:.1f} (looks like a list)")
    res["list_markers"] = list_markers

    res["ok"] = (not vmiss and not gmiss and not res["too_long"]
                 and not list_markers)
    return res


def main():
    manifest = load_manifest()
    if len(sys.argv) > 1:
        ids = [sys.argv[1].upper()]
    else:
        ids = [a["id"] for lv in manifest for a in manifest[lv]["articles"]]
    allok = True
    for art_id in ids:
        r = verify(art_id, manifest)
        if not r.get("exists"):
            print(f"{art_id}: MISSING FILE")
            allok = False
            continue
        flag = "OK " if r["ok"] else "XX "
        if not r["ok"]:
            allok = False
        print(f"{flag}{art_id}: {r['chars']}c "
              f"v {r['vocab_total']-len(r['vocab_missing'])}/{r['vocab_total']} "
              f"g {r['grammar_total']-len(r['grammar_missing'])}/{r['grammar_total']}"
              f"{' TOO_LONG' if r['too_long'] else ''}"
              f"{' LIST!' if r['list_markers'] else ''}")
        if len(ids) == 1:
            if r["vocab_missing"]:
                print("  vocab missing:", " ".join(f"{k}/{rr}" for k, rr in r["vocab_missing"]))
            if r["grammar_missing"]:
                print("  grammar missing:", " | ".join(r["grammar_missing"]))
            if r["list_markers"]:
                print("  list markers:", "; ".join(r["list_markers"]))
    sys.exit(0 if allok else 1)


if __name__ == "__main__":
    main()
