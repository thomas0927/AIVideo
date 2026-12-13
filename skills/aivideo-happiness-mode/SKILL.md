---
name: aivideo-happiness-mode
description: AIVideo 日更生产主 skill（幸福/人物双模式轮换）：目标、双模式路由、事实源优先级、输出契约与硬门索引；细则按路由读 aivideo-* 子 skill。Use whenever running or preparing the AIVideo daily production (cron content-studio-daily) in ~/workspace/repos/AIVideo.
---

# AIVideo 日更生产（幸福模式／人物模式双模式轮换）

## Purpose
Produce the daily AIVideo short video in one of two alternating modes (user-approved 2026-12-11; rotation starts 2026-12-13, earlier days stay happiness mode). **Happiness mode** (2026-12-03 fact-driven): a verified quote opens the piece, real historical and current data build the contrast, a familiar Guangdong life scene carries it home, and a regret-literature golden line closes it. **Person mode** (hero's journey): question hook → ordinary world → fall → regret point (an irreversible loss) → transformation (a concrete choice) → helps others → core line + blessing, sourced mainly from the one-person-company daily case archive. Both modes share every hard gate (fact pack, regret gate, question naming + text layer) and all locked production parameters; only the narrative engine differs. Use whenever running or preparing the AIVideo daily production (cron `content-studio-daily` or an interactive session) in `~/workspace/repos/AIVideo`.

## Source of truth (read before writing anything)
- `~/workspace/repos/AIVideo/EDITORIAL_CONSTITUTION.md` — constitution router (2026-12-13 split): read it, then only the matching `constitution/` subfile (02 happiness / 03 person / 04 visual gate / 05 node workflow); both modes override older provisions.
- `~/workspace/repos/AIVideo/agent_brief.md` — the daily operating contract: steps, red lines, job field list.
- `~/workspace/repos/AIVideo/scripts/production.py` — locked parameters (voice, speeds, subtitle spec, 55–110s band). Never restate parameters from memory.
- `~/workspace/repos/AIVideo/library/` — the four libraries: `regions-guangdong.md` (place pool), `history-facts.md` (verified facts), `quotes.md` (quote provenance cards), `golden-lines.md` (golden lines), `memo-days.md` (memorial-day calendar).
- Worked examples: happiness mode `~/workspace/repos/AIVideo/work/pilot-2026-12-03-happiness/` (`job.json` + `fact_pack.md` + `out/final-v2.mp4`); person mode `~/workspace/projects/story-test-bethany/` (Bethany Hamilton test piece; its job plus `mode: "person"` and beat `role` annotations is the person-mode job shape).
- Person-mode material: `~/workspace/goals/goal-2/hidden_files/video_candidates.md` (可视频化 index over the one-person-company case archive) and `cases_log.md` (case ledger; its date is the email date).

## 双模式路由（2026-12-13 拆分索引）

先定模式（台账模式标记取反，细则见 aivideo-production-qc Workflow 第 1 步），只读当日需要的子 skill，禁止整读全部：幸福写稿 `aivideo-happiness-structure`；人物写稿 `aivideo-person-mode`；生产质检发布 `aivideo-production-qc`；画面常识/人体门 `aivideo-visual-gate`；物理/物料 `aivideo-physics-material`；节点图/外包 `aivideo-node-outsourcing`；探针/手部帧检/判定校准 `aivideo-probe-hand-qc`；铁律 `aivideo-iron-rules`。

## 事实源优先级（指针，不复述口径）

冲突按此序，只认原文：1) 宪法当日模式专章子文件（主文件路由，内容口径唯一源）；2) `agent_brief.md`（执行契约/job 字段）；3) `scripts/production.py`（锁定参数）+`scripts/caps.py`（机械硬门）；4) 本主+子 skill（操作索引/迁移原文）；5) cron `content-studio-daily`（调度，与 brief 冲突按 brief 并报告）。四库召回先 grep `library/data/*.jsonl` 按键取行（`python3 library/query.py --help`），禁止整读四库；.md 为现行生产源，jsonl 为召回镜像，回存后重抽或双写（见 MIGRATION.md）。

## 硬门索引与旧节名锚点

事实包/遗憾门→happiness-structure+production-qc；性别硬门→person-mode；画面常识/人体门→visual-gate；物理/物料→physics-material；节点硬门（node-manifest，caps 2026-12-14 起）→node-outsourcing；手部加密帧检/判定校准→probe-hand-qc；星期/单上传→production-qc+iron-rules。旧节名：Purpose/Source of truth/Output Contract 在本文件；Workflow 在 production-qc（第 2-5 步分见 happiness-structure/person-mode/visual-gate）；Outsourced generation→node-outsourcing；AI 搜索逻辑→happiness-structure；Operating Rules/Available connectors→iron-rules。

## Output Contract
One finished cut published to Douyin (the line's only platform from 2026-12-09), its fact pack, the caption files and covers from the pipeline, a performance-log entry with mode marker, updated library entries, and a short report: mode, topic, place or protagonist, theme, tone, duration, QC results, and the Douyin publish status.
