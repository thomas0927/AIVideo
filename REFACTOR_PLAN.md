# AIVideo 改造计划：从每日内容搬运到每天传递一点美好

版本：2026-11-12。依据：用户定稿《AIVideo 内容模式重构方案》（同日）＋本 repo 代码实地核对。
最高规则：`EDITORIAL_CONSTITUTION.md`（本 repo）。本计划只管实施：逐文件任务、验收标准、顺序与闸门。
状态：计划稿。代码尚未改造；GitHub 未推送（推送须用户明确点头，走 Git Data API）。

## 0. 与上一份梳理稿的参数对齐（以用户定稿为准）

| 参数 | 上午梳理稿 | 用户定稿（采用） |
|---|---|---|
| 时长 | 45–60 秒 | **25–40 秒（初始测试区间）** |
| 中文字数 | 110–150 字 | **60–120 字** |
| 行动落点 | 每条硬门槛 | **尽量有；纯安慰/祝福类可豁免并注明理由**（宪法已按此写） |
| 验证周期 | 14 条观察期 | **30 天实验，七栏目轮换，周复盘淘汰差表达** |
| 栏目 | 5 类覆盖 | **7 个栏目** |
| 品牌句 | 无 | **A Little Better, Every Day.** |

由时长与字数推出的配音硬指标（T0 验收用）：中文 60–120 字 ÷ 25–40 秒 ≈ **3.0–4.8 字/秒**；英文按样本（飞机例约 55 词/25–30 秒）≈ **2.0–2.5 词/秒**。旧模式锁定语速（中文实测约 7.5 字/秒）下 120 字只有约 16 秒，**与新时长带不兼容**——旧配音锁定规则被新模式取代，音色与语速在 T0 重新选定后再次锁定。

## 1. 现有代码实地核对（2026-11-12 读源码，非 README 转述）

| 文件 | 现状（已核） | 与新模式的冲突 |
|---|---|---|
| `pipeline.sh`（67 行） | 强制要求 `media.anim`、`vo_en`、`vo_zh`；hook3s 缺失时回退纯动画；四步：make_ass → compose×2 → verify×2 → caps | 无静态图入口、无音乐、无结尾停留；anim 为必备项 |
| `scripts/job_paths.py`（46 行） | 只导出 COVER/ANIM/VO_EN/VO_ZH/HOOK3S 五个路径键 | 缺 IMAGE/MUSIC 键 |
| `scripts/compose.py`（127 行） | 输入是视频（hook＋loop anim），单音轨 mux（`-map 1:a`），烧字幕，封面从成片 -ss 3 抽帧；FIT_916 为填充裁切不变形 | 不接受静态图片；不混音乐；时长＝配音时长（无 1–2 秒尾停留） |
| `scripts/make_ass.py`（119 行） | 一份 segments 同时生成双版：主语言 68px 白字居中（540,960）＋副语言 52px 金字；按 segments 的 seconds 估计等比缩放 | 双语共用同一分段（新模式双语句数不同，必须独立分段）；居中大字＋金色副字幕是旧信息风，不是水彩阅读风 |
| `scripts/caps.py`（73 行） | 硬校验：dy_desc ≤40 字、dy_intro 250–350 字、tags_dy 4–5、tags_ig 4–6 且须出现在 ig_en 中 | 长简介与强制标签与新模式直接冲突，整文件重写 |
| `scripts/verify.py`（88 行） | 校验 1080×1920、<100MB、时长与配音 ±1 秒、有音轨且非静音、ass 非空 | 无时长带（25–40s）、文案长度、图片、去重校验 |
| `scripts/make_dy_cover.py`（100 行） | 底图压暗（brightness -0.55）＋白字＋金字，Noto Serif CJK Bold | 压暗＋金字是旧算账风，与水彩留白亮色调冲突，替换而非修改 |
| `scripts/publish_ig.py`（59 行） | IG 发布（审批卡） | 可原样保留 |
| `scripts/douyin_login.py`（119 行） | 抖音登录态主动探测 | 可原样保留 |
| `agent_brief.md`（29 行） | 旧契约：选题四问、3 秒钩子、双语独立脚本、旧配音锁定 | 整篇重写（T8） |
| `README.md`（115 行） | 旧 schema 与流程说明 | 随 schema v2 重写（T8） |

可保留的资产：pipeline 的「agent 判断＋脚本机械」分工、verify 的只读质检框架、publish_ig 与 douyin_login、慢运镜审美（改由 compose 内部 zoompan 实现后，不再依赖外部 image-to-video 生成，省一步生成成本；anim 路径保留兼容但新 job 不再使用）。

## 2. job.json schema v2（T1 的交付物，先于一切代码）

