# AIVideo — AI 祝福短视频生产线

品牌：**A Little Better, Every Day.／每天一点美好，每天一点成长**

每天生产一条「人生哲理一段话」祝福短视频：水彩画面、英文朗读、中英双字幕，自带一句可以带走的小行动。**每条视频都是一份人生礼物**——这是这个仓库的全部工作。内容规则以 `EDITORIAL_CONSTITUTION.md`（内容宪法）为准，本文件只讲生产线本身。

**形态（一份成片，双平台共用）**：只做一份英文朗读版，同一份 `final.mp4` 同时发 Instagram 与抖音，不做中文朗读版。1080×1920，25–40 秒。

## 跑一条

```bash
cd ~/workspace/repos/AIVideo
# 1) 把 job.json 和水彩底图放进自包含的运行目录（参照定版样例 work/g2-2026-11-12-old-friend/）
# 2) 一条命令跑完五步：
./pipeline.sh work/YYYY-MM-DD/job.json work/YYYY-MM-DD/out/
```

产物（`out/`）：`final.mp4`、`subs.ass`、`timings.json`、`caption-ig.txt`、`caption-dy.txt`、`cover-ig.jpg`、`cover-dy.jpg`。

pipeline 在发布前停下。发布由每日 08:00 的 cron `content-studio-daily` 执行（G2 审片通过后的常态流程），不在本脚本内。

## 架构

```
agent（判断）                       scripts（机械，pipeline.sh 五步）
──────────────                     ─────────────────────────────
选题（节日/天气/节律/场景）    →     [1] caps.py        宪法校验＋生成双平台文案
写双语稿（五步结构、beats 对齐） →   [2] synth_voice.py 逐句配音（实测每句时长）
生成水彩底图（无文字）          →     [3] make_ass.py    双语字幕（按实测时长对齐）
质检门（verify＋抽帧＋五问）     →     [4] compose.py     静态图推近＋BGM＋尾停留
双平台发布、台账                ←     [5] verify.py＋make_cover.py  质检＋双封面
```

- **Agent 侧保留**：选题、文案、底图生成、发布前五问自检（语义层，机器代替不了）、发布与台账。
- **代码侧**：文案硬校验、配音合成与语速、字幕时间轴与样式、ffmpeg 合成、成品质检、封面渲染、文案文件生成。报错即停，修输入重跑，不改脚本绕过。

## job.json schema v2

```jsonc
{
  "schema": 2,
  "date": "2026-11-12",
  "slug": "old-friend-message",
  "category": "爱与关系",               // 七栏目之一（见宪法）
  "scene": "想起久未联系的朋友",
  "emotion_type": "关怀与祝福",          // 五档语气之一，决定配音演绎
  "insight": "友情很少真的走散，多半只是在等一个人先开口",
  "action": "今天就给一位很久没联系的朋友，发一条简单的问候",
  "action_waiver": "",                  // 与 action 恰好填一个
  "dedication": "送给那个你一直想联系、却总没开口的朋友",
  "dedication_en": "For the friend you've been meaning to reach out to.",
  "script_zh": "当你想起一位很久没联系的朋友，……（60–120 字）",
  "script_en": "When an old friend comes to mind, ... (30–90 words, re-created, not translated)",
  "beats": [                            // 中英按语义逐句对齐，拼接须逐字还原双脚本
    {"zh": "当你想起一位很久没联系的朋友，别急着把页面划走。", "en": "When an old friend comes to mind, don't scroll past the thought."}
  ],
  "core_line_zh": "友情很少真的走散",     // 必须原样出现在 script_zh 内
  "core_line_en": "Friendships rarely end",
  "visual": {"prompt": "minimal watercolor, ..., no text", "image": "<底图文件>"},
  "voice": {"tone": "gentle"},          // 可省略，由 emotion_type 映射；音色 ID 不写 job
  "media": {"image": "<底图文件>", "vo_en": "<配音输出名>", "music": ""},  // music 可空，用曲库默认
  "captions": {
    "ig_en": "核心句 + 一句祝福（短）",
    "dy_desc": "想起老朋友，就发条消息吧",   // ≤40 字
    "dy_note": "可选的一句祝福",            // ≤80 字
    "tags_ig": ["#Friendship"],           // ≤3 个
    "tags_dy": ["友情"]                    // ≤5 个
  }
}
```

