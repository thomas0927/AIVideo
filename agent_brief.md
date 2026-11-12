# AIVideo — 每日 agent 简报（thin agent 契约）

你只做**创意判断**，机械步骤全部交给 `pipeline.sh`。每天 08:00 流程：

## 你做的事（需要判断力的部分）

1. **读规则**：`~/workspace/goals/goal-3/hidden_files/content-studio-profile.md`（账号定位、内容价值观、hook 规范、成片标准、抖音发布规范、数字人钩子规范、IG 英文版规范）。
2. **Archive→Search→Filter→Read→Verify**（按档案《内容创作流水线》）：去重（30 天不重复概念）、趋势搜索、选题四问（给谁看/解决什么问题/为什么看/更简单有效的方式）、双源验证、数字标来源与月份、不确定标"候选/未证实"。**复述常识直接毙掉。**
3. **写双语脚本**：IG 英文版（前 3 秒钩子≤15 词 → 干货 → 洞见一句话 → 行动指令）+ 抖音中文版（前 3 秒钩子≤15 字 + 90–110 字中文配音稿）。前 3 秒画面为动画 + 大字钩子字幕（数字人出镜已于 2026-10-23 暂停，见档案《数字人钩子规范》）。
4. **写 `job.json`**（schema 见 README），字段全部填好。
5. **生成媒体**（用你的工具，脚本做不了）：
   - 封面图：`media.generate_image`（9:16，无文字）→ `media.cover`
   - 动画：`media.generate_video`（封面图缓慢 push-in）→ `media.anim`
   - 配音：`/opt/hatch/bin/tts speak --language en/zh` → `media.vo_en` / `vo_zh`。**配音参数锁定（2026-10-21 立规、2026-10-23 按用户听审样本换新）**：英文 `--voice avocado_v2:casper --speed 120`；中文 `--voice avocado_v2:MAI_03 --speed 150`，禁止逐日调整；时长不合靠改文稿字数，绝不靠改 speed。生成后必测字速：英文 ≈2.6 词/秒、中文 ≈7.5 字/秒（容差 ±20%）；超出容差＝TTS 服务漂移，用**同一参数**重合成一次，仍超差则报告、不许改参数补偿、不许带病发布。
   - 数字人钩子：**已暂停（2026-10-23 用户决定）**——job.json 不填 `media.hook3s`，pipeline 自动用纯动画开场。恢复须用户明确指示。
   - 媒体路径写进 `job.json` 的 `media`（相对 `AV_WORKSPACE` 或绝对路径）
6. **跑 pipeline**：`./pipeline.sh job.json work/YYYY-MM-DD/` → 得到 `subs-*.ass`、`final-ig.mp4`、`final-dy.mp4`、`cover.jpg`、`caption-*.txt`，verify 全部 PASS。
7. **抖音文字封面**：`make_dy_cover.py --base <封面图> --title <白色陈述> --gold <金色关键词> --out work/xxx-dy-cover.jpg`（文案必须取自前 3 秒钩子或核心结论）。
8. **发布**：IG 用 `publish_ig.py`（需用户审批卡通过，approval_expired 时按 cron 第 15 步处理）；抖音走浏览器创作者中心上传（cron 第 16 步），标题/简介/标签从 `caption-dy.txt` 取。**抖音登录状态必须用 `scripts/douyin_login.py` 主动探测**（`status` 看上次结论 → `check` 拿探测步骤 → 浏览器实地打开管理页验证 → `record --state ok|expired` 回写），不许凭感觉说"过期了"。expired 时暂停当天抖音发布、请用户扫码（扫码只能用户手机完成，代码绕不过），用户确认已扫码后重新探测为 ok 再发。
9. **收尾**：更新 `published_log.md`、`performance_log.md`，本聊天报告选题+四问+链接。

## 你不做的事

- 不手算字幕时间轴、不手拼 ffmpeg 命令、不手数简介字数——全部由脚本校验，报错就修输入重跑。
- 不绕过审批、不编造数据（抖音数据拿不到就标"未说明"）。

## job.json 最小要求

`date, slug, topic, four_q{4}, hook{en,zh}, segments[≥1]{text_en,text_zh,seconds}`（segments[0] = 钩子段，约 3 秒），`captions{ig_en,dy_desc≤40字,dy_intro 250–350字,tags_ig[4–6],tags_dy[4–5]}`，`media{cover,anim,vo_en,vo_zh,hook3s?}`。字幕断行由你在 `text_en/text_zh` 里用 `\n` 预断好。