设计决策（本计划提出，T0 试点时一并确认）：
- **双语分段独立**：`segments_zh` / `segments_en` 各自按本语言句子切分，make_ass 不再假设双语对齐。
- **底图不带字**：水彩底图由生成工具产出无文字版；核心句文字由封面脚本与字幕承担（生成图内嵌文字易错字、且双语要两张图）。
- **行动豁免显式化**：`action` 可为空，但必须有 `action_waiver` 理由，否则 caps 报错——把宪法的「尽量有」变成可校验规则。

```jsonc
{
  "schema": 2,
  "date": "2026-11-13",
  "slug": "morning-gratitude",
  "category": "珍惜生活",              // 七栏目之一
  "scene": "清晨醒来",
  "emotion_type": "关怀与祝福",         // 五档语气之一，决定配音演绎
  "insight": "能醒来、能呼吸、能重新开始，本身就值得庆幸",
  "action": "起床后，先对自己笑一笑",   // 可空 + action_waiver
  "action_waiver": "",
  "dedication": "送给每一个觉得今天很难的人",  // 转送对象，自检第 5 问的落盘
  "script_zh": "当清晨睁开眼睛，对自己笑一笑……（60–120 字）",
  "script_en": "When you open your eyes in the morning, …（自然改写，非直译）",
  "segments_zh": [{"text": "当清晨睁开眼睛，", "seconds": 3.0}],
  "segments_en": [{"text": "When you open your eyes", "seconds": 3.0}],
  "core_line_zh": "珍惜每一个清晨",
  "core_line_en": "Be grateful for every morning",
  "visual": {
    "prompt": "minimal watercolor, warm morning sunlight through a bedroom window, generous negative space, soft colors, no text",
    "image": "morning-gratitude.png"
  },
  "voice": {"tone": "gentle"},          // 音色 ID 不写 job，用 T0 锁定常量
  "media": {
    "image": "morning-gratitude.png",
    "vo_zh": "morning-gratitude-vo-zh.mp3",
    "vo_en": "morning-gratitude-vo-en.mp3",
    "music": "gentle-piano-01.mp3"      // 可空；来自 assets/music 自有/授权曲库
  },
  "captions": {
    "ig_en": "核心句 + 一句祝福（短）",
    "dy_desc": "珍惜每一个清晨",
    "dy_note": "可选的一句祝福（≤80 字）",
    "tags_ig": ["#DailyWisdom"],        // 0–3 个，不强制
    "tags_dy": ["珍惜当下"]              // 0–5 个，不强制
  }
}
```

## 3. 任务清单（按实施顺序）

### 阶段一：试点定版（先于改代码）

**T0 声音与视觉试点（闸门 G1）**
- 内容：用用户定稿的三个标准样本（A 清晨·关怀、B 吃饭·品味、C 飞机·激励）各做一条完整样片：候选磁性男声音色 × 慢语速、水彩底图、逐句字幕、轻音乐。
- 验收：① 中文语速实测 3.0–4.8 字/秒、英文 2.0–2.5 词/秒，成片 25–40 秒；② 用户盲听选定中/英各一把音色并明确「像朋友说话」；③ 水彩风、字上屏节奏经用户确认；④ 选定结果（音色 ID＋speed＋音乐音量比）写入宪法附录并锁定，此后只改文稿不改参数（旧纪律延续）。
- 不过闸：不进阶段二。备选路径是先解决声音来源（换 TTS 候选/真人录音），不降标准量产。

### 阶段二：代码改造（每项含回归测试：用 T0 样片 job 跑通全链）

**T1 schema v2 与 job_paths.py**
- 改动：新增 IMAGE/MUSIC 键；ANIM/HOOK3S 改为可选（兼容旧 job）；schema≠2 时明确报错提示。
- 验收：v2 样片 job 能导出全部路径；旧 job（2026-11-12 期）仍可解析或给出明确迁移提示。

**T2 compose.py：静态图＋音乐＋尾停留**
- 改动：新增 `--image` 模式（zoompan 缓慢推近 100%→约 108%，30fps，1080×1920 不变形）；新增 `--music` 混音（音乐音量显著低于人声、结尾淡出）；结尾追加 1.5 秒画面停留（音频补静音垫，成片时长＝配音＋1.5s）；保留 `--anim` 旧路径。
- 验收：样片双版成片 ffprobe 为 1080×1920；抽帧（2s/中段/尾帧）不变形、推近平滑无抖动；人声可懂度不受音乐影响（volumedetect 人声段与纯人声版差异在可接受范围，试点时以听感为准）；尾帧停留 ≥1 秒。

**T3 make_ass.py：双语独立分段＋阅读式字幕**
- 改动：分别读 segments_zh/segments_en；每屏 ≤2 行（中文每行 ≤14 字、英文每行 ≤8 词，超长自动断行或报错）；核心句段使用强调样式（衬线、大一号）；字幕位置改为下三分之一区域，不再居中压图；副语言小字改为可选（默认关，job 开关控制）。
- 验收：双版 ass 事件数与各自 segments 一致；抽帧检查无超框、无与画面主体冲突；核心句样式与普通句可区分。

