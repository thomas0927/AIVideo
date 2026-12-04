#!/usr/bin/env bash
# AIVideo pipeline v2 (2026-11-12 refactor, REFACTOR_PLAN T7):
#   schema-2 job.json -> caps validate -> synth voice (qvd03965, English,
#   per-sentence, emotion-shaped) -> bilingual subtitles (measured
#   timings) -> compose -> verify (55-110s band) -> covers (IG + Douyin).
#   Compose is story mode when the job's media.scenes lists one animated
#   clip per beat (2026-11-28: crossfaded scenes + cinematic mix);
#   otherwise the still-image zoompan mode remains as fallback.
#   2026-12-03 《你习以为常的幸福》 mode: caps requires a fact pack next
#   to the job; narration is synthesized sentence-by-sentence inside
#   each beat; story-mode clips are time-stretched, never looped; the
#   band is 55-110s (was 25-40s). See EDITORIAL_CONSTITUTION.md.
#
# ONE finished cut, shared by Instagram and Douyin (G1 lock). Publishing
# is NOT part of this script: it stops here for user approval (G2).
#
# Usage: pipeline.sh JOB_JSON WORK_DIR
#   JOB_JSON  schema-2 job (see REFACTOR_PLAN.md section 2)
#   WORK_DIR  outputs: final.mp4, subs.ass, timings.json,
#             caption-ig.txt, caption-dy.txt, cover-ig.jpg, cover-dy.jpg
#
# Env:
#   AV_WORKSPACE  media root for relative paths in job.json
#                 (default: the job file's own directory — v2 jobs are
#                 self-contained run directories)
set -euo pipefail

if [ $# -lt 2 ]; then
  echo "usage: pipeline.sh JOB_JSON WORK_DIR" >&2
  exit 1
fi
JOB="$1"; WORK="$2"
AV_ROOT="$(cd "$(dirname "$0")" && pwd)"
JOB_DIR="$(cd "$(dirname "$JOB")" && pwd)"
AV_WORKSPACE="${AV_WORKSPACE:-$JOB_DIR}"
export AV_WORKSPACE

command -v ffmpeg >/dev/null || { echo "ERROR: ffmpeg not in PATH" >&2; exit 1; }
command -v ffprobe >/dev/null || { echo "ERROR: ffprobe not in PATH" >&2; exit 1; }
[ -f "$JOB" ] || { echo "ERROR: job not found: $JOB" >&2; exit 1; }

mkdir -p "$WORK"
eval "$(python3 "$AV_ROOT/scripts/job_paths.py" --job "$JOB")"
if [ "${SCHEMA:-}" != "2" ]; then
  echo "ERROR: pipeline v2 requires a schema-2 job (got schema ${SCHEMA:-none})." >&2
  echo "Legacy schema-1 jobs are not run by this pipeline; see REFACTOR_PLAN.md." >&2
  exit 1
fi
[ -n "${MEDIA_IMAGE:-}" ] && [ -f "$MEDIA_IMAGE" ] || { echo "ERROR: media.image missing or not found: ${MEDIA_IMAGE:-}" >&2; exit 1; }
MUSIC="${MEDIA_MUSIC:-}"
if [ -z "$MUSIC" ]; then
  MUSIC="$AV_ROOT/assets/music/gentle-pad-01.wav"
  echo "NOTE: job names no music; using library default $MUSIC"
fi
[ -f "$MUSIC" ] || { echo "ERROR: music file not found: $MUSIC" >&2; exit 1; }

echo "==> [1/5] validate job + write captions"
python3 "$AV_ROOT/scripts/caps.py" --job "$JOB" --out-dir "$WORK"

echo "==> [2/5] synthesize narration (qvd03965, English, per-sentence)"
python3 "$AV_ROOT/scripts/synth_voice.py" --job "$JOB" --out-dir "$WORK"
VO="$MEDIA_VO_EN"
[ -f "$VO" ] || { echo "ERROR: narration not produced at $VO" >&2; exit 1; }

echo "==> [3/5] bilingual subtitles from measured timings"
python3 "$AV_ROOT/scripts/make_ass.py" --job "$JOB" \
  --timings "$WORK/timings.json" --out-dir "$WORK"

echo "==> [4/5] compose"
if [ -n "${MEDIA_SCENES:-}" ]; then
  echo "    story mode: animated scenes + cinematic mix + 1.5s tail"
  python3 "$AV_ROOT/scripts/compose.py" --clips "$MEDIA_SCENES" \
    --timings "$WORK/timings.json" \
    --audio "$VO" --music "$MUSIC" --tail 1.5 \
    --subs "$WORK/subs.ass" --out "$WORK/final.mp4" --work "$WORK/tmp-compose"
else
  echo "    still-image mode: image + zoompan + BGM + 1.5s tail"
  python3 "$AV_ROOT/scripts/compose.py" --image "$MEDIA_IMAGE" \
    --audio "$VO" --music "$MUSIC" --tail 1.5 \
    --subs "$WORK/subs.ass" --out "$WORK/final.mp4" --work "$WORK/tmp-compose"
fi

echo "==> [5/5] verify + covers"
VO_DUR="$(ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "$VO")"
EXPECTED="$(python3 -c "print(f'{$VO_DUR + 1.5:.2f}')")"
python3 "$AV_ROOT/scripts/verify.py" --mp4 "$WORK/final.mp4" \
  --ass "$WORK/subs.ass" --expected-duration "$EXPECTED" \
  --band-min 55 --band-max 110 --image "$MEDIA_IMAGE"
python3 "$AV_ROOT/scripts/make_cover.py" --job "$JOB" --lang en --out "$WORK/cover-ig.jpg"
python3 "$AV_ROOT/scripts/make_cover.py" --job "$JOB" --lang zh --out "$WORK/cover-dy.jpg"

echo "DONE. Outputs in $WORK:"
ls -la "$WORK" | grep -v '^d' | grep -v tmp || true
echo "STOP: not published. Awaiting user G2 review / per-post approval."
