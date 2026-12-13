#!/usr/bin/env python3
"""Validate a schema-2 job against the Editorial Constitution and write
the two platform caption files (T4 rewrite, 2026-11-12).

Hard rules (fail = exit 1):
  - schema == 2; category is one of the seven constitution columns
  - mode is "happiness" or "person" when present (2026-12-11 dual-mode
    rotation); absent mode means "happiness", so every pre-existing
    job validates exactly as before
  - person mode only: every beat carries a `role` (one role string or
    a list) from production.PERSON_BEAT_ROLES; the required roles
    ordinary/fall/regret/transform/help/core all appear, first
    occurrences in canonical story order; regret_line_zh/en sit inside
    a regret-role beat and core_line_zh/en inside a core-role beat —
    the hero's-journey structure is mechanically checked, a missing
    act hard-fails. Happiness mode ignores beat roles entirely
  - voice.tone (or the emotion_type mapping) is a known tone
  - script_zh is 200-380 chars; script_en non-empty, 110-190 words
    (55-110s band since 2026-12-03, 《你习以为常的幸福》 mode; was
    60-120 chars / 30-90 words for the old 25-40s band)
  - person mode only, gender hard gate (2026-12-12, user: 性别需要
    区分，当前没有分 — gender lived only in rule prose, so the Bethany
    one-armed-girl silhouette was animated into a photorealistic adult
    man and caught only at frame QC): job.subject is required with
    name, gender ("female"|"male"), age_stages (per-beat age stages)
    and body_features; the fact pack must carry a 主人公档案 section;
    and every visual prompt (job.visual.prompt, any beat
    visual_prompt, and each headed section of visual_prompts.md next
    to the job) must contain a gender word for the subject's gender
    (female: girl/woman/she/her/female; male: boy/man/he/his/male —
    pick by age stage). No prompt source at all also hard-fails:
    gender is a pre-generation written field + a mandatory prompt
    word + a frame-QC item; missing any one, no render. Silhouettes
    and back views are not exempt. Happiness mode needs no subject
    (old jobs validate exactly as before)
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
  - question_zh / question_en non-empty, question_zh appears verbatim
    in captions.dy_desc and question_en verbatim in captions.ig_en
    (2026-12-08: AI-search rule — every piece is named by the
    audience's verbatim question (问题原话命名); the job carries no
    standalone title field, so dy_desc is the Douyin publish title
    text and ig_en is the English caption text, and the question
    must appear in the published title text itself)
  - dedication + dedication_en non-empty (every video is a gift for
    someone specific — self-check question 5, on disk)
  - captions: ig_en non-empty; dy_desc non-empty and <= 40 chars;
    dy_note <= 80 chars; tags_ig 0-3; tags_dy 0-5
  - node-image workflow (2026-12-13 user direction, jobs dated
    2026-12-14 or later): node-manifest.json must sit next to the job
    with the four storyboard nodes effect/pain/solution/cta in order
    （效果→痛点→解决方案→CTA; person mode maps them onto beat roles,
    happiness mode onto 遗憾转折/认知反转/生活变化/金句）, each node
    carrying maps_to, an existing image, image_prompt, video_prompt,
    anatomy_spec (which hand / palm / thumb / arm front-or-behind /
    mirror occlusion, or an explicit no-hands statement),
    physics_spec{light_source, mirror, support_surface} (physics
    visual laws 物理视觉规律 2026-12-13: light direction/position/
    time, mirror position+angle or explicit none, support surface
    for people/furniture — judged per frame: mirror / shadow /
    gravity / space / structural-natural laws),
    material_transfer (start -> end + material state, or explicit
    null when the node has no transfer — the field is never omitted),
    segment_duration_s (探针后管线 v2, 2026-12-13 user ruling on
    probe evidence: one action per generated segment, 2-4s, 8s
    multi-beat retired) and keyframe_pair{first, last} (pre/post-
    action state stills replacing the single node image, both files
    must exist),
    and a gate_record with anatomy/commonsense/gender_identity PASS
    (N/A only where genuinely not applicable) plus evidence frames.
    Missing file/node, wrong order, missing prompt/spec/field,
    non-PASS gate or no evidence hard-fails with zero files written.
    Jobs before 2026-12-14 validate exactly as before. Whether the
    PASS verdicts are true remains frame-QC judgment （人体结构五项 /
    画面常识五维 / 手部 ≤0.5s 加密帧检 / 物料转移逐帧核）.
Soft warnings (printed, not fatal):
  - en-words / zh-chars ratio outside 0.40-0.70 (possible literal
    translation or a missing/extra beat — a human should look)

Writes:
  caption-ig.txt  caption body + gift line + brand line + hashtags
  caption-dy.txt  desc + note + gift line + brand line + tags
  Both caption files also carry a full text layer (question + core
  line + full verbatim transcript) appended at the end, so the
  published copy can be ingested by AI search as a complete
  problem-solution unit (2026-12-08).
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
    mode = job.get("mode") or "happiness"
    if mode not in P.MODES:
        fail(f"mode {mode!r} is not one of {P.MODES} "
             "(absent mode means 'happiness')")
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

    if mode == "person":
        # Hero's-journey structure gate (2026-12-11): beat roles make
        # the acts mechanically checkable. Whether each act is well
        # written remains editorial judgment (QC regret gate).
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

    # Node-image workflow hard gate (2026-12-13 user direction):
    # subsequent videos are built node-first （效果→痛点→解决方案→CTA),
    # so from 2026-12-14 the storyboard manifest is a structured
    # pre-generation field + gate record, not prose. Earlier jobs
    # (incl. the 2026-12-13 person-mode first day) are unaffected.
    job_date = str(job.get("date") or "")
    if job_date >= "2026-12-14":
        manifest_path = os.path.join(job_dir, "node-manifest.json")
        if not os.path.isfile(manifest_path):
            fail("node-image workflow: no node-manifest.json next to "
                 "the job — jobs from 2026-12-14 are built node-first "
                 "（效果→痛点→解决方案→CTA, 2026-12-13 user direction); "
                 "write the manifest skeleton before generation and "
                 "fill gate records as each node still passes")
        try:
            with open(manifest_path, encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception as e:
            fail(f"node-manifest.json is not valid JSON: {e}")
        for field in ("job_slug", "goal", "mode", "anchor",
                      "restrictions", "acceptance_gates"):
            if not manifest.get(field):
                fail(f"node-manifest.json: missing prompt-pack field "
                     f"{field!r}")
        if manifest.get("mode") != mode:
            fail(f"node-manifest.json mode {manifest.get('mode')!r} "
                 f"does not match job mode {mode!r}")
        nodes = manifest.get("nodes") or []
        names = [n.get("node") if isinstance(n, dict) else None
                 for n in nodes]
        if names != ["effect", "pain", "solution", "cta"]:
            fail("node-manifest.json: nodes must be exactly "
                 "['effect', 'pain', 'solution', 'cta'] in story "
                 f"order （效果→痛点→解决方案→CTA), got {names}")
        for n in nodes:
            tag = n["node"]
            for field in ("maps_to", "image_prompt", "video_prompt",
                          "anatomy_spec"):
                if not str(n.get(field) or "").strip():
                    fail(f"node {tag}: missing {field} — node spec is "
                         "written before generation (anchor verbatim, "
                         "anatomy constraints: which hand / palm / "
                         "thumb / arm front-or-behind / mirror "
                         "occlusion, or explicit no-hands)")
            spec = str(n["anatomy_spec"]).lower()
            no_hands = ("no hand" in spec or "无手" in spec
                        or "hands not in frame" in spec)
            if not no_hands and not (
                    re.search(r"\b(left|right)\b|左手|右手", spec)
                    and re.search(r"palm|thumb|掌心|手背|拇指", spec)
                    and re.search(r"front|behind|身前|身后|背后", spec)):
                fail(f"node {tag}: anatomy_spec must state which hand "
                     "(left/right), palm/thumb direction, and arm in "
                     "front of or behind the body （身前/身后分区）, or "
                     "state explicitly that no hands are in frame — "
                     "a bare 'anatomically normal hands' is not "
                     "acceptable (2026-12-13 人体结构门）")
            # 探针后管线 v2 (2026-12-13): segment length + keyframe
            # pair. Only inside the >=2026-12-14 manifest gate, so
            # earlier jobs validate exactly as before.
            dur_s = n.get("segment_duration_s")
            if isinstance(dur_s, bool) or not isinstance(
                    dur_s, (int, float)) or not 2 <= dur_s <= 4:
                fail(f"node {tag}: segment_duration_s {dur_s!r} must "
                     "be a number in 2-4 — 一段一动作、段长 2-4 秒"
                     "（8 秒多 beat 已退役，探针后管线 v2 "
                     "2026-12-13); narration length is carried by "
                     "still micro-motion hold, not multi-beat action")
            kp = n.get("keyframe_pair")
            if not isinstance(kp, dict) or not all(
                    str(kp.get(k) or "").strip()
                    for k in ("first", "last")):
                fail(f"node {tag}: keyframe_pair{{first, last}} "
                     "required — 关键帧对（动作前/后状态图）替代单"
                     "节点图，图生视频只演中间过渡（探针后管线 v2)")
            for k in ("first", "last"):
                kp_path = kp[k] if os.path.isabs(kp[k]) else \
                    os.path.join(job_dir, kp[k])
                if not os.path.isfile(kp_path):
                    fail(f"node {tag}: keyframe_pair.{k} not found: "
                         f"{kp[k]}")
            physics = n.get("physics_spec")
            if not isinstance(physics, dict) or any(
                    not str(physics.get(f) or "").strip()
                    for f in ("light_source", "mirror",
                              "support_surface")):
                fail(f"node {tag}: physics_spec must state "
                     "light_source (direction/position/time), mirror "
                     "(position+angle, or explicit none/无镜） and "
                     "support_surface — 物理视觉规律五项（镜子/影子/"
                     "重力/空间/结构自然规律，2026-12-13） are judged "
                     "against this spec; prompts likewise state light "
                     "direction, mirror position (if any) and support "
                     "surface")
            if "material_transfer" not in n:
                fail(f"node {tag}: material_transfer field missing — "
                     "state the transfer chain (start -> end + "
                     "material state at each step, 物料行为细则） or "
                     "explicit null when the node has no transfer")
            transfer = n["material_transfer"]
            if transfer is not None:
                transfer = str(transfer).strip()
                if not transfer or ("->" not in transfer
                                    and "→" not in transfer):
                    fail(f"node {tag}: material_transfer must name "
                         "start -> end with the material state at "
                         "each step (e.g. 'pump press -> clear gel "
                         "blob on pad face -> pad to dry back'), or "
                         "be explicit null — end-state-only is not "
                         "acceptable (2026-12-13 物料行为细则）")
            image = str(n.get("image") or "").strip()
            if not image:
                fail(f"node {tag}: no node image recorded — node "
                     "stills are generated and gated before "
                     "image-to-video")
            image_path = image if os.path.isabs(image) else os.path.join(
                job_dir, image)
            if not os.path.isfile(image_path):
                fail(f"node {tag}: node image not found: {image}")
            gate = n.get("gate_record") or {}
            for g in ("anatomy", "commonsense", "gender_identity"):
                if gate.get(g) not in ("PASS", "N/A"):
                    fail(f"node {tag}: gate_record.{g} is "
                         f"{gate.get(g)!r}, must be PASS (N/A only "
                         "where genuinely not applicable) — a failed "
                         "node still is regenerated, never animated "
                         "in the hope motion hides it")
            if mode == "person" and gate.get("gender_identity") != "PASS":
                fail(f"node {tag}: person mode gate_record."
                     "gender_identity must be PASS, not N/A "
                     "(2026-12-12 性别硬门）")
            if not gate.get("evidence"):
                fail(f"node {tag}: gate_record has no evidence frames "
                     "— node stills are viewed enlarged and the "
                     "evidence is filed (hand segments at <=0.5s "
                     "density, 2026-12-13 手部加密帧检）")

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

    os.makedirs(args.out_dir, exist_ok=True)
    with open(os.path.join(args.out_dir, "caption-ig.txt"), "w", encoding="utf-8") as f:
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
    with open(os.path.join(args.out_dir, "caption-dy.txt"), "w", encoding="utf-8") as f:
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


if __name__ == "__main__":
    main()
