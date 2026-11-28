#!/usr/bin/env python3
"""Synthesize the English narration for a schema-2 job (v2 line, T2/T7).

Locked G1 behaviour (see scripts/production.py):
  - voice avocado_v2:vdc_5723 only, English only (zh is subtitle-only)
  - one TTS call per beat at an emotion-shaped speed, 0.4s pauses between
  - measure every segment; if the total audio falls outside the band,
    rescale all speeds (x1.10 faster / x0.93 slower, max 3 attempts)

Outputs:
  - the concatenated voice mp3 at the job's media.vo_en path
  - timings.json in --out-dir: {"durations": [...], "total_audio": s,
    "speeds": [...], "tone": "...", "voice": "..."}
    make_ass.py consumes the measured durations verbatim — subtitle
    timing is never estimated.
"""
import argparse
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production as P


def dur(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe failed for {path}: {r.stderr.strip()[-300:]}")
    return float(r.stdout.strip())


def synth(text, speed, path):
    r = subprocess.run([P.TTS_BIN, "speak", "--output", path,
                        "--voice", P.VOICE_ID, "--language", "en",
                        "--speed", str(speed), "--text-stdin"],
                       input=text, capture_output=True, text=True, timeout=240)
    if r.returncode != 0 or not os.path.exists(path) or os.path.getsize(path) == 0:
        print(f"ERROR: TTS failed (speed {speed}): "
              f"{(r.stdout or '')[-300:]} {(r.stderr or '')[-300:]}",
              file=sys.stderr)
        sys.exit(1)


def resolve(path, job_dir):
    return path if os.path.isabs(path) else os.path.join(job_dir, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--out-dir", required=True, help="work dir for timings.json + segments")
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    if job.get("schema") != 2:
        print("ERROR: synth_voice.py only handles schema-2 jobs", file=sys.stderr)
        sys.exit(1)
    beats = job.get("beats") or []
    if len(beats) < 1:
        print("ERROR: job has no beats", file=sys.stderr)
        sys.exit(1)
    tone = (job.get("voice") or {}).get("tone") or \
        P.EMOTION_TO_TONE.get(job.get("emotion_type", ""), "gentle")
    if tone not in P.TONES:
        print(f"ERROR: unknown voice tone {tone!r}", file=sys.stderr)
        sys.exit(1)

    job_dir = os.path.dirname(os.path.abspath(args.job))
    vo_rel = (job.get("media") or {}).get("vo_en") or f"{job.get('slug', 'video')}-vo-en.mp3"
    vo_path = resolve(vo_rel, job_dir)

    # Rhythm (2026-11-28, user): the aha lands after a breath — the gap
    # before the beat carrying core_line_en is AHA_PAUSE (1.0s) instead
    # of the standard 0.4s inter-beat pause.
    core_en = P.norm_text(job.get("core_line_en", ""))
    aha_idx = -1
    if core_en:
        for i, beat in enumerate(beats):
            if i > 0 and core_en in P.norm_text(beat.get("en", "")):
                aha_idx = i
                break
    gaps = [P.PAUSE] * max(0, len(beats) - 1)
    if aha_idx > 0:
        gaps[aha_idx - 1] = P.AHA_PAUSE
    # Absolute paths: ffmpeg's concat demuxer resolves list entries
    # relative to the list file, so relative segment paths break.
    out_dir = os.path.abspath(args.out_dir)
    seg_dir = os.path.join(out_dir, "vo-segments")
    os.makedirs(seg_dir, exist_ok=True)
    os.makedirs(out_dir, exist_ok=True)

    speeds = P.speeds_for(tone, len(beats))
    durations, total_audio = [], 0.0
    for attempt in range(3):
        durations = []
        for i, beat in enumerate(beats):
            seg = os.path.join(seg_dir, f"seg-{attempt}-{i}.mp3")
            synth(beat["en"], speeds[i], seg)
            durations.append(dur(seg))
        total_audio = sum(durations) + sum(gaps)
        print(f"attempt {attempt}: tone={tone} speeds={speeds} "
              f"audio={total_audio:.1f}s (band {P.AUDIO_MIN:.1f}-{P.AUDIO_MAX:.1f})")
        if total_audio > P.AUDIO_MAX:
            speeds = [min(150, round(s * 1.10)) for s in speeds]
            continue
        if total_audio < P.AUDIO_MIN:
            speeds = [max(40, round(s * 0.93)) for s in speeds]
            continue
        break
    else:
        print(f"ERROR: could not land audio in band after 3 attempts "
              f"(last {total_audio:.1f}s); shorten/lengthen the script, "
              f"do not retune the voice.", file=sys.stderr)
        sys.exit(1)

    # Concatenate the winning attempt's segments with per-gap silences
    # (0.4s standard; 1.0s before the aha beat).
    sil_files = {}
    for g in sorted(set(gaps)):
        sil = os.path.join(seg_dir, f"silence-{g}.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                        "-i", "anullsrc=r=44100:cl=stereo", "-t", str(g), sil],
                       check=True)
        sil_files[g] = sil
    parts = []
    for i in range(len(beats)):
        parts.append(os.path.join(seg_dir, f"seg-{attempt}-{i}.mp3"))
        if i < len(beats) - 1:
            parts.append(sil_files[gaps[i]])
    lst = os.path.join(seg_dir, "concat.list")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                    "-i", lst, "-c:a", "libmp3lame", "-q:a", "3", vo_path],
                   check=True)

    timings = {"voice": P.VOICE_ID, "tone": tone, "speeds": speeds,
               "durations": durations, "pause": P.PAUSE, "pauses": gaps,
               "total_audio": total_audio}
    with open(os.path.join(out_dir, "timings.json"), "w", encoding="utf-8") as f:
        json.dump(timings, f, ensure_ascii=False, indent=2)
    print(f"OK: {vo_path} ({total_audio:.2f}s narration, tone {tone})")


if __name__ == "__main__":
    main()
