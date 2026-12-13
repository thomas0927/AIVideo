---
name: qa-anatomy-physics
description: QA 子 skill — 人体结构门、物理视觉规律、物料转移/工具序列/肢体计数等判定细则的索引与抽帧方法；判据原文在 local-video-prepublish-qa/data/rubric.jsonl 按 id 召回。触发：判任何含人、镜面、物料、工具的 AI 生成帧/段。
---

# QA 人体/物理/物料判定（qa-anatomy-physics）

主 skill：`local-video-prepublish-qa`（流程/scorecard 契约/校准/路由）。本子 skill 只留抽帧方法与判定项索引；**判据原文逐字在主 skill 目录 `data/rubric.jsonl`，判定前按 id/category grep 取行，禁止整读 jsonl、禁止凭本索引的短名臆测判据**：
`grep '"category": "anatomy"' ~/workspace/custom-skills/local-video-prepublish-qa/data/rubric.jsonl`

## 抽帧方法（原 step 3 首段，逐字）
3. Extract still frames from the final render, first second, middle, last second, plus one frame inside every AI-generated segment (digital-human hook, image-to-video clip), and view each frame as an image with muse.read. Check: faces and bodies are proportionate (no stretching or squashing), no garbled or cut-off on-screen text, subtitles legible and inside safe margins, no black bars or unintended cropping.

## 判定项索引（id → rubric 行，判据以 jsonl criterion 为准）
- 画面常识五维：`visual_commonsense`、`commonsense_fail_disposition`
- 人体结构门五项：`anatomy_gate_intro`、`anatomy_1_hand_identity_thumb`、`anatomy_2_fingers`、`anatomy_3_joint_range_zones`、`anatomy_4_torso_lines_limbs`、`anatomy_5_mirror_occlusion`、`anatomy_fail_disposition`
- 物理视觉规律五项：`physics_gate_intro`、`physics_1_mirror`、`physics_2_shadow`、`physics_3_gravity`、`physics_4_space`、`physics_5_structure_nature`、`physics_prompt_spec`、`physics_fail_disposition`
- 手部与肢体：`dense_hand_frame_scan`（含物料转移帧检）、`limb_count`
- 物料与工具：`material_location_adhesion`、`cta_node_state`、`tool_orientation_sequence`
- 身份与锚点：`gender_vs_subject`、`anchor_gate`
- 服装/效果/产品（与人体同帧判）：`application_zone_exposure`、`clothing_consistency`、`pain_body_manifestation`、`after_use_evidence`、`after_use_evidence_v6`、`product_in_use`、`cta_product_hold`、`product_fidelity`

## 判定纪律（指针，不复述判据）
逐帧放大逐项 PASS/FAIL、拼图只作总览、不可验证即 FAIL、双判定者错开复核、高危姿态先降级或探针——方法与处置见子 skill `qa-judging`（原 step 3a/3b）；任一 FAIL 的处置（弃段重生/降级安全象征画面/记偏差）见 rubric 对应 `*_fail_disposition` 与 `outsourced_segment_gates` 行。scorecard 模板与逐帧枚举字段复用 `pipeline/storyboard/judge.py`，抽帧证据可由 `pipeline/qa_check.py` 产出（1s 间隔扫描＋拼图总览），手部加密帧用 `node_storyboard.py scan-hands`。
