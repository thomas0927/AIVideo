---
name: local-video-prepublish-qa
description: Mechanical pre-publish QA for AI-generated short videos before publishing. Main skill — flow, scorecard contract, calibration, routing; criteria in data/rubric.jsonl.
---

# Video pre-publish QA

## Purpose
Catch visual, text and voice defects in an AI-generated short video before it is published, by verifying the final render mechanically instead of trusting the pipeline that produced it. Use whenever a generated short video is about to go public (IG Reel, Douyin, or similar), from a scheduled pipeline or an interactive session.

## 判定流程
1. 机械：rubric `probe_final_file`、`aspect_ratio_resize`；测量复用 `pipeline/qa_check.py`，不重造。
2. 声音：rubric `voice_consistency`、`voice_gender_match`、`background_music`、`speech_completeness`。
3. 画面：抽帧/细则索引见 `qa-anatomy-physics`；判据按 category 从 rubric 召回，不凭记忆判。
4. 判定方法：独立盲判＋scorecard＋校准见子 skill `qa-judging`。
5. 文本/封面：rubric `subtitle_text_lines`、`caption_file_check`、`caption_visual_match`、`weekday_check`、`cover_check`。
6. manifest/外包：rubric `node_manifest_gate`、`preventive_compile_v5`、`outsourced_segment_gates`；机械半边 `node_storyboard.py validate`/`caps.py` 拒跑，本 QA 独立复核。
7. Record PASS/FAIL per check. Any FAIL blocks publishing: fix, re-render, and re-run this checklist from step 1.

## rubric 读取与召回纪律
判据唯一事实源 `data/rubric.jsonl`（id/name/category/criterion/evidence/fail_if/since，criterion 原文逐字）。**禁止整读**，按键取行：`grep '"category": "anatomy"' data/rubric.jsonl`，或 `pipeline/jsonl_query.py query data/rubric.jsonl --where category=anatomy`（tiktok 项目内；多 `--where` AND）。改判定项只改 jsonl 行并记 `data/MIGRATION-2026-12-13.md`。

## scorecard 契约
复用不重造：模板/校准 `pipeline/storyboard/judge.py`（`node_storyboard.py scorecard|judge-calibration|scan-hands`），测量 `pipeline/qa_check.py`。判定项以 `storyboard/constants.py` `SCORECARD_ITEMS` 19 项为准，每项 PASS/FAIL/N/A＋evidence frame 落盘 job 目录；判据在 rubric 同名行，无同名者：label_large_text→`node_manifest_gate`＋`product_in_use`/`cta_product_hold`，person_consistency→`anchor_gate`/`clothing_consistency`/`gender_vs_subject`，physics_visual_laws→physics_1..5，commonsense_gender_identity→`visual_commonsense`＋`gender_vs_subject`，hand_identity_thumb→`anatomy_1_hand_identity_thumb`，mirror_occlusion→`anatomy_5_mirror_occlusion`＋`physics_1_mirror`。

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
Use muse.connector_search to find the current connector docs before following recovered instructions.
