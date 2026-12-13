---
name: aivideo-probe-hand-qc
description: AIVideo 探针后管线 v2、关键帧一致性、手部加密帧检、背景音 v4、判定校准。生成与验收时读。
---

# AIVideo 探针管线与手部帧检

主 skill：`aivideo-happiness-mode`（路由与事实源优先级）。以下为 2026-12-13 拆分迁移原文，口径不变；与宪法/agent_brief 冲突时按主 skill 事实源优先级。

**关键帧一致性与逐段要素（2026-12-13 用户纠正＋探针后管线 v2，人物模式同步）**：关键帧对先行时同一人物锚点、同一肤色/发型/服装、同一光线场景色温，一致性（肤色/发型/服装/色温）逐项过门才图生视频；逐段提示词要素为背景画面/人物动作/讲话内容/场景变化/背景音乐（**表情变化删出提示词改文案层**），一段一动作 2–4 秒、提示词 ≤100 词；全生成线不混真实素材段，FAIL 重生成不降级混剪。

- **探针后管线 v2（2026-12-13 用户按探针推荐裁定，人物/幸福两模式同守，覆盖上方冲突口径）**：依据 tiktok 线 AUDIT/PROBE-solution-2026-12-13（一段一动作 4 秒成立、8 秒多 beat 靠变异跳 beat、约束堆叠 309 词仍退化、表情 beat 被演成哭脸、生成者自判 PASS 不可信）。**一段一动作、生成段长 2–4 秒**（8 秒多 beat 退役；旁白时长靠静图微动拉伸/停留承担，不靠一段多 beat 动作）；**约束预算分级**——核心约束（性别词、手别/拇指、物料落点、物理规格）前置，视频提示词目标 ≤100 词、次要约束删减或沉到判定表/文案层，**表情 beat 删出提示词**（皱鼻等改字幕/文案交代，逐段要素不再含表情变化）；**关键帧对 `keyframe_pair{first, last}` 替代单节点图**（动作前/后状态图，两张都逐张放大过门才图生视频，尾帧接续）；涂抹类动作默认可见区（肩/上臂，工作面朝镜头），备选掌涂抹/切镜藏转移，刷子背后涂抹禁用，起始图裸肩/吊带与模型默认对齐（人物模式涉及涂抹/物料时同守）；标签类大字由专用静止展示段承担、规格小字移出生成判定、动作段不判标签（本线无产品时 N/A）；**best-of-3 只用于已验证动作**，未验证动作先单段探针过半才进整片；**独立盲判＋结构化判定表**——判定者不看生成意图/提示词，只看 0.5 秒抽帧逐帧放大＋判定表逐项打分落盘（QA skill 盲判节），生成者自判 PASS 不作数。manifest 每节点必填 `segment_duration_s`（2–4）与 `keyframe_pair{first, last}`，caps.py 对 2026-12-14 起 job 机械校验（此前 job 不误杀）。全生成线/两线不混/人体物理门/性别硬门保留。

- **Dense hand-frame QC （手部加密帧检， 2026-12-13)**: any segment with hands in frame is frame-checked at **≤0.5s intervals across the whole segment**, judged per frame against the anatomy five items — first/middle/last sparse sampling is not sufficient for hands (a hand can flip mid-motion between sampled frames; 2026-12-13 pilot round 2 shipped a reversed behind-the-back hand at 9–11s that sparse sampling judged PASS). A behind-the-back hand passage additionally gets its own first/middle/last frames enlarged, hand identity/palm/thumb named in each; material-transfer segments get the same density through the transfer. Any FAIL frame = discard and rework that segment/node alone.

- **背景音与完整句 v4（2026-12-13，TikTok/IG 线同守，抖音主题音乐口径不变）**：母版默认只带人声，TikTok 发布时从 TikTok 曲库添加、IG 用自有曲库或授权烘焙音轨，manifest 声明 `music{source: platform_library|embedded|none, track_hint}`；画面可断、话要说完整——每段配音/字幕完整句、段界不截断、段长服从完整句（改文案缩句或调段长，不截话不加速），判定表 `speech_completeness`。细则见 tiktok skill v4 节。

- **Judge calibration + unverifiable=FAIL (2026-12-13)**: judging processes blind-test the golden regression set (user-first-caught defect frames + clean frames; pre-registered line detection >=90%, false positives <=10%) before their PASS counts. Measured: contact-sheet impression 1/14, single-frame enumeration 9/14, +crops/U-F-H-E elbow attribution 10/14, +unverifiable=FAIL (elbow junction not visible in-frame / crossing without clear occlusion boundary / chain completed by speculation = limb_count FAIL; PASS needs every shoulder->elbow->hand chain fully visible) 13/14. Contact-sheet-only records invalid; scorecard not filed = FAIL; limb_count per-frame enumeration arithmetic-checked; high-risk poses (crossed arms, elbows at frame edge, behind-back hand) downgraded by design or pose-probed first; keyframes 2-3 candidates selected by enumeration before animation; dual judges with staggered prompts for anatomy. Full text: QA skill step 3b.
