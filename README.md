# AIVideo — 每日 IG + 抖音成片流水线（thin agent + thick scripts）

把 `content-studio-daily` cron 里所有**确定性/机械步骤**搬进代码，
agent 每天只做创意判断（选题、脚本）并输出一个小 `job.json`，
脚本完成其余一切。目标：每天省 token、零手算、报错即停。

## 架构

```
agent（判断）                    scripts（机械）
─────────────────               ─────────────────────────
选题/脚本/简介文案               make_ass.py    字幕时间轴+样式
  → job.json  ─────────┐        compose.py     拼接+混音+烧字幕
media 生成（工具）      ├──────→ verify.py      成品质检
  cover/anim/vo/hook3s ─┘        caps.py        简介字数/标签校验
                                 make_dy_cover.py 抖音文字封面
pipeline.sh 串起: make_ass → compose×2 → verify×2 → caps
                                 publish_ig.py  IG 发布（需人工审批）
```

**Agent 侧保留**：内容流水线（Archive→Search→Filter→Read→Verify）、
选题四问、双语脚本、简介/标签文案（口语化去 AI 味、内容匹配由人判断）、
媒体生成（image/video/TTS 工具）、发布审批与抖音浏览器上传、台账更新。

**代码侧**：字幕时间轴计算、ASS 样式、ffmpeg 拼接/混音/烧录、封面渲染、
质检（音轨非静音、分辨率、大小、时长）、简介字数与标签数量校验。

## job.json schema

```jsonc
{
  "date": "2026-10-13",
  "slug": "xianyu-135",
  "topic": "闲鱼135元AI会员避坑",
  "four_q": {
    "audience": "想省钱买AI会员的学生党",
    "problem": "分不清代充和官充，怕封号",
    "why_watch": "135块可能是买封号套餐",
    "simpler_way": "走官方教育优惠，比代充便宜且安全"
  },
  "hook": {
    "en": "That 135-yuan AI membership is selling your account.",
    "zh": "135块的AI会员，卖的是你的账号"
  },
  "segments": [
    {
      "text_en": "That 135-yuan AI membership\nis selling your account.",
      "text_zh": "135块的AI会员，\n卖的是你的账号。",
      "seconds": 3.0
    },
    {
      "text_en": "Sellers rent you a shared login.\nOne ban wipes everyone.",
      "text_zh": "卖家租给你的是共享账号，\n一封就是一串。",
      "seconds": 5.0
    }
  ],
  "captions": {
    "ig_en": "Full IG caption: hook + body (tags NOT included here)...",
    "dy_desc": "135块的AI会员，卖的是你的账号",
    "dy_intro": "约300字口语化简介……（250–350字）",
    "tags_ig": ["#SaveMoney", "#AITools", "#MoneyHabits", "#SpendSmarter"],
    "tags_dy": ["省钱", "AI避坑", "学生党", "消费观念"]
  },
  "media": {
    "cover": "xianyu-135-cover.jpg",
    "anim": "xianyu-135-anim.mp4",
    "vo_en": "xianyu-135-vo-en.mp3",
    "vo_zh": "xianyu-135-vo-zh.mp3",
    "hook3s": "hook3s.mp4"            // 可选；缺失时自动回退为纯动画开场
  }
}
```

- `segments[0]` 必须是钩子段（约 3 秒，对应数字人画面）；`hook` 字段供封面文案与简介复用。
- `text_en`/`text_zh` 里的 `\n` = 字幕断行（agent 预断好，精简）。
- `seconds` 是估计时长；`make_ass.py` 按真实配音时长等比缩放。
- `media` 路径可相对 `AV_WORKSPACE`（默认 `~/workspace/goals/goal-3/content-studio`），也可绝对。

## 每日调用（cron 侧）

```bash
cd ~/workspace/repos/AIVideo
# agent 写好 job.json 并生成媒体后：
./pipeline.sh /path/to/job-2026-10-13.json work/2026-10-13/
# 通过后（verify 全 PASS）：
python3 scripts/make_dy_cover.py --base "$AV_WORKSPACE/xianyu-135-cover.jpg" \
  --title "135块的AI会员\n到底值不值？" --gold "卖的是你的账号" \
  --out work/2026-10-13/xianyu-135-dy-cover.jpg
# IG 发布（审批卡通过后）：
python3 scripts/publish_ig.py --mp4 work/2026-10-13/final-ig.mp4 \
  --cover work/2026-10-13/cover.jpg --caption-file work/2026-10-13/caption-ig.txt
# 抖音：浏览器上传 final-dy.mp4，文案取 caption-dy.txt
```

pipeline.sh 在发布前停下；发布需要人工审批，不在自动化内。

## 脚本一览

| 脚本 | 输入 | 输出 |
|---|---|---|
| `make_ass.py --job --out-dir` | job.json + vo mp3（ffprobe 时长） | subs-ig.ass / subs-dy.ass |
| `compose.py` | hook3s?/anim/audio/subs | final mp4（+可选 cover.jpg） |
| `verify.py --mp4 --ass --expected-duration` | 成片 | PASS/FAIL（exit 1  on fail） |
| `caps.py --job --out-dir` | job.json | caption-ig.txt / caption-dy.txt |
| `make_dy_cover.py` | base 图 + 文案 | 1080x1920 抖音文字封面 |
| `publish_ig.py` | mp4/cover/caption-file | CLI 输出（media_fbid/URL） |

依赖：Python3（stdlib + Pillow，仅封面脚本用）、ffmpeg/ffprobe、
instagram-cli。无 secrets；IG 账号 id 走 `IG_ACCOUNT_ID` 环境变量。

## 与 cron 的关系

本 repo 不修改任何现有 cron 或 workspace 文件。`content-studio-daily`
的 cron 体可逐步瘦身为：读规则 → 选题/脚本 → 写 job.json → 生成媒体 →
跑 `pipeline.sh` → 发布 → 台账。机械细节以本 repo 为准。
