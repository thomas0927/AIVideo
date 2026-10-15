#!/usr/bin/env python3
"""Validate caption/tag lengths from job.json and write caption txt files.

Rules (from the 2026-10-12 Douyin spec + IG caption spec):
  - dy_desc: <= 40 Chinese chars (over 40 must be shortened before publish)
  - dy_intro: 250-350 chars, colloquial, de-AI'd; must match video content
    (content match is the agent's judgment; this only checks length)
  - tags_dy: 4-5 tags, big-category -> vertical
  - tags_ig: 4-6 tags, big/small mixed; every tag must appear in ig_en
Exits 1 with a clear message on any violation.

Writes:
  caption-ig.txt  - ig_en + tags_ig (ready for --caption-file)
  caption-dy.txt  - labeled TITLE / INTRO / TAGS sections for the agent's
                    Douyin browser step (title field / description field)
"""
import argparse
import json
import os
import sys


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    c = job.get("captions") or {}

    dy_desc = (c.get("dy_desc") or "").strip()
    dy_intro = (c.get("dy_intro") or "").strip()
    tags_dy = c.get("tags_dy") or []
    tags_ig = c.get("tags_ig") or []
    ig_en = (c.get("ig_en") or "").strip()

    if not dy_desc:
        fail("captions.dy_desc is empty")
    if len(dy_desc) > 40:
        fail("dy_desc is %d chars, exceeds 40: %s" % (len(dy_desc), dy_desc[:40]))
    if not (250 <= len(dy_intro) <= 350):
        fail("dy_intro is %d chars, must be 250-350" % len(dy_intro))
    if not (4 <= len(tags_dy) <= 5):
        fail("tags_dy has %d tags, need 4-5" % len(tags_dy))
    if not (4 <= len(tags_ig) <= 6):
        fail("tags_ig has %d tags, need 4-6" % len(tags_ig))
    if not ig_en:
        fail("captions.ig_en is empty")
    missing = [t for t in tags_ig if t not in ig_en]
    if missing:
        fail("tags_ig entries missing from ig_en caption: %s" % missing)

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "caption-ig.txt"), "w",
              encoding="utf-8") as f:
        f.write(ig_en + "\n\n" + " ".join(tags_ig) + "\n")
    with open(os.path.join(args.out_dir, "caption-dy.txt"), "w",
              encoding="utf-8") as f:
        f.write("[Title field]\n" + dy_desc + "\n\n"
                "[Description field]\n" + dy_intro + "\n\n"
                "[Tags - appended to description]\n" + " ".join(tags_dy) + "\n")
    print("OK: captions validated and written")


if __name__ == "__main__":
    main()
