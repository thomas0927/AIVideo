---
name: aivideo-production-qc
description: AIVideo 每日生产流程与质检发布：定模式选题、渲染、QC gate、抖音发布、台账日志（Workflow 第 1、6、7、8、9 步）。每日生产必读。
---

# AIVideo 生产流程与质检发布

主 skill：`aivideo-happiness-mode`（路由与事实源优先级）。以下为 2026-12-13 拆分迁移原文，口径不变；与宪法/agent_brief 冲突时按主 skill 事实源优先级。

## Workflow

1. Mode first, then topic: through 2026-12-12 the mode is happiness (standing run unchanged); from 2026-12-13 read the latest performance-log entry's mode marker （模式：幸福／模式：人物） and take the opposite (no marker counts as happiness, so today is person). Rotation state is derived from the log only — no separate state file. Happiness topic: check `library/memo-days.md` for a birth/death anniversary with verified material; otherwise rotate the Guangdong place pool (one place per day, no repeat within 7 days; weather and scenes from that place's actual conditions that day). Person topic: pick a case marked 可视频化 in `video_candidates.md` (clear low point, concrete choice, clear who-it-helped), confirm via the performance log that the same person has not appeared in 30 days and the case email went out ≥3 days ago. Either way fix the column, theme, core insight, and emotion tone, and check the performance log so the last 30 pieces do not repeat place/person, theme, or core line.

6. Render: `./pipeline.sh work/<date>/job.json work/<date>/out/`. Any step failing means the job input is wrong — fix the job, never edit the scripts to get around a check.

7. QC gate (all must pass): verify all PASS (1080x1920, 55–110s band, non-silent audio); fact pack complete; per-beat subtitle sentence-count check — Chinese and English sentence counts match 1:1 in each beat, rewrite the beat when they differ; **regret gate — the script's regret point and the sentence that flips it into the core line can both be pointed to; if either cannot be named, rewrite before rendering, never publish**; every weekday in script, titles, and both platforms' copy matches the actual Beijing weekday of the publish day; narration sentence-gap spot check via silencedetect (intra-beat gaps ≤ 0.3s; beat gaps 0.4s / aha 1.0s excepted); frame-check the first/middle/end frame of every scene plus any action-peak frame, each viewed enlarged (no loop restart, no duplicated landmark, subtitles intact) and judged PASS/FAIL per item against the five-dimension visual commonsense checklist (physics/nature/everyday logic/culture/history), plus in person mode a per-scene "gender matches subject" PASS/FAIL item (third leg of the gender hard gate); a FAIL scene is redone, three failures downgrade it to a safe symbolic scene (objects/landscape/empty, no people, no action), still failing means no publish that day. **Anatomy gate five items (incl. mirror occlusion and front/behind-body zones), physics visual-laws five items （镜子/影子/重力/空间/结构自然规律， per-node physics_spec required), material-transfer behavior, and dense hand-frame QC (≤0.5s intervals across any hand-in-frame or material-transfer segment; behind-the-back passages additionally first/middle/last enlarged with hand/palm/thumb identified per frame) are publish blockers — full text in the node/material bullets under Outsourced generation and in the constitution's 节点图工作流 chapter; node-manifest.json must be complete with PASS gate records and evidence frames (caps.py hard-fails 2026-12-14+ jobs without it).** Then the constitution's five self-check questions.

8. Publish `final.mp4` to Douyin only (platform history: IG+Douyin until 2026-12-08; a same-day three-platform expansion to TikTok was superseded the same afternoon — the user moved TikTok and IG to a separate product-video line, and from 2026-12-09 the happiness line publishes to Douyin alone). Standing discipline: Douyin login state verified in the browser first; if it has lapsed, skip and report; never silently re-post after a failure.

9. Log the piece in the performance log **with its mode marker （模式：幸福 or 模式：人物）** — tomorrow's mode is derived from this entry, so a missing marker breaks the alternation; person mode also records the protagonist and writes the shoot date back into `video_candidates.md`. File the day's newly verified facts, quotes, and golden lines back into `library/` with sources and verification dates.

注：Workflow 第 2、3、4 步见 aivideo-happiness-structure / aivideo-person-mode，第 5 步见 aivideo-visual-gate。
