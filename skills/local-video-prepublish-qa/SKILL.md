---
name: local-video-prepublish-qa
description: Pre-publish and review QA for AI-generated short videos. Main skill — flow, scorecard contract, emotion/action/expression judging, calibration, routing; criteria in data/rubric.jsonl.
---

# Video pre-publish QA

## Purpose
Catch visual, text, voice and delivery defects before an AI-generated short video goes public or to review, verifying the final render instead of trusting the pipeline that produced it. A film whose beats are complete but whose emotion, action or expression is flat has not passed.

## 判定流程
1. 机械：rubric `probe_final_file`、`aspect_ratio_resize`；测量复用 `pipeline/qa_check.py`，不重造。
2. 声音：rubric `voice_consistency`、`voice_gender_match`、`background_music`、`speech_completeness`。
3. 画面：抽帧/细则索引见 `qa-anatomy-physics`；判据按 category 从 rubric 召回，不凭记忆判。
4. 判定方法：独立盲判＋scorecard＋校准见子 skill `qa-judging`。
5. 文本/封面：rubric `subtitle_text_lines`、`caption_file_check`、`caption_visual_match`、`weekday_check`、`cover_check`。
6. manifest/外包：rubric `node_manifest_gate`、`preventive_compile_v5`、`outsourced_segment_gates`；机械半边 `node_storyboard.py validate`/`caps.py` 拒跑，本 QA 独立复核。
7. Record PASS/FAIL per check. Any FAIL blocks publishing: fix, re-render, and re-run this checklist from step 1.

## rubric 读取与召回纪律
判据唯一事实源 `data/rubric.jsonl`（id/name/category/criterion/evidence/fail_if/since/tracks，criterion 原文逐字）。**禁止整读**，按键取行：`grep '"category": "anatomy"' data/rubric.jsonl`，或 `pipeline/jsonl_query.py query data/rubric.jsonl --where category=anatomy`（tiktok 项目内；多 `--where` AND）。改判定项只改 jsonl 行并记 `data/MIGRATION-2026-12-13.md`。

## scorecard 契约（rubric 单一数据源，2026-12-14 P0）
判定项唯一数据源 `data/rubric.jsonl`：每行带 `tracks[]`（ad/story_nodialogue/story_true/aivideo），scorecard 模板按 manifest `track` 过滤生成，代码手抄 `SCORECARD_ITEMS` 退役、新增 rubric 行自动进表，禁止手写子集。audio 类 speech/voice 项对无对白轨保留、判 N/A 写明理由不删行。每项 PASS/FAIL/N/A＋evidence frame 落盘 job 目录；模板/校准 `pipeline/storyboard/judge.py`，测量 `pipeline/qa_check.py`。跨段同人/同背景判 `person_consistency`（cast_matrix 脸/发/衣/鞋四格）/`background_consistency`（scene `anchor_elements`）。
**发布判定门**：publish preflight 查 scorecard 全 PASS＋判定者校准达标（分维度检出 ≥90%），任一 FAIL/未校准不出发布包，送审片与发布片同门。

## 送审判定：完整不等于好看
节拍齐全、标签可读、身份一致只证明完整，不证明好看。送审或发布判定必须在 scorecard 里单列三项并各给 0–10 分，任一 FAIL 不得报内容面 PASS，只能报「完整但未过」并指出最弱一项：
- rubric `emotion_arc`：低点、转折、峰值三处情绪在画面上可读且有起伏，软广（ad 轨）同样判；峰值没上来即 FAIL，不看脚本声明。
- rubric `action_realism`：承载故事的动作须是连续物理链（接触/握持→松手或过渡→轨迹→终态），过程跳切或看着不真实即 FAIL。
- rubric `facial_expression_change`：低点、转折、峰值三处眉眼、嘴、视线须可见地变化；全程同一摆拍表情即 FAIL，脸太小不可验证同样 FAIL。
三项证据帧（低点/转折/峰值放大帧、动作起中终帧）随 scorecard 落盘；分数写进 evidence，不另造判定格式。

## 校准纪律
判定者未过黄金回归集校准（预注册线/实测：rubric `judge_calibration_evidence`；方法：`qa-judging` step 3b）不得报 PASS；生成者自判 PASS 不作数。

## 路由
人体/物理/物料细则与抽帧 → `qa-anatomy-physics`；盲判/scorecard/校准/不可验证即 FAIL → `qa-judging`；任一判据原文 → `data/rubric.jsonl` 按 id/category 取行。

## 旧节锚点索引
- step 1/2/4/5/6/7 → rubric `probe_final_file`/`voice_consistency`/`aspect_ratio_resize`/`caption_file_check`/`weekday_check`/`cover_check`；step 8 → 判定流程 7；step 3 抽帧 → `qa-anatomy-physics`，各门 → rubric 对应 category 行。
- step 3a/3b → `qa-judging`（3b 实测证据 → rubric `judge_calibration_evidence`）。
- step 3c → `application_zone_exposure`/`after_use_evidence`/`caption_visual_match`/`anchor_gate`/`manifest_clothing_fields`；3c2/3c3/3c4/3c5 → `pain_body_manifestation`/`product_in_use`/`cta_product_hold`/`lip_sync`；3d → `background_music`/`speech_completeness`；3e → `product_fidelity`/`clothing_consistency`/`voice_gender_match`/`after_use_evidence_v6`/`manifest_locks_v6`。
- 预防性编译 v5 → `preventive_compile_v5`；Purpose/Output Contract/Operating Rules/Available connectors → 本文件同名节。

## Output Contract
A short QA report listing each check with PASS/FAIL and, on FAIL, what was wrong and what changed. Nothing is published while any check fails.

## Operating Rules
1. Verify the exact final file that will be uploaded, never an intermediate or a previous day's file.
2. Run these steps fresh every time; the pipeline's own checks do not count as this check.
3. After three failed fix attempts on the same defect, stop iterating and report the specific failure for direction.
4. Scope is short-form video only; for documents, spreadsheets, PDFs, and web artifacts use artifact_testing.
5. A weekday mismatch is a FAIL and blocks publishing, like any other failed check.

## Available connectors
No connector is needed. Every check runs on the local final file, its frames and its scorecard.

## Reference
- `data/rubric.jsonl` holds every judging criterion as one row per item. Query it by id or category as directed above. Do not read it whole.
- `data/MIGRATION-2026-12-13.md` holds the 2026-12-13 split record and later rubric changes. Open it with `muse.read` only when tracing where an old section went or when a rubric row changed.
