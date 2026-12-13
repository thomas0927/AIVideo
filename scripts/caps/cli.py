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

from .caption_check import check_captions, write_captions
from .job_check import check_job
from .node_check import check_nodes
from .person_check import check_person


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--out-dir", required=True)
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)

    ctx = check_job(job, args.job)
    if ctx["mode"] == "person":
        check_person(job, ctx["beats"], ctx["regret_zh"],
                     ctx["regret_en"], ctx["core_zh"], ctx["core_en"],
                     ctx["fp_path"], ctx["job_dir"])
    check_nodes(job, ctx["job_dir"], ctx["mode"])
    cap = check_captions(job)
    write_captions(args.out_dir, ctx["mode"], ctx["tone"],
                   ctx["zh_chars"], ctx["en_words"], ctx["beats"],
                   ctx["script_zh"], ctx["script_en"], ctx["core_zh"],
                   ctx["core_en"], cap)
