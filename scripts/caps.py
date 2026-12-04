#!/usr/bin/env python3
"""Validate a schema-2 job against the Editorial Constitution and write
the two platform caption files (T4 rewrite, 2026-11-12).

Hard rules (fail = exit 1):
  - schema == 2; category is one of the seven constitution columns
  - voice.tone (or the emotion_type mapping) is a known tone
  - script_zh is 200-380 chars; script_en non-empty, 110-190 words
    (55-110s band since 2026-12-03, 《你习以为常的幸福》 mode; was
    60-120 chars / 30-90 words for the old 25-40s band)
  - fact_pack: the job must name a fact pack file (relative to the job
    directory) and it must exist — no fact pack, no render (2026-12-03:
    every number and every quote in the script must trace to a
    verified source recorded in the fact pack)
  - beats >= 3, every beat has non-empty en + zh, and the beats joined
    reproduce script_en / script_zh exactly (whitespace-insensitive) —
    subtitles can never drift from the validated scripts
  - insight non-empty
  - action XOR action_waiver: exactly one of them non-empty
    (constitution: an action is expected; a pure blessing piece must
    say why it is waived)
  - core_line_zh appears verbatim in script_zh, core_line_en in
    script_en (the cover must keep the promise the script makes)
  - regret_line_zh appears verbatim in script_zh, regret_line_en in
    script_en (2026-12-04: the regret turn is a mandatory structural
    step — the job must name the concrete regret sentence in each
    script, the one the core line flips; whether the named sentence
    is a real regret point remains editorial judgment, checked at
    the QC regret gate)
  - dedication + dedication_en non-empty (every video is a gift for
    someone specific — self-check question 5, on disk)
  - captions: ig_en non-empty; dy_desc non-empty and <= 40 chars;
    dy_note <= 80 chars; tags_ig 0-3; tags_dy 0-5
Soft warnings (printed, not fatal):
  - en-words / zh-chars ratio outside 0.40-0.70 (possible literal
    translation or a missing/extra beat — a human should look)

Writes:
  caption-ig.txt  caption body + gift line + brand line + hashtags
  caption-dy.txt  desc + note + gift line + brand line + tags
Tag/content matching itself is editorial judgment; the script only
checks counts and presence.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production as P

BRAND_EN = "A Little Better, Every Day."
BRAND_ZH = "每天一点美好，每天一点成长。"


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def squash(s):
    return re.sub(r"\s+", "", s or "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)

    if job.get("schema") != 2:
        fail(f"schema must be 2, got {job.get('schema')!r}")
    if job.get("category") not in P.CATEGORIES:
        fail(f"category {job.get('category')!r} is not one of the seven: {P.CATEGORIES}")
    tone = (job.get("voice") or {}).get("tone") or \
        P.EMOTION_TO_TONE.get(job.get("emotion_type", ""), "")
    if tone not in P.TONES:
        fail(f"unknown voice tone {tone!r} (from voice.tone / emotion_type "
             f"{job.get('emotion_type')!r})")

    fact_pack = (job.get("fact_pack") or "").strip()
    if not fact_pack:
        fail("job has no 'fact_pack' field — the 2026-12-03 mode requires "
             "a fact pack (fact_pack.md next to the job) before rendering")
    job_dir = os.path.dirname(os.path.abspath(args.job))
    fp_path = fact_pack if os.path.isabs(fact_pack) else os.path.join(job_dir, fact_pack)
    if not os.path.isfile(fp_path):
        fail(f"fact_pack file not found: {fp_path} — no fact pack, no render")

    script_zh = (job.get("script_zh") or "").strip()
    script_en = (job.get("script_en") or "").strip()
    zh_chars = len(squash(script_zh))
    if not (200 <= zh_chars <= 380):
        fail(f"script_zh is {zh_chars} chars, must be 200-380")
    en_words = len(script_en.split())
    if not script_en:
        fail("script_en is empty")
    if not (110 <= en_words <= 190):
        fail(f"script_en is {en_words} words, must be 110-190 for the 55-110s band")
    ratio = en_words / max(zh_chars, 1)
    if not (0.40 <= ratio <= 0.70):
        print(f"WARN: en/zh length ratio {ratio:.2f} outside 0.40-0.70 — "
              f"check for literal translation or a missing beat", file=sys.stderr)

    beats = job.get("beats") or []
    if len(beats) < 3:
        fail(f"beats has {len(beats)} entries, need >= 3")
    for i, b in enumerate(beats):
        if not (b.get("en") or "").strip() or not (b.get("zh") or "").strip():
            fail(f"beat {i} has an empty en or zh text")
    if squash("".join(b["zh"] for b in beats)) != squash(script_zh):
        fail("beats' zh texts joined do not reproduce script_zh")
    if squash(" ".join(b["en"] for b in beats)) != squash(script_en):
        fail("beats' en texts joined do not reproduce script_en")

    if not (job.get("insight") or "").strip():
        fail("insight is empty — every piece needs a cognitive increment")
    action = (job.get("action") or "").strip()
    waiver = (job.get("action_waiver") or "").strip()
    if bool(action) == bool(waiver):
        fail("exactly one of action / action_waiver must be non-empty")

    core_zh = (job.get("core_line_zh") or "").strip()
    core_en = (job.get("core_line_en") or "").strip()
    if not core_zh or core_zh not in script_zh:
        fail(f"core_line_zh {core_zh!r} does not appear verbatim in script_zh")
    if not core_en or core_en not in script_en:
        fail(f"core_line_en {core_en!r} does not appear verbatim in script_en")

    regret_zh = (job.get("regret_line_zh") or "").strip()
    regret_en = (job.get("regret_line_en") or "").strip()
    if not regret_zh or regret_zh not in script_zh:
        fail(f"regret_line_zh {regret_zh!r} missing or not verbatim in script_zh "
             "— the regret turn is a mandatory step (2026-12-04): name the "
             "concrete regret sentence (a specific person, a specific missed "
             "thing) that the core line flips")
    if not regret_en or regret_en not in script_en:
        fail(f"regret_line_en {regret_en!r} missing or not verbatim in script_en "
             "— the regret turn is a mandatory step (2026-12-04)")

    dedication = (job.get("dedication") or "").strip()
    dedication_en = (job.get("dedication_en") or "").strip()
    if not dedication or not dedication_en:
        fail("dedication and dedication_en are both required (gift recipient)")

    c = job.get("captions") or {}
    ig_en = (c.get("ig_en") or "").strip()
    dy_desc = (c.get("dy_desc") or "").strip()
    dy_note = (c.get("dy_note") or "").strip()
    tags_ig = c.get("tags_ig") or []
    tags_dy = c.get("tags_dy") or []
    if not ig_en:
        fail("captions.ig_en is empty")
    if not dy_desc:
        fail("captions.dy_desc is empty")
    if len(dy_desc) > 40:
        fail(f"dy_desc is {len(dy_desc)} chars, exceeds 40")
    if len(dy_note) > 80:
        fail(f"dy_note is {len(dy_note)} chars, exceeds 80")
    if len(tags_ig) > 3:
        fail(f"tags_ig has {len(tags_ig)} tags, max 3")
    if len(tags_dy) > 5:
        fail(f"tags_dy has {len(tags_dy)} tags, max 5")

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "caption-ig.txt"), "w", encoding="utf-8") as f:
        f.write(ig_en + "\n\n"
                + f"🎁 {dedication_en}\n"
                + "Every video is a gift for your life. " + BRAND_EN + "\n")
        if tags_ig:
            f.write("\n" + " ".join(tags_ig) + "\n")
    with open(os.path.join(args.out_dir, "caption-dy.txt"), "w", encoding="utf-8") as f:
        f.write("[Description field]\n" + dy_desc + "\n")
        if dy_note:
            f.write(dy_note + "\n")
        f.write(f"\n🎁 {dedication}\n"
                f"每条视频，都是一份人生礼物。{BRAND_ZH}\n")
        if tags_dy:
            f.write("\n[Tags]\n" + " ".join("#" + t.lstrip("#") for t in tags_dy) + "\n")
    print(f"OK: job validated (zh {zh_chars} chars, en {en_words} words, "
          f"{len(beats)} beats, tone {tone}); captions written")


if __name__ == "__main__":
    main()
