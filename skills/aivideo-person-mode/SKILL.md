---
name: aivideo-person-mode
description: AIVideo 人物模式写稿：主人公档案、六幕结构与 beat role、性别硬门、预防性编译 v5、声音/产品/效果/服装锁 v6。人物模式日或改人物稿时读。
---

# AIVideo 人物模式与性别硬门

主 skill：`aivideo-happiness-mode`（路由与事实源优先级）。以下为 2026-12-13 拆分迁移原文，口径不变；与宪法/agent_brief 冲突时按主 skill 事实源优先级。

## Workflow 第 2 步（人物侧）

**Person mode: the fact pack must carry a 主人公档案 (protagonist profile) section** fixing gender, per-beat age stages, body features, and hair/dress identifiers before any generation (gender hard gate, 2026-12-12; caps.py hard-fails without it).

## Workflow 第 3 步（写 job，人物模式侧）

**Person mode** (`mode: "person"` in the job; absent mode means happiness): structure = question hook → ordinary world → fall → regret point → transformation → helps others → core line + blessing. Annotate every beat with `role` (`hook`/`ordinary`/`fall`/`regret`/`transform`/`help`/`core`, or a list such as `["help", "core"]` for the closing beat) — caps.py hard-fails on a missing act, wrong order, regret line outside the regret beat, or core line outside the core beat. The regret point is an irreversible loss (a specific person, a specific thing now gone for good), heavier than happiness mode's missed small thing, and the core line must flip it. Fact pack draws from the case archive plus re-verification of the details the script uses; income figures are self-reported — omit them or attribute them explicitly, never present them as verified or as an earnings promise. **Gender hard gate (2026-12-12, after the user flagged that gender was never distinguished — it lived only in rule prose, which is how the Bethany one-armed-girl silhouette got animated into a photorealistic adult man): gender is a pre-generation written field + a mandatory prompt word + a frame-QC item; missing any one, no render.** The job must carry `subject{name, gender: "female"|"male", age_stages (per-beat age stages), body_features}`; every visual prompt (`visual.prompt`, beat `visual_prompt`, each headed section of `visual_prompts.md`) must contain a gender word for the subject (female: girl/woman/she/her; male: boy/man/he/his — pick by age stage); caps.py hard-fails on a missing subject, a gender outside the enum, a fact pack without 主人公档案， any prompt without a gender word, or no prompt source at all. Silhouettes and back views are not exempt: hair, build and dress must read as the subject's gender, never neutral enough for the model to animate into the other sex. Happiness mode needs no subject; old jobs stay valid. Depict the real person only as back view / silhouette / distant figure, never a photorealistic AI face; hint at the low point, never render gore or suffering detail. Faith and other sensitive stances appear only as one attributed self-report line, no doctrine. Word bands, sentence-count parity, question naming, and text layer are identical to happiness mode.

- **预防性编译 v5 同步（2026-12-13）**：人物模式动作设计先过最简动作评审（删工具/交叉/镜面/背后手，能删则删，工具非必需不用、徒手默认）；提示词由结构化规格按物理/人体/自然规则模板编译生成（核心约束前置、字段可追溯），不手写自由提示词；起始帧状态先定义再生成。

- **声音/产品/效果/服装锁 v6 同步（2026-12-13 Q4 v8 纠偏）**：配音性别与出镜人物一致、逐段同音色、TTS 后基频/听检校验；出瓶段 product_spec 锚定（瓶型/颜色/泵头/标签大字/真实参考图）逐段同规格、标签不消失；after_use 效果证据身体≥2+面部≥1、痛点基线同部位对比，只微笑放松 FAIL；服装 garment_lock 跨段一致、换装只许段界切镜声明、段内不变；双肘完整入画、物料颜色锚定。细则见 tiktok skill v6 节。
