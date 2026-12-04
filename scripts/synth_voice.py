#!/usr/bin/env python3
"""Synthesize the English narration for a schema-2 job (v2 line, T2/T7).

Locked G1 behaviour (see scripts/production.py):
  - voice P.VOICE_ID only, English only (zh is subtitle-only)
  - one beat at an emotion-shaped speed, 0.4s pauses between beats
    (1.0s before the aha beat)
  - measure every segment; if the total audio falls outside the band,
    rescale all speeds (x1.10 faster / x0.93 slower, max 3 attempts)

2026-12-03 (《你习以为常的幸福》 mode): synthesis is per SENTENCE
inside each beat. A single TTS call for a multi-sentence beat left
0.5-0.7s of dead air between its sentences (pilot v1 defect); now each
sentence is synthesized separately at the beat's speed, its head/tail
silence is trimmed (gate -45 dB, 20 ms guard kept), and sentences are
joined with P.SENTENCE_GAP (0.22s) of silence. Beat durations in
timings.json are the assembled per-beat durations, so the timings
schema is unchanged.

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
import re
import shutil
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


# --- per-sentence synthesis inside a beat (2026-12-03) -----------------

_ABBREV = ["Mr.", "Mrs.", "Ms.", "Dr.", "St.", "Prof.", "Jr.", "Sr.",
           "vs.", "e.g.", "i.e.", "U.S.", "U.K.", "a.m.", "p.m.", "No."]
_DOT_DEC = "\x00"   # placeholder for a decimal point (80.6)
_DOT_ABB = "\x01"   # placeholder for an abbreviation period (Mr.)


def split_sentences(text):
    """Split a beat's English text into sentences. Decimal points
    (80.6) and common abbreviations (Mr., e.g., U.S.) are protected so
    they never trigger a false split. A segment still longer than 18
    words is split further at an em dash or semicolon when present."""
    t = " ".join((text or "").split())
    if not t:
        return []
    t = re.sub(r"(\d)\.(\d)", r"\1" + _DOT_DEC + r"\2", t)
    for ab in _ABBREV:
        t = re.sub(re.escape(ab), ab.replace(".", _DOT_ABB), t,
                   flags=re.IGNORECASE)
    parts = re.split(r"(?<=[.!?])\s+|(?<=[.!?][\"”’])\s+", t)
    out = []
    for p in parts:
        p = p.replace(_DOT_DEC, ".").replace(_DOT_ABB, ".").strip()
        if p:
            out.extend(_split_long(p))
    return out


def _split_long(seg):
    if len(seg.split()) <= 18:
        return [seg]
    for sep, tail_mark in ((" — ", " —"), ("; ", ";")):
        if sep in seg:
            head, _, tail = seg.partition(sep)
            return _split_long(head + tail_mark) + _split_long(tail.strip())
    return [seg]


def _silence_spans(path):
    r = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-af",
                        "silencedetect=noise=-45dB:d=0.02",
                        "-f", "null", "-"],
                       capture_output=True, text=True)
    spans, start = [], None
    for line in r.stderr.splitlines():
        m = re.search(r"silence_start: ([\d.]+)", line)
        if m:
            start = float(m.group(1))
        m = re.search(r"silence_end: ([\d.]+)", line)
        if m and start is not None:
            spans.append((start, float(m.group(1))))
            start = None
    return spans


def trim_edges(src, dst):
    """Trim head/tail silence below -45 dB, keeping a 20 ms guard of
    silence at each edge (the pilot v2 recipe). Falls back to a plain
    copy when nothing needs trimming."""
    total = dur(src)
    spans = _silence_spans(src)
    start, end = 0.0, total
    if spans and spans[0][0] <= 0.05:
        start = max(0.0, spans[0][1] - 0.02)
    if spans and spans[-1][1] >= total - 0.05:
        end = min(total, spans[-1][0] + 0.02)
    if end - start < 0.05 or (start == 0.0 and end == total):
        shutil.copyfile(src, dst)
        return
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src,
                    "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
                    "-c:a", "libmp3lame", "-q:a", "3", dst], check=True)


def _silence_file(seconds, seg_dir, cache):
    if seconds not in cache:
        sil = os.path.join(seg_dir, f"silence-{seconds}.mp3")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                        "-i", "anullsrc=r=44100:cl=stereo",
                        "-t", str(seconds), sil], check=True)
        cache[seconds] = sil
    return cache[seconds]


def _concat(parts, out_path, seg_dir):
    lst = os.path.join(seg_dir, f"concat-{os.path.basename(out_path)}.list")
    with open(lst, "w") as f:
        for p in parts:
            f.write(f"file '{p}'\n")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat",
                    "-safe", "0", "-i", lst, "-c:a", "libmp3lame",
                    "-q:a", "3", out_path], check=True)


def synth_beat(text, speed, beat_path, seg_dir, tag, sil_cache):
    """Synthesize one beat sentence-by-sentence and assemble it with
    SENTENCE_GAP silences. Returns the assembled beat duration."""
    sents = split_sentences(text)
    if not sents:
        print(f"ERROR: beat {tag} produced no sentences", file=sys.stderr)
        sys.exit(1)
    trimmed = []
    for j, s in enumerate(sents):
        raw = os.path.join(seg_dir, f"{tag}-s{j}-raw.mp3")
        clean = os.path.join(seg_dir, f"{tag}-s{j}.mp3")
        synth(s, speed, raw)
        trim_edges(raw, clean)
        trimmed.append(clean)
    if len(trimmed) == 1:
        parts = trimmed
    else:
        gap = _silence_file(P.SENTENCE_GAP, seg_dir, sil_cache)
        parts = []
        for j, p in enumerate(trimmed):
            if j:
                parts.append(gap)
            parts.append(p)
    _concat(parts, beat_path, seg_dir)
    return dur(beat_path)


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
    sil_cache = {}
    durations, total_audio = [], 0.0
    for attempt in range(3):
        durations = []
        for i, beat in enumerate(beats):
            seg = os.path.join(seg_dir, f"seg-{attempt}-{i}.mp3")
            d = synth_beat(beat["en"], speeds[i], seg, seg_dir,
                           f"seg-{attempt}-{i}", sil_cache)
            durations.append(d)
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

    # Concatenate the winning attempt's beat files with per-gap
    # silences (0.4s standard; 1.0s before the aha beat).
    parts = []
    for i in range(len(beats)):
        parts.append(os.path.join(seg_dir, f"seg-{attempt}-{i}.mp3"))
        if i < len(beats) - 1:
            parts.append(_silence_file(gaps[i], seg_dir, sil_cache))
    _concat(parts, vo_path, seg_dir)

    timings = {"voice": P.VOICE_ID, "tone": tone, "speeds": speeds,
               "durations": durations, "pause": P.PAUSE, "pauses": gaps,
               "total_audio": total_audio}
    with open(os.path.join(out_dir, "timings.json"), "w", encoding="utf-8") as f:
        json.dump(timings, f, ensure_ascii=False, indent=2)
    print(f"OK: {vo_path} ({total_audio:.2f}s narration, tone {tone})")


if __name__ == "__main__":
    main()
