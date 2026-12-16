# AIVideo — agent 操作契约（指针版，2026-12-13 去重）

你只做**创意判断**，机械步骤全部交给 `pipeline.sh`。每天 08:00 由 cron `content-studio-daily` 触发。

**唯一源分工（2026-12-13 立，禁止复述）**：内容口径只在宪法（主文件 `EDITORIAL_CONSTITUTION.md` 路由＋`constitution/` 五子文件正文，2026-12-13 拆分）；本文件只管执行契约（路径/命令/schema/失败处置）；锁定参数只在 `scripts/production.py`；机械硬门只在 `scripts/caps.py`；skill（aivideo-happiness-mode）只做路由指针；cron 只留骨架＋指针。规则变更只改唯一源，其余处只更新指针。

## 事实源（动手前先读，优先级从高到低）

1. 宪法 — 内容唯一源：先读主文件 `EDITORIAL_CONSTITUTION.md` 路由表，再按工序只读对应 `constitution/` 子文件（01 品牌内容／03 人物模式／04 画面常识门／05 节点图与自检；02 幸福系统 2026-12-17 起停更、仅历史备查），禁止整读全部子文件。涵盖：品牌、七栏目、人物模式 v2 结构公式、遗憾门、性别硬门、画面常识门、节点图工作流、人体/物理五项、物料细则、手部加密帧检、五问自检。冲突以宪法为准。
2. `scripts/production.py` — 锁定参数单一事实源（音色/语速型/字幕/时长带）。**任何参数不得凭记忆或另立一份。**
3. `library/` — 四库（regions-guangdong/history-facts/quotes/golden-lines/memo-days .md 为生产源，jsonl 为召回镜像，按键查询防整读）。
4. 本文件 — 执行契约。
5. 样例：人物模式 `~/workspace/projects/story-test-bethany/`（幸福样例 `work/pilot-2026-12-03-happiness/` 仅历史备查）。

## 每日流程（骨架，细则查宪法对应章）

1. **定模式**：2026-12-17 起全面切换人物故事模式，每天人物模式，停幸福/人物逐日交替，幸福线停更；不读台账推导模式，不以幸福模式顶替（无合格人物选题当天不发）。
2. **选题**：从 `~/workspace/goals/goal-2/hidden_files/video_candidates.md` 选人物（邮件错开 ≥3 天、同人物 30 天不重复，见宪法人物章）。定栏目/主题/核心认知/情绪档，查台账避 30 条内雷同。
3. **事实包**：先查四库，缺口外部核实（数据源与核实八项见宪法）；写入 `work/YYYY-MM-DD/fact_pack.md`，含每幕「画面核实」规格，含「主人公档案」节（caps 硬校验）。**无事实包不出片。**新增已核实材料当天回存四库。
4. **写稿与 job.json**：结构公式、字数带、遗憾门、问题命名、性别硬门、beat role 全部按宪法对应章；自 2026-12-17 起按宪法 03 人物模式 v2 七步适配版（结果切片＋悬念提问→人物缺口→现实困境→关键行动→答案揭晓→情感落点，映射现有六幕 role；信息层 what→why→how→meaning；成片 60–75 秒）。字段清单见下节 schema。英文同题再创作非直译；逐幕数中英句数，差一句改稿。
5. **主题音乐**：`python3 scripts/make_theme_music.py --tone <tone> --seed <YYYY-MM-DD> --duration 105 --out work/YYYY-MM-DD/theme-music.wav`，路径写 `media.music`。四档 BPM 见宪法。
6. **节点图＋分幕素材**：按宪法「节点图工作流」章执行（四节点/人物模式映射/静图过门/末帧接续/坏节点单重做）；job 目录必须有 `node-manifest.json`（2026-12-14 起 caps 硬校验，字段见下节）。每 beat 一张水彩图（9:16、无文字、构图完整、地标只出现一次）逐张放大过画面常识门才动图化；高风险动作静图加微动。提示词存 `visual_prompts.md`，每幕含性别词。第 1 幕静图→`media.image`，动图按 beat 顺序→`media.scenes`；动图全失败才回退单图并报告。
7. **跑 pipeline**：`./pipeline.sh work/YYYY-MM-DD/job.json work/YYYY-MM-DD/out/`（caps→逐句配音→双语字幕→合成→verify＋双封面）。报错修 job 重跑，不改脚本绕过。
8. **质检门**：verify 全 PASS；事实包完备；字幕句数核对；星期逐字核对（北京时间当日）；旁白 silencedetect 句间 ≤0.3 秒（beat 间隔除外）；逐幕抽帧按宪法画面常识门＋人体/物理五项＋物料细则＋手部加密帧检逐项 PASS/FAIL 记录，加性别一致项；遗憾门逐句指出遗憾点与翻转句；宪法五问自检。任一 FAIL 该幕重做，三次不过降级安全象征，仍不过当天不发。
9. **发布**：仅抖音。发布前验登录态：`scripts/douyin_login.py status`→`check` 浏览器实地验证→`record` 回写；失效停发报告。文案 `caption-dy.txt`、封面 `cover-dy.jpg`，描述标签与内容匹配人工复核；**抖音固定标签 #英文 #慢速英语 #故事 每条必带（2026-12-14 用户令，tags_dy 共≤5、余≤2 内容标签，caps 对 2026-12-15 起 job 硬校验）**。防重复与失败不补发见 cron 发布纪律。
10. **台账与报告**：performance_log.md 记日期/**模式标记（必填，固定人物）**/栏目/人物/主题/核心句/抖音状态链接，数据拿不到标「未说明」；回写 video_candidates 已拍日期；四库回存；聊天报告当日结果。

