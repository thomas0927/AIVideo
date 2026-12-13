---
name: aivideo-happiness-structure
description: AIVideo 幸福模式写稿：事实包研究、结构公式与遗憾门、主题音乐、AI 搜索逻辑（问题原话命名/文本层/常青测试）。幸福模式日或改幸福稿时读。
---

# AIVideo 幸福模式结构与遗憾门

主 skill：`aivideo-happiness-mode`（路由与事实源优先级）。以下为 2026-12-13 拆分迁移原文，口径不变；与宪法/agent_brief 冲突时按主 skill 事实源优先级。

## Workflow 第 2 步（研究与事实包，幸福侧）

2. Research and write `fact_pack.md` next to the job: check the libraries first, verify gaps externally (official statistics and international organizations first). Every number and every quote in the script must appear in the fact pack with source, year, scope/caliber, and verification notes. Quotes are graded: original words / quoted maxim / reported speech / later summary. Uncertain provenance means the quote is not used.

## Workflow 第 3 步（写 job，幸福模式侧）

3. Write the job (schema 2): structure = quote → familiar life scene → historical fact → current data → life change → regret turn → cognitive reversal → golden line. The regret turn is mandatory (user feedback 2026-12-04): the script must contain one concrete regret point — a specific person who missed or lost a specific small thing — and the core line must be that regret flipped; set `regret_line_zh` / `regret_line_en` to those regret sentences verbatim — caps.py hard-fails a job without them. Chinese 200–380 chars, English 110–190 words (re-created, not translated), beats aligned sentence by sentence, `fact_pack: "fact_pack.md"` set. Within each beat, keep the Chinese and English sentence counts 1:1 wherever possible (2026-12-05 lesson: the Dec 5 Foshan piece had one more Chinese sentence than English in Act 2, which can shift the subtitles half a sentence — `make_ass.py` cuts Chinese into one chunk per English sentence, so a count mismatch folds a sentence boundary into the middle of a chunk); count sentences per beat while writing and rewrite the beat when they differ. Familiar-life passages are scene description only — never invent people, quotes, or data. Averages keep their caveat (an average is not a personal promise).

## Workflow 第 4 步（主题音乐）

4. Theme music: `python3 scripts/make_theme_music.py --tone <tone> --seed <YYYY-MM-DD> --duration 105 --out work/<date>/theme-music.wav`; put the path in `media.music`. Tone map: gentle 72 BPM C pentatonic, taste 84 F, inspire 98 G, quiet 60 C.

## AI 搜索逻辑 (AI-search logic, user-confirmed 2026-12-08)

Distribution's future mainstream is AI search / AI recommendation: people ask an AI "what should I watch, who should I follow" instead of scrolling a feed. Content must be built as problem-solutions that AIs can ingest into their knowledge base and recommend. No chasing viral hits, no trend-jacking. Two mechanisms on this line:

1. **问题原话命名 (name it by the verbatim question)**: every piece's topic and title are the life question the audience would ask out loud, in their own words — the same direction as the standing "为什么……" hook rule (e.g. "为什么年纪越大，时间过得越快"). The job carries `question_zh` / `question_en`; caps.py hard-fails without them, and each question must appear verbatim in the published title text (`captions.dy_desc` for Douyin, `captions.ig_en` for the English caption — the job has no standalone title field).

2. **文本层 (full text layer)**: the published copy must carry the complete text an AI can crawl — question + core answer line + the full verbatim transcript. caps.py appends this text layer to `caption-dy.txt` / `caption-ig.txt` automatically; publish the caption files whole — a short title plus hashtags alone is not publishable copy.

**常青测试 (evergreen test)**: before publishing, ask whether this piece is still the right answer to its question six months from now. If not, it is feed-chasing, not a problem-solution — rewrite or drop.
