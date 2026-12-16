---
name: aivideo-happiness-mode
description: AIVideo 日更生产主 skill（2026-12-17 起全面切换人物故事模式，每天人物，幸福线停更）：目标、人物模式路由、事实源优先级、输出契约与硬门索引；细则按路由读 aivideo-* 子 skill。Use whenever running or preparing the AIVideo daily production (cron content-studio-daily) in ~/workspace/repos/AIVideo.
---

# AIVideo 日更生产（人物故事模式，2026-12-17 起全面切换）

## Purpose
**2026-12-16 用户令：自 2026-12-17 起抖音不再用两个版本，全面切换到人物故事模式，每天人物模式，停幸福/人物逐日交替，幸福线停更**（恢复须用户重新批准；无合格人物选题当天不发，不以幸福顶替）。**Person mode v2**（宪法 03 为准）：结果切片＋悬念提问→人物缺口→现实困境→关键行动→答案揭晓→情感落点，信息层 what→why→how→meaning，成片 60–75 秒，素材主要取一人公司每日案例存档。全部硬门（事实包、遗憾门、问题命名＋文本层、性别硬门、三固定标签）与锁定参数不变。幸福模式仅历史备查。 Use whenever running or preparing the AIVideo daily production (cron `content-studio-daily` or an interactive session) in `~/workspace/repos/AIVideo`.

## Source of truth (read before writing anything)
- `~/workspace/repos/AIVideo/EDITORIAL_CONSTITUTION.md` — constitution router (2026-12-13 split): read it, then only the needed `constitution/` subfile (03 person daily / 04 visual gate / 05 node workflow; 02 happiness is history-only since 2026-12-17).
- `~/workspace/repos/AIVideo/agent_brief.md` — the daily operating contract: steps, red lines, job field list.
- `~/workspace/repos/AIVideo/scripts/production.py` — locked parameters (voice, speeds, subtitle spec, 55–110s band). Never restate parameters from memory.
- `~/workspace/repos/AIVideo/library/` — the four libraries: `regions-guangdong.md` (place pool), `history-facts.md` (verified facts), `quotes.md` (quote provenance cards), `golden-lines.md` (golden lines), `memo-days.md` (memorial-day calendar).
- Worked examples: happiness mode `~/workspace/repos/AIVideo/work/pilot-2026-12-03-happiness/` (`job.json` + `fact_pack.md` + `out/final-v2.mp4`); person mode `~/workspace/projects/story-test-bethany/` (Bethany Hamilton test piece; its job plus `mode: "person"` and beat `role` annotations is the person-mode job shape).
- Person-mode material: `~/workspace/goals/goal-2/hidden_files/video_candidates.md` (可视频化 index over the one-person-company case archive) and `cases_log.md` (case ledger; its date is the email date).

## 人物模式路由（2026-12-17 起全面切换）

每天固定人物模式，不读台账推导模式。只读当日需要的子 skill，禁止整读全部：人物写稿 `aivideo-person-mode`；生产质检发布 `aivideo-production-qc`；画面常识/人体门 `aivideo-visual-gate`；物理/物料 `aivideo-physics-material`；节点图/外包 `aivideo-node-outsourcing`；探针/手部帧检/判定校准 `aivideo-probe-hand-qc`；铁律 `aivideo-iron-rules`。

## 事实源优先级（指针，不复述口径）

冲突按此序，只认原文：1) 宪法 03 人物模式子文件（主文件路由，内容口径唯一源）；2) `agent_brief.md`（执行契约/job 字段）；3) `scripts/production.py`（锁定参数）+`scripts/caps.py`（机械硬门）；4) 本主+子 skill（操作索引/迁移原文）；5) cron `content-studio-daily`（调度，与 brief 冲突按 brief 并报告）。四库召回先 grep `library/data/*.jsonl` 按键取行（`python3 library/query.py --help`），禁止整读四库；.md 为现行生产源，jsonl 为召回镜像，回存后重抽或双写（见 MIGRATION.md）。

## 硬门索引与旧节名锚点

事实包/遗憾门→happiness-structure+production-qc；性别硬门→person-mode；画面常识/人体门→visual-gate；物理/物料→physics-material；节点硬门（node-manifest，caps 2026-12-14 起）→node-outsourcing；手部加密帧检/判定校准→probe-hand-qc；星期/单上传→production-qc+iron-rules。旧节名：Purpose/Source of truth/Output Contract 在本文件；Workflow 在 production-qc（第 2-5 步分见 happiness-structure/person-mode/visual-gate）；Outsourced generation→node-outsourcing；AI 搜索逻辑→happiness-structure；Operating Rules/Available connectors→iron-rules。

## Output Contract
One person-mode finished cut published to Douyin, its fact pack, the caption files and covers from the pipeline, a performance-log entry with mode marker fixed to person, updated library entries, and a short report: protagonist, theme, tone, duration, QC results, and the Douyin publish status.
