#!/usr/bin/env python3
"""Compose one final video version.

Pipeline (from content-studio cron, concat POC-verified 2026-10-12):
  1. Build a video-only track: concat hook3s.mp4 (digital-human hook) +
     looped anim.mp4 covering (audio_len - hook_secs). If --hook is empty or
     missing, the animation alone covers the full audio length (fallback).
  2. Mux the single TTS audio track with -map 1:a (never the animation's
     silent track) and burn subtitles (ass= filter), output 1080x1920 H.264.
  3. Optionally extract the IG cover frame (-ss 3).

Fails loudly: any ffmpeg error prints the stderr tail and exits 1.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys

import production as P


def run(cmd, desc):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        tail = (r.stderr or "")[-2000:]
        print(f"ERROR: {desc} failed (exit {r.returncode})\n{tail}",
              file=sys.stderr)
        sys.exit(1)
    return r


def ffprobe_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {r.stderr.strip()[-500:]}")
    return float(r.stdout.strip())


# Aspect-safe 9:16 fit (2026-10-14 fix: bare scale=1080:1920 stretched the
# digital-human hook from 832x976, making the face look vertically long).
# Scale up to FILL 1080x1920, then center-crop: proportions are preserved,
# never stretched. Face stays centered because the portrait is centered.
FIT_916 = "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920"


def ass_escape(path):
    # Escape for the ass= filter: backslash, colon, single-quote.
    return os.path.abspath(path).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")


def compose_image(args):
    """v2 mode (T2): still watercolor image + slow zoompan push-in,
    narration + self-generated BGM pad mixed underneath, subtitle burn,
    and a subtitle-free tail hold. Total duration = audio + tail.
    Filter chain is the G1-approved pilot chain (render_v2.py)."""
    for p in (args.image, args.audio, args.subs):
        if not os.path.exists(p):
            print(f"ERROR: input not found: {p}", file=sys.stderr)
            sys.exit(1)
    audio_dur = ffprobe_duration(args.audio)
    total = audio_dur + args.tail
    frames = int(total * 30)
    inputs = ["-i", args.image, "-i", args.audio]
    fc = (f"[0:v]scale=2160:3840:force_original_aspect_ratio=increase,"
          f"crop=2160:3840,"
          f"zoompan=z='1+0.08*on/{frames}':x='iw/2-(iw/zoom/2)':"
          f"y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps=30,"
          f"ass='{ass_escape(args.subs)}'[v];"
          f"[1:a]highpass=f={P.VOICE_HIGHPASS},"
          f"equalizer=f={P.VOICE_PRESENCE['freq']}:width_type=o:width={P.VOICE_PRESENCE['width']}:g={P.VOICE_PRESENCE['gain']},"
          f"volume={P.VOICE_GAIN},alimiter=limit=0.95,apad,atrim=0:{total:.2f}[va0];"
          f"[va0]asplit=2[va][sc]")
    if args.music:
        if not os.path.exists(args.music):
            print(f"ERROR: music not found: {args.music}", file=sys.stderr)
            sys.exit(1)
        inputs += ["-stream_loop", "-1", "-i", args.music]
        d = P.DUCK
        fc += (f";[2:a]atrim=0:{total:.2f},afade=t=in:st=0:d=1.5,"
               f"afade=t=out:st={max(total - 2.5, 0):.2f}:d=2.5,"
               f"lowpass=f={P.BGM_LOWPASS},volume={P.BGM_VOLUME}[bg0];"
               f"[bg0][sc]sidechaincompress=threshold={d['threshold']}:ratio={d['ratio']}:"
               f"attack={d['attack']}:release={d['release']}[bg];"
               f"[va][bg]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[a]")
    else:
        fc += ";[va]anull[a];[sc]anullsink"
    run(["ffmpeg", "-y", "-v", "error", *inputs,
         "-filter_complex", fc, "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-t", f"{total:.2f}", args.out],
        "compose image + voice + music")
    if args.cover_out:
        run(["ffmpeg", "-y", "-v", "error", "-ss", "3", "-i", args.out,
             "-frames:v", "1", "-q:v", "2", args.cover_out],
            "extract cover frame")
    print(f"OK: {args.out} ({total:.2f}s = audio {audio_dur:.2f}s + tail {args.tail:.1f}s)")


def compose_story(args):
    """Story mode (2026-11-28, user-approved): one animated scene clip
    per beat, crossfaded so each transition completes exactly on the
    next beat's start; narration on the production voice chain; warm
    cinematic music mix (stereo width + light reverb on the music
    only, sidechain duck) and a -14 LUFS loudnorm master. Total
    duration = measured audio + tail.

    2026-12-03: scene clips are NO longer looped to fill their
    segment. A 10s clip looped over a ~20s beat visibly repeated
    (pilot v1 defect). Instead each clip is time-stretched by
    setpts (ratio = segment / clip duration) when the ratio is
    >= 0.85, then trimmed to the segment; a clip already longer
    than its segment (ratio < 0.85) is simply trimmed."""
    clips = [c.strip() for c in args.clips.split(",") if c.strip()]
    for p in clips + [args.audio, args.subs, args.timings]:
        if not os.path.exists(p):
            print(f"ERROR: input not found: {p}", file=sys.stderr)
            sys.exit(1)
    with open(args.timings, encoding="utf-8") as f:
        timings = json.load(f)
    durs = timings["durations"]
    raw_pauses = timings.get("pauses")
    if isinstance(raw_pauses, list) and len(raw_pauses) == len(durs) - 1:
        gaps = [float(g) for g in raw_pauses]
    else:
        gaps = [float(timings.get("pause", P.PAUSE))] * (len(durs) - 1)
    n = len(durs)
    if len(clips) != n:
        print(f"ERROR: story mode needs one clip per beat "
              f"({len(clips)} clips vs {n} beats)", file=sys.stderr)
        sys.exit(1)
    total = sum(durs) + sum(gaps) + args.tail
    x = P.SCENE_XFADE
    # Segment i covers beat i + the pause after it (last: + tail);
    # every segment after the first is fed x extra seconds so each
    # xfade finishes exactly on the next beat's start.
    seg = []
    for i, d in enumerate(durs):
        s = d + (gaps[i] if i < n - 1 else args.tail)
        if i > 0:
            s += x
        seg.append(s)
    offsets, acc = [], 0.0
    for k in range(n - 1):
        acc += seg[k]
        offsets.append(acc - (k + 1) * x)

    inputs = []
    for c in clips:
        inputs += ["-stream_loop", "-1", "-i", c]
    inputs += ["-i", args.audio]
    fc = []
    for i in range(n):
        clip_dur = ffprobe_duration(clips[i])
        ratio = seg[i] / clip_dur if clip_dur > 0 else 1.0
        stretch = f"setpts={ratio:.4f}*PTS," if ratio >= 0.85 else ""
        fc.append(f"[{i}:v]{FIT_916},fps=30,{stretch}trim=0:{seg[i]:.3f},"
                  f"setpts=PTS-STARTPTS[c{i}]")
    prev = "c0"
    for k in range(n - 1):
        out = f"x{k + 1}"
        fc.append(f"[{prev}][c{k + 1}]xfade=transition=fade:"
                  f"duration={x}:offset={offsets[k]:.3f}[{out}]")
        prev = out
    fc.append(f"[{prev}]ass='{ass_escape(args.subs)}'[v]")
    va_idx, bg_idx = n, n + 1
    fc.append(f"[{va_idx}:a]highpass=f={P.VOICE_HIGHPASS},"
              f"equalizer=f={P.VOICE_PRESENCE['freq']}:width_type=o:"
              f"width={P.VOICE_PRESENCE['width']}:g={P.VOICE_PRESENCE['gain']},"
              f"volume={P.VOICE_GAIN},alimiter=limit=0.95,apad,"
              f"atrim=0:{total:.2f}[va0]")
    fc.append("[va0]asplit=2[va][sc]")
    if args.music:
        if not os.path.exists(args.music):
            print(f"ERROR: music not found: {args.music}", file=sys.stderr)
            sys.exit(1)
        inputs += ["-stream_loop", "-1", "-i", args.music]
        d = P.DUCK
        fc.append(f"[{bg_idx}:a]atrim=0:{total:.2f},"
                  f"afade=t=in:st=0:d=1.5,"
                  f"afade=t=out:st={max(total - 2.5, 0):.2f}:d=2.5,"
                  f"lowpass=f={P.BGM_LOWPASS},"
                  f"aformat=channel_layouts=stereo,"
                  f"extrastereo=m={P.BGM_STEREO_WIDTH},"
                  f"aecho={P.BGM_REVERB},volume={P.BGM_VOLUME}[bg0]")
        fc.append(f"[bg0][sc]sidechaincompress=threshold={d['threshold']}:"
                  f"ratio={d['ratio']}:attack={d['attack']}:"
                  f"release={d['release']}[bg]")
        fc.append(f"[va][bg]amix=inputs=2:duration=first:"
                  f"dropout_transition=0:normalize=0,"
                  f"loudnorm={P.MASTER_LOUDNORM}[a]")
    else:
        fc.append(f"[va]loudnorm={P.MASTER_LOUDNORM}[a];[sc]anullsink")
    run(["ffmpeg", "-y", "-v", "error", *inputs,
         "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-t", f"{total:.2f}", args.out],
        "compose story (scenes + voice + cinematic music)")
    print(f"OK: {args.out} ({total:.2f}s story mode, {n} scenes)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hook", default="",
                    help="hook3s.mp4 (digital-human hook); empty = fallback, animation only")
    ap.add_argument("--hook-secs", type=float, default=3.0)
    ap.add_argument("--anim", default="",
                    help="legacy mode: animation video (ignored when --image is given)")
    ap.add_argument("--image", default="",
                    help="v2 mode: still watercolor image (zoompan + music + tail)")
    ap.add_argument("--clips", default="",
                    help="story mode: comma-separated animated scene clips, one per beat")
    ap.add_argument("--timings", default="",
                    help="story mode: timings.json from synth_voice (beat alignment)")
    ap.add_argument("--music", default="",
                    help="v2 mode: BGM file mixed under the narration")
    ap.add_argument("--tail", type=float, default=0.0,
                    help="v2 mode: seconds of subtitle-free tail hold (default 0)")
    ap.add_argument("--audio", required=True, help="TTS mp3 for this version")
    ap.add_argument("--subs", required=True, help=".ass for this version")
    ap.add_argument("--out", required=True, help="final mp4 output")
    ap.add_argument("--cover-out", default="",
                    help="optional: extract IG cover jpg (-ss 3)")
    ap.add_argument("--work", default="",
                    help="temp dir for the intermediate video-only file")
    args = ap.parse_args()

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ERROR: ffmpeg/ffprobe not found in PATH", file=sys.stderr)
        sys.exit(1)
    if args.clips:
        compose_story(args)
        return
    if args.image:
        compose_image(args)
        return
    if not args.anim:
        print("ERROR: either --anim (legacy) or --image (v2) is required",
              file=sys.stderr)
        sys.exit(1)
    for p in (args.anim, args.audio, args.subs):
        if not os.path.exists(p):
            print(f"ERROR: input not found: {p}", file=sys.stderr)
            sys.exit(1)

    work = args.work or os.path.join(
        os.path.dirname(os.path.abspath(args.out)), ".compose_tmp")
    os.makedirs(work, exist_ok=True)
    novoice = os.path.join(work, "video-novoice.mp4")

    audio_dur = ffprobe_duration(args.audio)
    anim_dur = ffprobe_duration(args.anim)

    if args.hook and os.path.exists(args.hook):
        main_needed = max(audio_dur - args.hook_secs, 0.5)
        loops = max(1, math.ceil(main_needed / anim_dur))
        run(["ffmpeg", "-y", "-v", "error",
             "-i", args.hook,
             "-stream_loop", str(loops), "-i", args.anim,
             "-filter_complex",
             "[0:v]" + FIT_916 + ",fps=30[h];"
             "[1:v]" + FIT_916 + ",fps=30[m];"
             "[h][m]concat=n=2:v=1:a=0[v]",
             "-map", "[v]", "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-t", f"{audio_dur:.2f}", novoice],
            "concat hook + looped animation")
    else:
        if args.hook:
            print(f"WARN: hook not found ({args.hook}); falling back to animation-only",
                  file=sys.stderr)
        loops = max(1, math.ceil(audio_dur / anim_dur))
        run(["ffmpeg", "-y", "-v", "error",
             "-stream_loop", str(loops), "-i", args.anim,
             "-vf", FIT_916 + ",fps=30",
             "-c:v", "libx264", "-pix_fmt", "yuv420p",
             "-t", f"{audio_dur:.2f}", novoice],
            "loop animation to audio length")

    run(["ffmpeg", "-y", "-v", "error",
         "-i", novoice, "-i", args.audio,
         "-map", "0:v", "-map", "1:a",
         "-vf", f"scale=1080:1920,ass='{ass_escape(args.subs)}'",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac",
         "-t", f"{audio_dur:.2f}", args.out],
        "mux audio + burn subtitles")

    if args.cover_out:
        run(["ffmpeg", "-y", "-v", "error", "-ss", "3", "-i", args.out,
             "-frames:v", "1", "-q:v", "2", args.cover_out],
            "extract IG cover frame")

    print(f"OK: {args.out} ({audio_dur:.2f}s)")


if __name__ == "__main__":
    main()