## 参数纪律（红线，数值以 production.py 为准）

- 音色锁定、语速按情绪档、beat 内逐句合成、aha 前停顿、55–110 秒带：全部 production.py 定义，**时长不合改文稿字数，绝不改语速参数**。
- 字幕按实测配音时长对齐，不手算时间轴。音乐每日新生成，曲库仅故障回退，不扒流媒体音频。
- 不用数字人/动画钩子/营销强钩子；不编造数据，主看收藏率与分享率。

## job.json（schema v2）必填字段

`schema: 2`、`date`、`slug`、`mode`（2026-12-17 起新 job 必填 `person`；旧 job happiness/缺省仅历史兼容）、`category`（七栏目之一）、`scene`、`emotion_type`（五档之一）、`insight`、`fact_pack`（通常 `"fact_pack.md"`，文件必须存在）、`action`／`action_waiver` 二选一、`dedication`＋`dedication_en`、`script_zh`（200–380 字）、`script_en`（110–190 词）、`beats[{zh, en, role}]`（≥3，role 必填：hook/ordinary/fall/regret/transform/help/core 或列表）、`core_line_zh/en`、`regret_line_zh/en`（正文原句，caps 逐字校验）、`question_zh/en`（zh 逐字进 `captions.dy_desc`、en 逐字进 `captions.ig_en`）、`subject{name, gender, age_stages, body_features}`（必填）、`visual{prompt, image}`、`voice{tone}`（可省）、`media{image, vo_en, music, scenes}`、`captions{ig_en, dy_desc≤40 字, dy_note≤80 字, tags_ig≤3, tags_dy≤5 且含固定 英文/慢速英语/故事}`。`node-manifest.json`（2026-12-14 起必备：四节点 effect/pain/solution/cta 顺序固定，每节点 maps_to/image/image_prompt/video_prompt/anatomy_spec/physics_spec{light_source, mirror, support_surface}/material_transfer（无转移填 null）/gate_record{anatomy,commonsense,gender_identity,evidence}）。校验细节以 `scripts/caps.py` 为准，报错即修改指引。

## 失败处置

- pipeline 失败修 job 重跑；同处连败两次停下报告卡点，不改脚本不降标准。
- verify/五问不过当天不发布并报告。抖音登录失效当天不发、报告明说，不绕过。
- 发布失败不悄悄补发、不换内容顶替，记录环节与原文报错等指示。
- 抖音防重复：单一上传任务；发布前后查作品列表；aborted 先查列表再决定重传。

## 历史（已废止，仅备查）

2026-11-12 前旧模式与 2026-11-12～12-02 祝福模式已废止（编造小故事、旧字数带、曲库垫乐不得沿用），清单见 `LEGACY_INVENTORY.md`。
