#!/usr/bin/env python3
"""Generate the bilingual .ass for a schema-2 job (v2 line, T3).

One subtitle file for the single shared cut (G1 lock): English main line
(serif 74) + Chinese sub line (serif 46), positioned in the upper
whitespace area like the approved pilots. Timing comes from timings.json
(measured per-sentence TTS durations from synth_voice.py) — never from
text-length estimates.

CRITICAL FORMAT RULE (pilot bug, 2026-11-12): every Dialogue line must
carry an EMPTY Effect field before Text, i.e. "...,MarginV,,Text" with
TWO commas after the MarginV value. libass/ffmpeg field parsing eats the
text up to the first comma of Text itself when the Effect field is
missing — the first chunk of every sub line silently vanished that way.
The self-check at the end re-parses the generated file and fails loudly
if any beat's main or sub text is not fully present.
"""
import argparse
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production as P

ASS_TEMPLATE = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Main,Noto Serif CJK SC,74,&H003A342C,&H000019FF,&H99FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,1,2,1,8,60,60,235,1
Style: Sub,Noto Serif CJK SC,46,&H006A6058,&H000019FF,&H99FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,2,1,8,60,60,395,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{events}
"""


# Karaoke follow-read highlighting (user-approved 2026-11-26, live from
# 2026-11-27): the English main line is emitted as one Dialogue event per
# word-step. Words already read render in the normal dark tone, the word
# being read is warm amber and enlarged, upcoming words are light warm
# gray. Word timings are allocated inside each beat's MEASURED duration
# proportional to word length (narration is slow and even; this tracks
# well). The Chinese sub line stays one static event per beat.
KARAOKE_READ = r"{\c&H2C343A&}"
KARAOKE_CUR = r"{\c&H0953B4&\fs88}"
KARAOKE_TODO = r"{\c&HA79C92&}"
KARAOKE_RESET = r"{\c&H2C343A&\fs74}"


def karaoke_events(beat_en, t0, d):
    """One Main event per word-step for a single beat starting at t0."""
    wrapped, _ = P.wrap_en(beat_en, 38)
    lines = [ln.split(" ") for ln in wrapped.split(r"\N")]
    flat = [w for ln in lines for w in ln]
    weights = [len(w) + 1 for w in flat]
    total = sum(weights)
    starts, acc = [], 0.0
    for wgt in weights:
        starts.append(t0 + d * acc / total)
        acc += wgt
    ends = starts[1:] + [t0 + d]
    out = []
    for k in range(len(flat)):
        idx = 0
        rendered = []
        for ln in lines:
            parts = []
            for w in ln:
                if idx < k:
                    parts.append(KARAOKE_READ + w + KARAOKE_RESET)
                elif idx == k:
                    parts.append(KARAOKE_CUR + w + KARAOKE_RESET)
                else:
                    parts.append(KARAOKE_TODO + w + KARAOKE_RESET)
                idx += 1
            rendered.append(" ".join(parts))
        text = r"\N".join(rendered)
        # NOTE the ",," before Text: empty Effect field — see module docstring.
        out.append(f"Dialogue: 0,{P.ass_time(starts[k])},{P.ass_time(ends[k])},"
                   f"Main,,0,0,{P.MAIN_MARGINV},,{text}")
    return out


def build_events(beats, durations, pause):
    events, expected = [], []   # expected: (beat_idx, 'main'|'sub', normalized text)
    t = 0.0
    for i, (beat, d) in enumerate(zip(beats, durations)):
        _, main_lines = P.wrap_en(beat["en"], 38)
        sub, _ = P.wrap_zh(beat["zh"], 14)
        sub_mv = P.MAIN_MARGINV + main_lines * (P.MAIN_FS + 16) + 18
        start, end = P.ass_time(t), P.ass_time(t + d)
        events.extend(karaoke_events(beat["en"], t, d))
        # NOTE the ",," before Text: empty Effect field — see module docstring.
        events.append(f"Dialogue: 0,{start},{end},Sub,,0,0,{sub_mv},,{sub}")
        expected.append((i, "main", P.norm_text(beat["en"])))
        expected.append((i, "sub", P.norm_text(beat["zh"])))
        t += d + pause
    return events, expected


def self_check(ass_text, expected):
    """Re-parse Dialogue lines the way a field-based parser would and
    confirm every beat's full text survived. Catches the missing-Effect
    bug and any accidental truncation."""
    dialogues = []
    for line in ass_text.splitlines():
        if not line.startswith("Dialogue:"):
            continue
        # ASS Dialogue has 10 fields; Text is everything after the 9th comma.
        parts = line[len("Dialogue:"):].split(",", 9)
        if len(parts) < 10:
            raise ValueError(f"Dialogue line has {len(parts)} fields (<10): {line[:80]}")
        style = parts[3].strip()
        text = re.sub(r"\{[^}]*\}", "", parts[9]).replace(r"\N", "")
        dialogues.append((style, P.norm_text(text)))
    mains = [t for s, t in dialogues if s == "Main"]
    subs = [t for s, t in dialogues if s == "Sub"]
    # Karaoke: each beat yields many Main events, and EVERY one of them must
    # strip (tags removed) to that beat's full text — a truncated event
    # (the missing-Effect bug) fails this equality. Compress consecutive
    # duplicates and require the beat sequence to match exactly.
    beat_mains = []
    for t in mains:
        if not beat_mains or beat_mains[-1] != t:
            beat_mains.append(t)
    for idx, kind, want in expected:
        if kind == "sub":
            if idx >= len(subs) or subs[idx] != want:
                got = subs[idx] if idx < len(subs) else "<missing>"
                raise ValueError(
                    f"subtitle self-check FAILED on beat {idx} (sub):\n"
                    f"  expected: {want}\n  parsed:   {got}")
        else:
            if idx >= len(beat_mains) or beat_mains[idx] != want:
                got = beat_mains[idx] if idx < len(beat_mains) else "<missing>"
                raise ValueError(
                    f"subtitle self-check FAILED on beat {idx} (main):\n"
                    f"  expected: {want}\n  parsed:   {got}")
    return len(mains), len(subs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--timings", required=True, help="timings.json from synth_voice.py")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--out-name", default="subs.ass")
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    if job.get("schema") != 2:
        print("ERROR: make_ass.py (v2) only handles schema-2 jobs", file=sys.stderr)
        sys.exit(1)
    with open(args.timings, encoding="utf-8") as f:
        timings = json.load(f)
    beats = job.get("beats") or []
    durations = timings.get("durations") or []
    if len(beats) != len(durations):
        print(f"ERROR: beats ({len(beats)}) != timed segments ({len(durations)}); "
              f"run synth_voice.py first.", file=sys.stderr)
        sys.exit(1)

    events, expected = build_events(beats, durations, float(timings.get("pause", P.PAUSE)))
    ass_text = ASS_TEMPLATE.format(events="\n".join(events))
    try:
        n_main, n_sub = self_check(ass_text, expected)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(1)

    os.makedirs(args.out_dir, exist_ok=True)
    out = os.path.join(args.out_dir, args.out_name)
    with open(out, "w", encoding="utf-8") as f:
        f.write(ass_text)
    print(f"Wrote {out} ({n_main} main + {n_sub} sub events, "
          f"self-check PASS, audio {timings.get('total_audio', 0):.2f}s)")


if __name__ == "__main__":
    main()
