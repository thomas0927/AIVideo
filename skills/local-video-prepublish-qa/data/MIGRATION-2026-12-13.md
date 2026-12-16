# local-video-prepublish-qa 拆解迁移清单（2026-12-13，P1）

> 本文件是迁移与变更记录，下表是 2026-12-13 的快照（49 行）。现行判据以 `data/rubric.jsonl` 为准（2026-12-16 共 64 行）；表中提到的手抄 `SCORECARD_ITEMS` 已退役，scorecard 由 rubric 按 track 生成。

源：custom-skills/local-video-prepublish-qa/SKILL.md 原版 25806（wc -m）/46 行。切分脚本机械分区，断言：原文去标题非空字符 21623 = 迁移后各去处非空字符 21623，每段原文恰分配一次；rubric criterion 逐字为原文子串。仓库副本原落后一版（缺 step 3c2/3c3/3c4），本次同步以 custom 版为源补齐。

## 旧节 → 新位置
| 旧节 | 新位置 |
|---|---|
| Purpose / Output Contract / Operating Rules / Available connectors | 主 skill 同名节（逐字） |
| Workflow step 8 | 主 skill 判定流程 7（逐字） |
| Workflow step 3 抽帧首段 | qa-anatomy-physics 抽帧方法（逐字） |
| step 3a 独立盲判＋scorecard | qa-judging（逐字） |
| step 3b 校准首句＋Consequences (1)-(6) | qa-judging（逐字） |
| step 3b Measured 实测证据段 | rubric `judge_calibration_evidence` |
| 其余全部判定项（step 1/2/3 各门/3c/3c2/3c3/3c4/3d/3e/4/5/6/7、预防性编译 v5） | rubric.jsonl 对应行（下表） |

## rubric 判定项（49 行，迁移前切分段数 = 迁移后行数）
| id | category | since |
|---|---|---|
| `probe_final_file` | mechanical | 原文无日期 |
| `voice_consistency` | audio | 原文无日期 |
| `visual_commonsense` | commonsense | 2026-12-12 |
| `anatomy_gate_intro` | anatomy | 2026-12-13 |
| `anatomy_1_hand_identity_thumb` | anatomy | 2026-12-13 |
| `anatomy_2_fingers` | anatomy | 2026-12-13 |
| `anatomy_3_joint_range_zones` | anatomy | 2026-12-13 |
| `anatomy_4_torso_lines_limbs` | anatomy | 2026-12-13 |
| `anatomy_5_mirror_occlusion` | anatomy | 2026-12-13 |
| `anatomy_fail_disposition` | anatomy | 2026-12-13 |
| `physics_gate_intro` | physics | 2026-12-13 |
| `physics_1_mirror` | physics | 2026-12-13 |
| `physics_2_shadow` | physics | 2026-12-13 |
| `physics_3_gravity` | physics | 2026-12-13 |
| `physics_4_space` | physics | 2026-12-13 |
| `physics_5_structure_nature` | physics | 2026-12-13 |
| `physics_prompt_spec` | physics | 2026-12-14 |
| `physics_fail_disposition` | physics | 2026-12-13 |
| `commonsense_fail_disposition` | commonsense | 原文无日期 |
| `gender_vs_subject` | identity | 2026-12-12 |
| `outsourced_segment_gates` | outsourcing | 2026-12-13 |
| `dense_hand_frame_scan` | anatomy | 2026-12-13 |
| `material_location_adhesion` | material | 2026-12-13 |
| `cta_node_state` | material | 原文无日期 |
| `tool_orientation_sequence` | material | 2026-12-13 |
| `limb_count` | anatomy | 原文无日期 |
| `node_manifest_gate` | manifest | 2026-12-13 |
| `subtitle_text_lines` | text | 原文无日期 |
| `judge_calibration_evidence` | calibration | 2026-12-13 |
| `application_zone_exposure` | clothing | 2026-12-13 |
| `after_use_evidence` | effect | 2026-12-13 |
| `caption_visual_match` | text | 2026-12-13 |
| `anchor_gate` | identity | 2026-12-13 |
| `manifest_clothing_fields` | manifest | 2026-12-13 |
| `pain_body_manifestation` | effect | 2026-12-13 |
| `product_in_use` | product | 2026-12-13 |
| `cta_product_hold` | product | 2026-12-13 |
| `background_music` | audio | 2026-12-13 |
| `speech_completeness` | audio | 2026-12-13 |
| `aspect_ratio_resize` | mechanical | 原文无日期 |
| `caption_file_check` | text | 原文无日期 |
| `weekday_check` | text | 原文无日期 |
| `cover_check` | text | 原文无日期 |
| `preventive_compile_v5` | manifest | 2026-12-13 |
| `product_fidelity` | product | 2026-12-13 |
| `clothing_consistency` | clothing | 2026-12-13 |
| `voice_gender_match` | audio | 2026-12-13 |
| `after_use_evidence_v6` | effect | 2026-12-13 |
| `manifest_locks_v6` | manifest | 2026-12-13 |

注：49 行含 gate intro/disposition/manifest/calibration 类行（anatomy_gate_intro、anatomy_fail_disposition、physics_gate_intro、physics_fail_disposition、commonsense_fail_disposition、manifest_clothing_fields、manifest_locks_v6、judge_calibration_evidence），其余 41 行为判定项本体。scorecard 19 项（storyboard/constants.py SCORECARD_ITEMS）与 rubric 对应关系见主 skill scorecard 契约节。

## 引用检查
- tiktok PIPELINE.md:82「细则 QA skill step 3b」→ 主 skill 旧节锚点索引 step 3b → qa-judging，不改 PIPELINE 正文。
- AIVideo agent_brief.md / EDITORIAL_CONSTITUTION.md / scripts/caps.py：grep 无 local-video-prepublish-qa 节名引用（宪法画面常识门/人体结构门为自有正文，非引用本 skill 节名）；CHANGELOG.md 仅历史记录提及路径，不改。
- cron/brief 正文口径未改动。

## 2026-12-16 判定项变更
- `emotion_arc` 扩展到 ad 轨并改判交付情绪（低点/转折/峰值各 0–10 分），不再只看脚本声明。
- 新增 `action_realism`、`facial_expression_change` 两行（ad/story_nodialogue/story_true），各带 0–10 分与证据帧要求。起因：2026-12-15 软广 D 版盲判以六拍完整报内容面 PASS，用户评约 60 分（情绪没上来、扔瓶不真实、表情变化不够）。
