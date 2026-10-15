#!/usr/bin/env bash
# AIVideo pipeline: job.json -> subtitles -> compose (IG + Douyin) ->
# verify -> captions. STOPS BEFORE PUBLISHING: IG publish needs a per-post
# user approval (egress approval card), Douyin needs the browser upload step.
#
# Usage: pipeline.sh JOB_JSON WORK_DIR
#   JOB_JSON  agent-written job (see agent_brief.md / README.md)
#   WORK_DIR  scratch + outputs for this run (subs-*.ass, final-*.mp4,
#             cover.jpg, caption-*.txt)
#
# Env:
#   AV_WORKSPACE  media root for relative paths in job.json
#                 (default ~/workspace/goals/goal-3/content-studio)
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "usage: pipeline.sh JOB_JSON WORK_DIR" >&2
  exit 1
fi
JOB="$1"; WORK="$2"
AV_ROOT="$(cd "$(dirname "$0")" && pwd)"
AV_WORKSPACE="${AV_WORKSPACE:-$HOME/workspace/goals/goal-3/content-studio}"

command -v ffmpeg >/dev/null || { echo "ERROR: ffmpeg not in PATH" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ERROR: ffprobe not in PATH" >&2; exit 1; }
[ -f "$JOB" ] || { echo "ERROR: job not found: $JOB" >&2; exit 1; }

mkdir -p "$WORK"
eval "$(python3 "$AV_ROOT/scripts/job_paths.py" --job "$JOB")"
[ -n "${MEDIA_ANIM:-}" ] || { echo "ERROR: media.anim missing in job" >&2; exit 1; }
[ -n "${MEDIA_VO_EN:-}" ] || { echo "ERROR: media.vo_en missing in job" >&2; exit 1; }
[ -n "${MEDIA_VO_ZH:-}" ] || { echo "ERROR: media.vo_zh missing in job" >&2; exit 1; }

HOOK_ARG=()
if [ -n "${MEDIA_HOOK3S:-}" ] && [ -f "${MEDIA_HOOK3S:-}" ]; then
  HOOK_ARG=(--hook "$MEDIA_HOOK3S" --hook-secs 3)
else
  echo "WARN: hook3s missing -> animation-only fallback (no digital-human hook)" >&2
fi

echo "==> [1/4] subtitles"
python3 "$AV_ROOT/scripts/make_ass.py" --job "$JOB" --out-dir "$WORK"

echo "==> [2/4] compose IG version"
python3 "$AV_ROOT/scripts/compose.py" "${HOOK_ARG[@]}" \
  --anim "$MEDIA_ANIM" --audio "$MEDIA_VO_EN" \
  --subs "$WORK/subs-ig.ass" --out "$WORK/final-ig.mp4" \
  --cover-out "$WORK/cover.jpg" --work "$WORK/tmp-ig"

echo "==> [3/4] compose Douyin version"
python3 "$AV_ROOT/scripts/compose.py" "${HOOK_ARG[@]}" \
  --anim "$MEDIA_ANIM" --audio "$MEDIA_VO_ZH" \
  --subs "$WORK/subs-dy.ass" --out "$WORK/final-dy.mp4" \
  --work "$WORK/tmp-dy"

echo "==> [4/4] verify + captions"
DUR_EN="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$MEDIA_VO_EN")"
DUR_ZH="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$MEDIA_VO_ZH")"
python3 "$AV_ROOT/scripts/verify.py" --mp4 "$WORK/final-ig.mp4" \
  --ass "$WORK/subs-ig.ass" --expected-duration "$DUR_EN"
python3 "$AV_ROOT/scripts/verify.py" --mp4 "$WORK/final-dy.mp4" \
  --ass "$WORK/subs-dy.ass" --expected-duration "$DUR_ZH"
python3 "$AV_ROOT/scripts/caps.py" --job "$JOB" --out-dir "$WORK"

echo "DONE. Outputs in $WORK:"
ls -la "$WORK" | grep -v '^d' | grep -v tmp || true
echo "Next (agent-side, needs approval): publish_ig.py, then Douyin browser upload."
