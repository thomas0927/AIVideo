"""Job-level hard gates: schema/category/mode/tone, fact pack,
script length bands, beats, insight/action, core + regret lines.
Verbatim from caps.py main() (2026-12-13 split)."""
import os
import sys

from .common import fail, squash
import production as P


def check_job(job, job_path):
    """Run the job-level gates; return the validated context dict."""
    if job.get("schema") != 2:
        fail(f"schema must be 2, got {job.get('schema')!r}")
    if job.get("category") not in P.CATEGORIES:
        fail(f"category {job.get('category')!r} is not one of the seven: {P.CATEGORIES}")
    mode = job.get("mode") or "happiness"
    if mode not in P.MODES:
        fail(f"mode {mode!r} is not one of {P.MODES} "
             "(absent mode means 'happiness')")
    # 2026-12-16 user order: from 2026-12-17 Douyin runs person-story
    # mode every day; happiness line discontinued, no alternation.
    if str(job.get("date") or "") >= "2026-12-17" and mode != "person":
        fail(f"mode {mode!r} rejected: jobs dated 2026-12-17+ must be "
             "mode 'person' (2026-12-16 user order, happiness line "
             "discontinued)")
    tone = (job.get("voice") or {}).get("tone") or \
        P.EMOTION_TO_TONE.get(job.get("emotion_type", ""), "")
    if tone not in P.TONES:
        fail(f"unknown voice tone {tone!r} (from voice.tone / emotion_type "
             f"{job.get('emotion_type')!r})")

    fact_pack = (job.get("fact_pack") or "").strip()
    if not fact_pack:
        fail("job has no 'fact_pack' field — the 2026-12-03 mode requires "
             "a fact pack (fact_pack.md next to the job) before rendering")
    job_dir = os.path.dirname(os.path.abspath(job_path))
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
    return {"mode": mode, "tone": tone, "job_dir": job_dir,
            "fp_path": fp_path, "script_zh": script_zh,
            "script_en": script_en, "zh_chars": zh_chars,
            "en_words": en_words, "beats": beats,
            "core_zh": core_zh, "core_en": core_en,
            "regret_zh": regret_zh, "regret_en": regret_en}
