"""Person-mode gates: hero's-journey beat roles + gender hard gate.
Verbatim from caps.py main() (2026-12-13 split)."""
import os
import re

from .common import fail
from .story_v2 import check_story_v2
import production as P


def check_person(job, beats, regret_zh, regret_en, core_zh, core_en,
                 fp_path, job_dir):
    # Hero's-journey structure gate (2026-12-11): beat roles make
    # the acts mechanically checkable. Whether each act is well
    # written remains editorial judgment (QC regret gate).
    if job.get("story_structure") == "v2_20261216":
        check_story_v2(job, beats, regret_zh, regret_en,
                       core_zh, core_en)
    else:
        _check_hero(job, beats, regret_zh, regret_en, core_zh, core_en)
    _check_gender(job, beats, fp_path, job_dir)


def _check_hero(job, beats, regret_zh, regret_en, core_zh, core_en):
    def beat_roles(b):
        r = b.get("role")
        if isinstance(r, str):
            return [r]
        if isinstance(r, list):
            return r
        return []
    first_at = {}
    for i, b in enumerate(beats):
        roles = beat_roles(b)
        if not roles:
            fail(f"person mode: beat {i} has no 'role' — annotate each "
                 f"beat with its story act {P.PERSON_BEAT_ROLES}")
        for r in roles:
            if r not in P.PERSON_BEAT_ROLES:
                fail(f"person mode: beat {i} role {r!r} is not one of "
                     f"{P.PERSON_BEAT_ROLES}")
            first_at.setdefault(r, i)
    missing = [r for r in P.PERSON_REQUIRED_ROLES if r not in first_at]
    if missing:
        fail(f"person mode: missing story act(s) {missing} — beats must "
             "cover ordinary/fall/regret/transform/help/core")
    order = [first_at[r] for r in P.PERSON_BEAT_ROLES if r in first_at]
    if order != sorted(order):
        fail("person mode: story acts out of order — first occurrences "
             "must follow hook -> ordinary -> fall -> regret -> "
             "transform -> help -> core")
    regret_zh_text = "".join(b["zh"] for b in beats
                             if "regret" in beat_roles(b))
    regret_en_text = " ".join(b["en"] for b in beats
                              if "regret" in beat_roles(b))
    if regret_zh not in regret_zh_text or regret_en not in regret_en_text:
        fail("person mode: regret_line_zh/en must sit inside a "
             "regret-role beat")
    core_zh_text = "".join(b["zh"] for b in beats
                           if "core" in beat_roles(b))
    core_en_text = " ".join(b["en"] for b in beats
                            if "core" in beat_roles(b))
    if core_zh not in core_zh_text or core_en not in core_en_text:
        fail("person mode: core_line_zh/en must sit inside a "
             "core-role beat")

def _check_gender(job, beats, fp_path, job_dir):
    # Gender hard gate (2026-12-12): subject identity is written
    # down before generation, carried in every visual prompt, and
    # frame-checked before publish — prose rules alone let the
    # Bethany silhouette morph into an adult man.
    subject = job.get("subject")
    if not isinstance(subject, dict):
        fail("person mode: job has no 'subject' object — gender is a "
             "structured hard gate (2026-12-12): subject{name, "
             "gender: female|male, age_stages, body_features} is "
             "required before any generation")
    if not (subject.get("name") or "").strip():
        fail("person mode: subject.name is empty")
    gender = subject.get("gender")
    if gender not in ("female", "male"):
        fail(f"person mode: subject.gender {gender!r} is not one of "
             "('female', 'male') — write the protagonist's gender "
             "down before generation, do not leave it to the model")
    age_stages = subject.get("age_stages")
    if isinstance(age_stages, list):
        age_ok = bool(age_stages) and all(
            str(a).strip() for a in age_stages)
    else:
        age_ok = bool(str(age_stages or "").strip())
    if not age_ok:
        fail("person mode: subject.age_stages is empty — state the "
             "protagonist's age stage for each beat (e.g. 13-year-old "
             "girl -> young woman), prompts pick gender words by it")
    if "body_features" not in subject:
        fail("person mode: subject.body_features missing — state "
             "body features that must hold every beat (e.g. one arm, "
             "burn scars), or an explicit empty/none value")
    with open(fp_path, encoding="utf-8") as f:
        if "主人公档案" not in f.read():
            fail("person mode: fact pack has no 主人公档案 section — "
                 "gender / per-beat age stages / body features / "
                 "hair and dress identifiers are written there "
                 "before generation (2026-12-12 gender hard gate)")
    gender_words = {
        "female": r"\b(girl|woman|she|her|female)\b",
        "male": r"\b(boy|man|he|his|male)\b",
    }[gender]
    prompts = []
    visual_prompt = ((job.get("visual") or {}).get("prompt") or "").strip()
    if visual_prompt:
        prompts.append(("job.visual.prompt", visual_prompt))
    for i, b in enumerate(beats):
        bp = (b.get("visual_prompt") or b.get("prompt") or "").strip()
        if bp:
            prompts.append((f"beat {i} visual_prompt", bp))
    vp_path = os.path.join(job_dir, "visual_prompts.md")
    if os.path.isfile(vp_path):
        with open(vp_path, encoding="utf-8") as f:
            vp_text = f.read()
        sections = re.split(r"(?m)^#{2,}\s+", vp_text)
        # Drop the preamble before the first headed section; with
        # no headings the whole file is one prompt section.
        if len(sections) > 1:
            sections = sections[1:]
        for i, sec in enumerate(sections):
            if sec.strip():
                prompts.append((f"visual_prompts.md section {i + 1}", sec))
    if not prompts:
        fail("person mode: no visual prompt found (job.visual.prompt, "
             "beat visual_prompt, or visual_prompts.md) — every "
             "scene prompt must carry a gender word for "
             f"subject.gender={gender!r} before generation")
    for label, text in prompts:
        if not re.search(gender_words, text, re.IGNORECASE):
            fail(f"person mode: {label} carries no gender word for "
                 f"subject.gender={gender!r} (need one of "
                 f"{gender_words}) — silhouettes and back views are "
                 "not exempt; hair, build and dress must read as "
                 "the subject's gender, never neutral enough for "
                 "the model to animate into the other sex")
