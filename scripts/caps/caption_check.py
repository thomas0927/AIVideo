"""Caption/dedication/question gates + caption file writing.
Verbatim from caps.py main() (2026-12-13 split)."""
import os

from .common import BRAND_EN, BRAND_ZH, fail


def check_captions(job):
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
    # Fixed Douyin tags (user 2026-12-14): every daily piece carries
    # #英文 #慢速英语 #故事; remaining <=2 slots are content tags.
    if str(job.get("date") or "") >= "2026-12-15":
        have = {str(t).lstrip("#") for t in tags_dy}
        missing = [t for t in ("英文", "慢速英语", "故事") if t not in have]
        if missing:
            fail("tags_dy missing fixed tags " + ",".join("#"+t for t in missing)
                 + " (2026-12-14 user rule: #英文 #慢速英语 #故事 on every Douyin piece)")

    question_zh = (job.get("question_zh") or "").strip()
    question_en = (job.get("question_en") or "").strip()
    if not question_zh:
        fail("job has no 'question_zh' — the AI-search rule (2026-12-08) "
             "requires every piece to be named by the audience's verbatim "
             "question (问题原话命名), e.g. '为什么年纪越大，时间过得越快？'")
    if not question_en:
        fail("job has no 'question_en' — the AI-search rule (2026-12-08) "
             "requires the English verbatim question too (问题原话命名)")
    if question_zh not in dy_desc:
        fail(f"question_zh {question_zh!r} does not appear verbatim in "
             "captions.dy_desc — the Douyin publish title text must carry "
             "the verbatim question (AI-search rule, 2026-12-08)")
    if question_en not in ig_en:
        fail(f"question_en {question_en!r} does not appear verbatim in "
             "captions.ig_en — the English caption text must carry the "
             "verbatim question (AI-search rule, 2026-12-08)")
    return {"dedication": dedication, "dedication_en": dedication_en,
            "ig_en": ig_en, "dy_desc": dy_desc, "dy_note": dy_note,
            "tags_ig": tags_ig, "tags_dy": tags_dy,
            "question_zh": question_zh, "question_en": question_en}


def write_captions(out_dir, mode, tone, zh_chars, en_words, beats,
                   script_zh, script_en, core_zh, core_en, cap):
    ig_en, dy_desc, dy_note = cap["ig_en"], cap["dy_desc"], cap["dy_note"]
    tags_ig, tags_dy = cap["tags_ig"], cap["tags_dy"]
    dedication, dedication_en = cap["dedication"], cap["dedication_en"]
    question_zh, question_en = cap["question_zh"], cap["question_en"]
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "caption-ig.txt"), "w", encoding="utf-8") as f:
        f.write(ig_en + "\n\n"
                + f"🎁 {dedication_en}\n"
                + "Every video is a gift for your life. " + BRAND_EN + "\n")
        if tags_ig:
            f.write("\n" + " ".join(tags_ig) + "\n")
        f.write("\nFull text layer (question + core line + transcript, "
                "for AI search):\n"
                + f"Question: {question_en}\n"
                + f"Core line: {core_en}\n"
                + script_en + "\n")
    with open(os.path.join(out_dir, "caption-dy.txt"), "w", encoding="utf-8") as f:
        f.write("[Description field]\n" + dy_desc + "\n")
        if dy_note:
            f.write(dy_note + "\n")
        f.write(f"\n🎁 {dedication}\n"
                f"每条视频，都是一份人生礼物。{BRAND_ZH}\n")
        if tags_dy:
            f.write("\n[Tags]\n" + " ".join("#" + t.lstrip("#") for t in tags_dy) + "\n")
        f.write("\n全文文本层（问题＋核心句＋全文逐字稿，供 AI 搜索收录）：\n"
                + f"问题：{question_zh}\n"
                + f"核心句：{core_zh}\n"
                + script_zh + "\n")
    print(f"OK: job validated (mode {mode}, zh {zh_chars} chars, "
          f"en {en_words} words, {len(beats)} beats, tone {tone}); "
          "captions written")
