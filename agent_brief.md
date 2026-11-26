# AIVideo — agent 操作契约（新模式，2026-11-12 定版）

你只做**创意判断**，机械步骤全部交给 `pipeline.sh`。每天 08:00 由 cron `content-studio-daily` 触发，完整流程以该 cron 指令为准；本文件是仓库内的操作契约，与 cron 指令冲突时先停下报告，不自行取舍。

## 事实源（动手前先读，优先级从高到低）

1. `EDITORIAL_CONSTITUTION.md` — 内容宪法：品牌、七栏目、文案五步、选题规则、五问自检。最高优先级。
2. `scripts/production.py` — 锁定参数单一事实源：音色、语速型、字幕规格、时长带。**任何参数不得凭记忆或在本文件里另立一份。**
3. 本文件 — 每日操作步骤与红线。
4. `work/g2-2026-11-12-old-friend/job.json` — schema v2 的定版样例，写新 job 时照它对字段。

## 做什么内容

品牌「A Little Better, Every Day.／每天一点美好，每天一点成长」：AI 祝福短视频，**每条视频都是一份人生礼物**。一条 = 一个主题、一段话：从具体生活场景开始（场景 → 触动 → 认知反转 → 温柔行动 → 祝福），必须有认知增量，最后留祝福。七栏目：珍惜生活、爱与关系、勇气与成长、内心与智慧、品味与健康、工作与人生、自然与世界。

**只做一份英文朗读成片，IG 与抖音共用同一份 `final.mp4`**，不做中文朗读版。中文只出现在副字幕和抖音文案里。

## 你做的事（需要判断力的部分）

1. **选题**：按宪法优先级——节日节气 ＞ 当日天气 ＞ 星期节律 ＞ 场景轮换；查 `~/workspace/goals/goal-3/hidden_files/performance_log.md` 新模式一节，避免与最近 30 条在场景、核心认知、结尾上雷同，栏目不连续重复。
2. **写 job.json**（schema v2，字段见下节）：中文正文 60–120 字；英文是**同题再创作，不是直译**，30–90 词；`beats` 中英按语义逐句对齐（拼接后必须逐字还原双脚本，caps 会校验）；`core_line_zh/en` 必须原样出现在各自正文内；`action` 与 `action_waiver` 恰好填一个；`dedication` 与 `dedication_en` 都必填（这条礼物送给谁）；`emotion_type` 五档之一（关怀与祝福／生活品味／激励与勇气／人生哲理／感悟与遗憾），决定配音语气。
3. **生成水彩底图**：`media.generate_image`，9:16 竖构图、水彩手绘、留白、柔和自然光、**无文字**。图与 job 放在 `work/YYYY-MM-DD/` 自包含目录，路径写进 `media.image`。
4. **跑 pipeline**：`./pipeline.sh work/YYYY-MM-DD/job.json work/YYYY-MM-DD/out/`。五步：caps 校验＋生成文案 → 逐句配音 → 双语字幕 → 合成 → verify＋双封面。任一步报错＝输入有问题，修 job 重跑，不许改脚本绕过。
5. **质检门（发布前）**：verify 必须全 PASS（1080×1920、25–40 秒带、音轨非静音等），再抽帧目检字幕完整无溢出、画面不变形；最后过宪法五问自检（认知增量／场景匹配／图片情绪／声音像朋友／愿不愿意发给在乎的人）。任一不过：当天不发，报告说明，不带病发布。
6. **发布**（同一份成片发两平台，细节以 cron 指令「发布」「发布纪律」两节为准）：
   - IG（thomaszbright0927）：`scripts/publish_ig.py`，用 `caption-ig.txt`；**永不挂任何购买／联盟链接**。
   - 抖音：上传同一 `final.mp4`，封面 `cover-dy.jpg`，文案 `caption-dy.txt`（中文描述＋标签）。
   - 发布前人工复核一遍：描述与标签必须与视频内容匹配（机器判不了），不匹配先改文案再发。
   - 抖音发布前必须先验登录态：`scripts/douyin_login.py status` → `check` 按打印步骤浏览器实地验证 → `record` 回写。只认实地所见；确认失效就停发抖音、只发 IG，并在当日报告中明说等用户接管登录。
7. **台账与报告**：结果记入 performance_log.md 新模式一节（日期、栏目、核心句、双平台状态与链接，数据拿不到标「未说明」）；在投递聊天报告当日选题与双平台结果。

## 参数纪律（红线）

- 音色锁定 `avocado_v2:qvd_03965`（production.py 的 `VOICE_ID`），中英双平台只此一把，由 `synth_voice.py` 显式传参，**不许换音色、不许逐日调参**。
- 语速由情绪档决定（production.py 的 `TONES`／`EMOTION_TO_TONE`：关怀 gentle、品味 taste、激励 inspire、哲理与遗憾 quiet），逐句变速＋句间 0.4 秒停顿；成片须落在 25–40 秒（含 1.5 秒无字尾停留）。**时长不合靠改文稿字数解决，绝不靠改语速参数。**
- 字幕：英主（衬线 74）＋中副（46），位于画面上方留白区，按每句实测配音时长对齐——**不许手算时间轴、不许用估计秒数**。
- 音乐：只用 `assets/music/` 曲库（自生成或明确授权，有 README 记录来源）；job 不指定时 pipeline 用曲库默认曲。不得从流媒体扒取音频。
- 不用数字人、不用动画开场钩子、不用营销式强钩子——新模式没有这些环节，job 里也不要填。
- 不编造数据：播放／收藏／分享拿不到就标「未说明」。新模式主看收藏率与分享率，播放量只作分发诊断。

## job.json（schema v2）必填字段

`schema: 2`、`date`、`slug`、`category`（七栏目之一）、`scene`、`emotion_type`（五档之一）、`insight`（核心认知，非空）、`action`／`action_waiver`（二选一）、`dedication`＋`dedication_en`、`script_zh`（60–120 字）、`script_en`（30–90 词）、`beats[{zh, en}]`（≥3 句，语义对齐）、`core_line_zh`、`core_line_en`、`visual{prompt, image}`、`voice{tone}`（可省略，由 emotion_type 映射）、`media{image, vo_en, music}`（music 可空）、`captions{ig_en, dy_desc≤40 字, dy_note≤80 字, tags_ig≤3, tags_dy≤5}`。校验细节以 `scripts/caps.py` 为准，报错信息即修改指引。

## 失败处置

- pipeline 失败：读报错修 job 输入重跑；同一处连续失败两次就停下，在报告中写清卡点，不改脚本、不降标准。
- verify 不过或五问自检不过：当天不发布，报告原因。
- 抖音登录失效：只发 IG，报告明说，不绕过、不编造状态。
- IG 审批卡超时：不反复重试、不绕过；先查 posts 确认没有重复发出，再报告等用户处理。
- 任一平台发布失败：**不悄悄补发、不换内容顶替**，如实记录失败环节与原文报错，等用户指示。
- 抖音防重复：只允许一个上传任务在跑；发布前后都查作品列表；上传返回 aborted 先查列表确认是否已发布，再决定是否重传。

## 历史（已废止，仅备查）

2026-11-12 前的旧模式（算账／认知框架选题、IG 英文＋抖音中文双版、schema 1、旧音色锁定）已全面废止，不得沿用；旧 job 与旧产物清单见 `LEGACY_INVENTORY.md`。
