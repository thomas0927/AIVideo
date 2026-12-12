# Video pre-publish QA

## Purpose
Catch visual, text and voice defects in an AI-generated short video before it is published, by verifying the final render mechanically instead of trusting the pipeline that produced it. Use whenever a generated short video is about to go public (IG Reel, Douyin, or similar), from a scheduled pipeline or an interactive session.

## Workflow
1. Probe the final file with ffprobe: confirm the resolution equals the target (e.g. 1080x1920 for vertical), the duration is sane, and exactly one audio stream is present.
2. Confirm voice consistency: this video uses the project's locked voice identity and locked speech-rate parameter. Measure the actual speech rate after synthesis and compare it against the locked rate; if it drifts beyond the project's tolerance, regenerate with the same parameters. Fit duration by adjusting script length, never by changing the rate. If drift persists after regeneration, stop and report.
3. Extract still frames from the final render, first second, middle, last second, plus one frame inside every AI-generated segment (digital-human hook, image-to-video clip), and view each frame as an image with muse.read. Check: faces and bodies are proportionate (no stretching or squashing), no garbled or cut-off on-screen text, subtitles legible and inside safe margins, no black bars or unintended cropping. **Visual commonsense (2026-12-12, after a shipped piece showed tea not pouring from the spout, drinkers seated in water, and wrong dynasty dress): every sampled frame, viewed enlarged one by one (a contact sheet is an overview, not a verdict), must pass physics (liquid only from openings and downward, solid support under people/furniture, object counts constant, no fused limbs), nature (season/weather/light consistent), everyday logic (posture, utensil use, scale), culture (local custom and object forms), and history (era-correct dress/architecture/objects, no cross-era mixing). Any failure is a FAIL: redo that segment or downgrade to a safe symbolic scene; never publish it.** Read the subtitle file end to end as text as well: no rendered line starts with a closing punctuation mark such as a period, comma or exclamation mark, and no line is punctuation alone. Frame sampling cannot catch a bad break in a sentence you did not sample, so the text check covers every line.
4. Aspect-ratio rule for any resize: never apply a bare scale=W:H when the source aspect differs from the target. Use scale-to-fill plus center crop (scale=W:H:force_original_aspect_ratio=increase,crop=W:H) so the picture is never distorted.
5. Read the entire caption/description file end to end: fix typos, confirm lengths and tag counts meet the platform spec, and confirm the text describes what is actually in this video.
6. Verify every weekday against today in Beijing time. Take today's weekday from the run clock in Asia/Shanghai, or from a verified `date` command result in this session, and never derive it from memory. Read the script, the subtitle file, the title, and the copy for both platforms end to end, and check every weekday word against today's weekday. A weekday that describes today must match today's weekday exactly, and any mismatch blocks publishing until the copy is rewritten. When a line sets a story on a different weekday, confirm the copy makes clear it is a story setting and not today, and re-check it before publishing.
7. View the cover image with muse.read: text legible at small size, no typos, and the promise on the cover is kept by the video's first seconds or core conclusion. Check the background behind every text line: the title block must sit on plain, low-texture background, not over busy texture or a pictured subject, or the smaller lines blur even when the main line reads fine. Reposition the block before publishing when any line crosses texture.
8. Record PASS/FAIL per check. Any FAIL blocks publishing: fix, re-render, and re-run this checklist from step 1.

## Output Contract
A short QA report listing each check with PASS/FAIL and, on FAIL, what was wrong and what changed. Nothing is published while any check fails.

## Operating Rules
1. Verify the exact final file that will be uploaded, never an intermediate or a previous day's file.
2. Run these steps fresh every time; the pipeline's own checks do not count as this check.
3. After three failed fix attempts on the same defect, stop iterating and report the specific failure for direction.
4. Scope is short-form video only; for documents, spreadsheets, PDFs, and web artifacts use artifact_testing.
5. A weekday mismatch is a FAIL and blocks publishing, like any other failed check.

## Available connectors

Use muse.connector_search to find the current connector docs before following recovered instructions.
