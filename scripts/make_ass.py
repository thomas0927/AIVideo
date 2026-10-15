#!/usr/bin/env python3
"""Generate IG + Douyin .ass subtitle files from job.json.

Timing: each segment's `seconds` estimate is scaled proportionally to the
real TTS audio duration (via ffprobe). IG version uses vo_en's duration,
Douyin version uses vo_zh's. Subtitle timing is purely audio-based, so the
3-second digital-human hook (a video-only prepend) needs no special-casing.

Subtitle spec (from content-studio cron, verified against shuang11/barry .ass):
  PlayRes 1080x1920, every line prefixed {\\pos(540,960)}, main 68px white
  + secondary 52px gold via \\N{\\rSub}.
"""
import argparse
import json
import os
import subprocess
import sys

PLAYRES_X, PLAYRES_Y = 1080, 1920
POS = r"{\pos(540,960)}"
SUB_SWITCH = r"\N{\rSub}"

ASS_TEMPLATE = """[Script Info]
ScriptType: v4.00+
PlayResX: {rx}
PlayResY: {ry}
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Sans SC,68,&H00FFFFFF,&H000019FF,&HAA000000,&HAA000000,0,0,0,0,100,100,0,0,1,3,1,5,60,60,0,1
Style: Sub,Noto Sans SC,52,&H0080E0FF,&H000019FF,&HAA000000,&HAA000000,0,0,0,0,100,100,0,0,1,2,1,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{events}
"""


def resolve(path):
    if os.path.isabs(path):
        return path
    base = os.environ.get("AV_WORKSPACE",
                          os.path.expanduser("~/workspace/goals/goal-3/content-studio"))
    return os.path.join(base, path)


def ffprobe_duration(path):
    if not os.path.exists(path):
        raise FileNotFoundError(f"audio file not found: {path}")
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {r.stderr.strip()[-500:]}")
    return float(r.stdout.strip())


def ass_time(sec):
    if sec < 0:
        sec = 0
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = sec % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def build_ass(segments, total_dur, main_key, sub_key):
    est_total = sum(float(s["seconds"]) for s in segments)
    if est_total <= 0:
        raise ValueError("sum of segment 'seconds' must be > 0")
    scale = total_dur / est_total
    events = []
    t = 0.0
    for s in segments:
        dur = float(s["seconds"]) * scale
        main = s[main_key].replace("\n", r"\N").strip()
        sub = s[sub_key].replace("\n", r"\N").strip()
        text = f"{POS}{main}"
        if sub:
            text += f"{SUB_SWITCH}{sub}"
        events.append(
            f"Dialogue: 0,{ass_time(t)},{ass_time(t + dur)},Main,,0,0,0,,{text}")
        t += dur
    return ASS_TEMPLATE.format(rx=PLAYRES_X, ry=PLAYRES_Y,
                               events="\n".join(events))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True, help="job.json path")
    ap.add_argument("--out-dir", required=True, help="where to write subs-ig.ass / subs-dy.ass")
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    media = job["media"]
    segs = job.get("segments") or []
    if not segs:
        raise ValueError("job.json 'segments' is empty")

    dur_en = ffprobe_duration(resolve(media["vo_en"]))
    dur_zh = ffprobe_duration(resolve(media["vo_zh"]))

    os.makedirs(args.out_dir, exist_ok=True)
    p_ig = os.path.join(args.out_dir, "subs-ig.ass")
    p_dy = os.path.join(args.out_dir, "subs-dy.ass")
    with open(p_ig, "w", encoding="utf-8") as f:
        f.write(build_ass(segs, dur_en, "text_en", "text_zh"))
    with open(p_dy, "w", encoding="utf-8") as f:
        f.write(build_ass(segs, dur_zh, "text_zh", "text_en"))
    print(f"Wrote {p_ig}  (audio {dur_en:.2f}s, {len(segs)} segments)")
    print(f"Wrote {p_dy}  (audio {dur_zh:.2f}s, {len(segs)} segments)")


if __name__ == "__main__":
    main()