**T4 caps.py 重写**
- 改动：删除 dy_intro 250–350 与强制标签规则。新规则：script_zh 60–120 字；script_en 非空且与 zh 句数比在 0.6–1.6（防直译漏写/注水，仅提示不拦截情绪）；action 与 action_waiver 二选一必填；core_line 必须出现在 script 内（封面承诺兑现）；tags_ig 0–3、tags_dy 0–5；输出 caption 文件格式不变（ig/dy 两文件）。
- 验收：用户定稿五个标准样本（A–E）写成 job 后全过；故意构造的违规样本（无 insight、core_line 不在正文、字数超限）逐一被拦。

**T5 verify.py 扩展**
- 改动：新增时长带校验 25–40 秒（expected 改为配音时长＋尾停留 1.5s，容差 ±1s）；底图存在且为 9:16 或可裁切；保留原五项检查。
- 验收：样片全 PASS；把任一输入换成错误版（横图、50 秒音频）能准确 FAIL 并指明项。

**T6 封面：make_cover.py 替换 make_dy_cover.py**
- 改动：亮色水彩底图不压暗；核心句衬线居中偏上＋品牌小字 `A LITTLE BETTER, EVERY DAY.`；双语各出一张（抖音中文/IG 英文）；旧脚本保留一周兼容后删除。
- 验收：两版封面文字与 core_line 逐字一致；缩略图尺寸下可读；与旧金字压暗风有明确区别。

**T7 pipeline.sh v2**
- 改动：必备项改为 IMAGE/VO_ZH/VO_EN；步骤：make_ass → compose×2（image＋music）→ verify×2 → caps；输出 cover-ig.jpg/cover-dy.jpg；发布前停下等审批（不变）。
- 验收：一份 v2 job 一条命令跑完，产物齐全（final-ig/final-dy、subs×2、caption×2、cover×2），任一步失败即停且报错可读。

**T8 文档层：agent_brief.md 与 README.md 重写＋创意档案对齐**
- 改动：agent_brief 改为新契约（读宪法→日历选题→写双语稿→出图→配音→pipeline→发布→资产台账）；README 更新 schema v2 与流程；goal-3 创意档案 content-studio-profile.md 中旧定位/钩子/E 系列各节标注「2026-11-12 被新模式取代」，指向宪法文件，避免双源规则。
- 验收：新 agent 只读 brief＋宪法即可独立完成一天流程（以 T10 干跑验证）。

**T9 内容资产库与去重**
- 改动：台账字段按宪法选题规则落盘（日期/栏目/场景/核心认知/行动/情绪类型/图片主题＋发布后数据）；caps 或新脚本 `dedup_check.py` 在发布前比对最近 30 条的场景与 insight，雷同报警。
- 验收：用历史任一条的场景＋insight 构造新 job，干跑时被报警；正常新题不误报。

### 阶段三：切换与验证

**T10 干跑一天（闸门 G2）**：按新 brief 完整生产一条但不发布，用户审片（五问自检逐项过）后才允许改 cron。
**T11 cron 切换**：`content-studio-daily` 整段重写为新流程（选题优先级、宪法路径、v2 管线、资产台账）；`content-weekly-review` 改为新指标口径（3 秒留存/完播、收藏率、分享率、关注转化；按账号自身基线比较、播放 <100 不进判定分母——沿用旧教训）。旧 E13/E16/E17/E18 在台账结项存档，注明「用户改向，未判定」。
**T12 30 天实验**：每天双版各一，七栏目轮换；周复盘按四组指标淘汰差表达、保留好栏目；第 30 天做转正/调整判定，判定线在实验开始前由用户确认（提议：以分享率＋收藏率的中位数较第 1 周基线的变化为主判据，不预设绝对播放量）。

## 4. 风险与未决项（实施前要清掉）

1. **背景音乐版权**：音乐只能用自生成或明确授权的曲目，存 `assets/music/` 并记录来源；不得从 Spotify/流媒体扒取（Spotify 连接器只用于检索与播放，不提供可商用音频文件）。
2. **TTS 音色池未知**：当前 tts 工具没有公开音色列表命令，候选磁性男声要靠试听发现；若池内无合格音色，T0 即卡住，须先报用户再找替代来源，不得将就。
3. **双语字幕时长**：双语独立分段后，两版成片时长可不同（各按本版配音），这是预期行为，封面与简介不得再假设双版等长。
4. **agent_brief.md 当前有未提交的本地修改、work/ 未跟踪**（git status 实测）：改造前先把工作区状态给用户过目，避免覆盖他未入库的改动；全部改造先本地完成，推送 GitHub 等用户点头。

## 5. 实施顺序一页纸

T0 试点定版（G1：用户听审）→ T1 schema → T2 compose → T3 make_ass → T4 caps → T5 verify → T6 封面 → T7 pipeline → T8 文档 → T9 资产库 → T10 干跑（G2：用户审片）→ T11 cron 切换 → T12 30 天实验。