完整定版样例：`work/g2-2026-11-12-old-friend/job.json`（该目录为本地生产档案，work/ 不入库）。硬校验规则以 `scripts/caps.py` 为准：栏目合法、字数与词数带、beats 与双脚本逐字一致、insight 非空、core_line 在正文内、标签数量上限等。

## 锁定参数（不要凭记忆改，改参数须过用户闸门）

全部集中在 `scripts/production.py`，2026-11-12 经 G1 听审锁定：

| 项 | 定版 |
|---|---|
| 音色 | `avocado_v2:vdc_5723` 一把，中英双平台统一，英文朗读 |
| 语速 | 按情绪四档逐句变速（gentle 关怀／taste 品味／inspire 激励／quiet 哲理），句间停顿 0.4 秒 |
| 时长 | 成片 25–40 秒，含结尾 1.5 秒无字幕停留；时长不合靠改文稿，不靠改语速 |
| 字幕 | 英主衬线 74＋中副 46，画面上方留白区，按实测配音时长逐句对齐 |
| 画面 | 水彩静态图＋缓慢推近（zoompan），1080×1920 |
| 音乐 | `assets/music/` 自生成曲库，低于人声，首尾淡入淡出 |

## 脚本一览

| 脚本 | 作用 |
|---|---|
| `scripts/production.py` | 锁定参数与文本工具（单一事实源） |
| `scripts/caps.py` | job 宪法校验＋生成 caption-ig.txt／caption-dy.txt（带「送给……」与品牌句） |
| `scripts/synth_voice.py` | 逐句配音：锁定音色、按情绪变速、超带自动整体调速，输出配音＋timings.json |
| `scripts/make_ass.py` | 按实测时长生成双语字幕，自带字段自检（防字幕缺字） |
| `scripts/compose.py` | 静态图＋zoompan＋BGM 混音＋1.5 秒尾停留 → final.mp4 |
| `scripts/verify.py` | 成品质检：分辨率、体积、时长带、音轨非静音、字幕与底图检查 |
| `scripts/make_cover.py` | 双封面：亮色水彩不压暗，核心句衬线居上＋品牌小字（IG 英文／抖音中文） |
| `scripts/make_bgm.py` | 自生成 BGM 的生成脚本（成品入 `assets/music/`） |
| `scripts/job_paths.py` | job 媒体路径解析（schema 感知；旧 schema 仅只读解析，pipeline 只跑 schema 2） |
| `scripts/publish_ig.py` | IG 发布 |
| `scripts/douyin_login.py` | 抖音登录态主动探测（status／check／record） |
| `scripts/make_dy_cover.py` | 已被 make_cover.py 取代，保留中，删除时点待用户定 |

依赖：Python 3（stdlib＋Pillow）、ffmpeg／ffprobe、`/opt/hatch/bin/tts`。无 secrets 入库。

## 闸门与运行现状

- **G1（声音与风格听审）**：2026-11-12 已通过并锁定上表参数。
- **G2（首条正式片审片）**：2026-11-12 已通过（样本 D「联系老友」，36.2 秒，verify 全 PASS）。
- **每日发布**：cron `content-studio-daily` 每日 08:00（Asia/Shanghai）自动生产并双平台发布，已恢复运行；发布纪律（抖音先验登录态、单一上传防重复、失败不补发、IG 永不挂购买链接）写在 cron 指令与 `agent_brief.md` 里。
- **实验口径**：新模式跑 30 天实验，主看收藏率与分享率，播放量只作分发诊断；周一 `content-weekly-review` 复盘。

执行 agent 的操作契约见 `agent_brief.md`；改造背景与逐项任务见 `REFACTOR_PLAN.md`。

## 历史（已废止，仅备查）

2026-11-12 前本仓库是另一套内容模式（双平台双版、旧 schema），已全面废止；旧产物与代码遗留的盘点和处置建议见 `LEGACY_INVENTORY.md`。
