# AIVideo 遗留盘点清单（2026-11-12，只盘点，未清理）

背景：2026-11-12 用户拍板新模式（人生哲理祝福短视频）并完成 T1–T7 生产线改造。
以下均为旧模式遗留，**本阶段一律不动**，清理动作留到后续阶段由用户点头后执行。

## 1. 旧音色锁定引用（已被 G1 定版 vdc5723 取代，不得再被任何流程引用）

| 位置 | 内容 | 处置建议 |
|---|---|---|
| `agent_brief.md` 第 14 行 | 「配音参数锁定（2026-10-21/23）：英文 casper speed 120；中文 MAI_03 speed 150，英文 ≈2.6 词/秒、中文 ≈7.5 字/秒……」整段旧锁定 | T8 重写 agent_brief 时整段删除，换为 production.py 的 G1 锁定（vdc5723、逐句变速、25–40 秒带） |
| `work/pilot-2026-11-12/PILOT_NOTES.md` | T0 首轮样片参数（中文 Helio/MAI_03 speed 60、英文 Magnus speed 80）——已被 vo-test3 / render_v2 的 vdc5723 定版取代 | 历史记录，建议原样留档（标注「已被 G1 定版取代」即可，不必改） |
| `work/2026-11-12/T0-sample-jobs.md` | 样片稿中「旧锁定 casper / MAI_03 不是新音色，不得沿用」的提醒 | 历史记录，留档 |
| tts 工具默认值 | `/opt/hatch/bin/tts` 默认音色为 avocado_v2:MAI_03（工具层，非本 repo） | 生产线已显式传 --voice vdc5723，不受影响；仅记录备查 |

## 2. 旧 schema（schema 1）字段与契约

| 位置 | 遗留字段/规则 | 处置建议 |
|---|---|---|
| `README.md`（整篇） | 旧 schema 说明：`four_q`、`hook{en,zh}`、`segments[{text_en,text_zh,seconds}]`、`media{cover,anim,vo_en,vo_zh,hook3s}`、`dy_intro 250–350 字`、segments[0]＝3 秒钩子段等 | T8 时随 schema v2 整篇重写 |
| `agent_brief.md`（整篇） | 旧 agent 契约：选题四问、3 秒钩子、数字人钩子规范、双版（IG 英文＋抖音中文）流程、抖音 250–350 字简介、E17 等实验期规则 | T8 整篇重写（新契约见 REFACTOR_PLAN T8） |
| `work/2026-10-13 … 2026-11-12` 共 30 个日期目录 | 每日旧 job.json（schema 1）＋旧媒体（anim、hook3s、vo_zh/vo_en、双版成片 final-ig/final-dy、subs-ig/subs-dy、旧封面） | 历史生产档案，建议整体留档或整批归档到 archive/，不要逐个删 |
| `scripts/job_paths.py` 的 schema-1 分支 | 为旧 job 保留的只读解析路径（v2 pipeline 已拒绝 schema 1) | 待 README/agent_brief 完成 T8 且确认不再回溯旧 job 后，可移除 |
| `scripts/compose.py` 的 --anim/--hook 路径 | 旧动画＋数字人钩子合成路径（v2 默认走 --image) | REFACTOR_PLAN 明示「anim 路径保留兼容」；待旧 job 归档后再议 |
| `scripts/make_dy_cover.py` | 旧抖音封面：底图压暗 −0.55＋白字＋金字（旧算账风，已被 make_cover.py 取代） | REFACTOR_PLAN T6 口径「保留一周兼容后删除」——删除时点由用户定 |
| `scripts/verify.py` 旧检查项 | ±1 秒时长比对（现与 v2 的 25–40 秒带检查并存） | 保留无害，可不动 |

## 3. 已废实验线（E 系列）相关

| 位置 | 内容 | 处置建议 |
|---|---|---|
| `work/2026-11-12/job.json` 等末期 job | topic 字段内嵌「E17 判定等待期·观察条」「第 40 条」等实验线标记 | 随旧 job 一并归档 |
| goal-3 侧档案（repo 外） | `~/workspace/goals/goal-3/hidden_files/` 下 performance_log、content-studio-profile 中的 E13/E16/E17/E18 各节与旧定位/钩子规范 | REFACTOR_PLAN T8 要求标注「2026-11-12 被新模式取代」并指向 EDITORIAL_CONSTITUTION.md——属 T8 范围，本次未动 |
| cron `content-studio-daily` | 仍为旧流程定义（当前已暂停） | T11 切换范围，本次按指令未动 cron |

## 4. T0 试点过程产物（`work/pilot-2026-11-12/` 内）

| 位置 | 内容 | 处置建议 |
|---|---|---|
| `vo-test/`、`vo-test2/`、`vo-test3/` | 三轮试听包（含已被否决的全部候选音色） | 定版依据，建议留档 |
| `video/`（首轮 6 条双语样片） | 无 BGM、旧音色（Helio/Magnus）的首轮样片 | 已被 video2/ 定版样片取代，留档备查 |
| `video2/`、`render_v2.py`、`compose_v2b.py`、`make_vo_test*.py`、`v2work/`、`venv/`、`bgm.wav`、`qa*/` 抽帧 | G1 定版原型全套（含 edge-tts 试验 venv 与失败脚本） | 原型已移植进 scripts/；目录本身留档，其中 `venv/` 体积大，可优先清理（待用户点头） |
| `render_pilots.py`、`render.log` | 首轮样片渲染脚本与日志 | 留档 |

## 5. 其他

| 位置 | 内容 | 处置建议 |
|---|---|---|
| `work/2026-11-12/` 根目录的 media-generation-* 原始生成文件 | 旧模式当日的图/动画生成中间产物（含一份 anim、cover webp/json) | 随当日目录归档 |
| `config/douyin.example.json` | 抖音账号配置模板（非敏感） | 与新模式无关，保留 |
| `.git` 工作区状态（2026-11-12 实测） | `agent_brief.md` 有未提交修改；`EDITORIAL_CONSTITUTION.md`、`REFACTOR_PLAN.md`、`work/`、`assets/`、本次改造的 scripts 均未入库 | 推送 GitHub 须用户明确点头后走 Git Data API（本次未推送） |
