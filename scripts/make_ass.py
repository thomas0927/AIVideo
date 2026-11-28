#!/usr/bin/env python3
"""Generate the bilingual .ass for a schema-2 job (v2 line, T3).

One subtitle file for the single shared cut (G1 lock): interleaved
bilingual blocks — English and Chinese lines alternating row by row
(both serif 52), sentence by sentence — both languages with karaoke
follow-read highlighting advancing together,
positioned in the upper whitespace area like the approved pilots.
Timing comes from timings.json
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
Style: Main,Noto Serif CJK SC,52,&H003A342C,&H000019FF,&H99FFFFFF,&H00FFFFFF,1,0,0,0,100,100,0,0,1,2,1,8,60,60,235,1
Style: Sub,Noto Serif CJK SC,46,&H006A6058,&H000019FF,&H99FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,1,2,1,8,60,60,395,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
{events}
"""


# Paired bilingual karaoke (EN karaoke user-approved 2026-11-26; paired
# layout user-requested 2026-11-27, refined twice same day): each beat
# is ONE block of LINE-INTERLEAVED bilingual lines — English line 1,
# Chinese line 1, English line 2, Chinese line 2, ... sentence by
# sentence — like movie bilingual subtitles, emitted as one Dialogue
# event per word-step. Both languages share one font size (52, shrunk
# from the old EN 74 / ZH 46 split, per user spec). In
# BOTH languages the already-read part renders dark, the part being
# read is warm amber and enlarged, the upcoming part is light warm
# gray. English word timings are allocated inside each beat's MEASURED
# duration proportional to word length; Chinese characters are mapped
# onto the same word steps by cumulative word-length fraction, so a
# Chinese character lights up together with the English word being
# spoken at that fraction of the sentence. Chinese is split into
# per-sentence chunks aligned to the English sentences by word-count
# proportion, with split points snapped to nearby Chinese punctuation.
KARAOKE_READ = r"{\c&H2C343A&}"
KARAOKE_CUR = r"{\c&H0953B4&\fs62}"
KARAOKE_TODO = r"{\c&HA79C92&}"
KARAOKE_RESET = r"{\c&H2C343A&\fs52}"
ZH_READ = r"{\c&H3E342C&}"
ZH_CUR = r"{\c&H0953B4&\fs62}"
ZH_TODO = r"{\c&HA79C92&}"
ZH_RESET = r"{\c&H3E342C&\fs52}"
ZH_START = r"{\fs52}"


def _zh_word_map(zh_chars, weights):
    """Assign each Chinese character to the English word-step whose
    cumulative length-fraction span contains the character's center."""
    total = float(sum(weights))
    spans, acc = [], 0.0
    for wgt in weights:
        spans.append((acc, acc + wgt))
        acc += wgt
    n = len(zh_chars)
    out = []
    for j in range(n):
        f = (j + 0.5) / n * total
        k = len(spans) - 1
        for i, (s, e) in enumerate(spans):
            if s <= f < e:
                k = i
                break
        out.append(k)
    return out


def _render_zh_lines(zh_lines, zh_word, j0, k):
    """Render Chinese lines for word-step k; zh_word is the global
    char->word-step map and j0 the global index of the first char.
    Returns (list_of_rendered_lines, next_global_index)."""
    rendered = []
    j = j0
    for ln in zh_lines:
        runs, cur_state, buf = [], None, ""
        for ch in ln:
            state = 0 if zh_word[j] < k else (1 if zh_word[j] == k else 2)
            j += 1
            if state != cur_state:
                if buf:
                    runs.append((cur_state, buf))
                cur_state, buf = state, ch
            else:
                buf += ch
        if buf:
            runs.append((cur_state, buf))
        tags = (ZH_READ, ZH_CUR, ZH_TODO)
        rendered.append("".join(tags[s] + txt + ZH_RESET for s, txt in runs))
    return rendered, j


def _wrap_en_strict(s, n=44):
    """Greedy word wrap with NO overflow tolerance. production.wrap_en
    allows lines up to n+8 chars, which at fs52 plus one enlarged
    current word exceeds the render width — libass then re-wraps the
    line itself and breaks the EN/ZH row alternation. Strict lines
    (<=44 chars) always fit. Returns (text with \\N breaks, line count)."""
    words = s.split()
    lines, cur = [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = cur + " " + w if cur else w
    if cur:
        lines.append(cur)
    return r"\N".join(lines), max(1, len(lines))


def split_en_sentences(en):
    """Split English text into sentences on . ! ? boundaries."""
    parts = re.split(r"(?<=[.!?])\s+", en.strip())
    return [p for p in parts if p]


_ZH_BOUNDARY = "。！？；，、"


def _snap_zh(zh, target, lo, hi):
    """Snap a split position to the nearest Chinese punctuation
    boundary within [lo, hi]; fall back to the raw target."""
    best = None
    radius = max(3, len(zh) // 8)
    for p in range(max(lo, target - radius), min(hi, target + radius) + 1):
        if p >= 1 and (zh[p - 1] in _ZH_BOUNDARY or zh[max(0, p - 2):p] == "——"):
            if best is None or abs(p - target) < abs(best - target):
                best = p
    return best if best is not None else target


def split_zh_aligned(zh, en_sents):
    """Split the Chinese text into one chunk per English sentence,
    proportional to per-sentence word counts, snapped to punctuation."""
    if len(en_sents) <= 1:
        return [zh]
    counts = [len(s.split()) for s in en_sents]
    total_words = sum(counts)
    n = len(zh)
    bounds, cum, prev = [], 0, 0
    for c in counts[:-1]:
        cum += c
        target = round(n * cum / total_words)
        p = _snap_zh(zh, target, prev + 1, n - (len(counts) - len(bounds) - 1))
        bounds.append(p)
        prev = p
    chunks, prev = [], 0
    for p in bounds:
        chunks.append(zh[prev:p])
        prev = p
    chunks.append(zh[prev:])
    return chunks


def paired_events(beat, t0, d):
    """Interleaved EN/ZH sentence-pair events, one per word-step.
    Returns (events, expected_normalized_text)."""
    en_sents = split_en_sentences(beat["en"])
    zh_chunks = split_zh_aligned(beat["zh"], en_sents)
    # Global word list in sentence order.
    sent_words = [s.split() for s in en_sents]
    flat = [w for ws in sent_words for w in ws]
    weights = [len(w) + 1 for w in flat]
    total = sum(weights)
    starts, acc = [], 0.0
    for wgt in weights:
        starts.append(t0 + d * acc / total)
        acc += wgt
    ends = starts[1:] + [t0 + d]
    # Per-sentence wrapped EN lines (as global word-index lists) and
    # wrapped ZH lines; Chinese chars map globally onto word steps.
    zh_all = [ch for c in zh_chunks for ch in c]
    zh_word = _zh_word_map(zh_all, weights)
    sent_en_lines, sent_zh_lines = [], []
    for s in en_sents:
        wrapped, _ = _wrap_en_strict(s, 44)
        sent_en_lines.append([ln.split(" ") for ln in wrapped.split(r"\N")])
    for c in zh_chunks:
        wrapped, _ = P.wrap_zh(c, 17)
        sent_zh_lines.append(wrapped.split(r"\N"))
    # Expected stripped text, in the exact line-interleaved render order.
    exp_parts = []
    for si in range(len(en_sents)):
        en_l, zh_l = sent_en_lines[si], sent_zh_lines[si]
        for li in range(max(len(en_l), len(zh_l))):
            if li < len(en_l):
                exp_parts.append(P.norm_text(" ".join(en_l[li])))
            if li < len(zh_l):
                exp_parts.append(P.norm_text(zh_l[li]))
    expected = "".join(exp_parts)
    out = []
    for k in range(len(flat)):
        lines_out = []
        w_idx, c_idx = 0, 0
        for si in range(len(en_sents)):
            en_rendered = []
            for ln in sent_en_lines[si]:
                parts = []
                for w in ln:
                    if w_idx < k:
                        parts.append(KARAOKE_READ + w + KARAOKE_RESET)
                    elif w_idx == k:
                        parts.append(KARAOKE_CUR + w + KARAOKE_RESET)
                    else:
                        parts.append(KARAOKE_TODO + w + KARAOKE_RESET)
                    w_idx += 1
                en_rendered.append(" ".join(parts))
            zh_rendered, c_idx = _render_zh_lines(
                sent_zh_lines[si], zh_word, c_idx, k)
            # Line-level interleave (user spec 2026-11-27): EN line 1,
            # ZH line 1, EN line 2, ZH line 2, ... — never a stack of
            # English lines followed by a stack of Chinese lines.
            for li in range(max(len(en_rendered), len(zh_rendered))):
                if li < len(en_rendered):
                    lines_out.append(en_rendered[li])
                if li < len(zh_rendered):
                    lines_out.append(ZH_START + zh_rendered[li]
                                     if li == 0 else zh_rendered[li])
        text = r"\N".join(lines_out)
        # NOTE the ",," before Text: empty Effect field — see module docstring.
        out.append(f"Dialogue: 0,{P.ass_time(starts[k])},{P.ass_time(ends[k])},"
                   f"Main,,0,0,{P.MAIN_MARGINV},,{text}")
    return out, expected


def build_events(beats, durations, pause):
    events, expected = [], []   # expected: (beat_idx, normalized interleaved text)
    t = 0.0
    for i, (beat, d) in enumerate(zip(beats, durations)):
        ev, exp = paired_events(beat, t, d)
        events.extend(ev)
        expected.append((i, exp))
        if isinstance(pause, (list, tuple)):
            gap = pause[i] if i < len(pause) else 0.0
        else:
            gap = pause
        t += d + gap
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
    # Paired karaoke: each beat yields many Main events, and EVERY one of
    # them must strip (tags removed) to that beat's full EN+ZH text — a
    # truncated event (the missing-Effect bug) fails this equality.
    # Compress consecutive duplicates and require the beat sequence to
    # match exactly.
    beat_mains = []
    for t in mains:
        if not beat_mains or beat_mains[-1] != t:
            beat_mains.append(t)
    for idx, want in expected:
        if idx >= len(beat_mains) or beat_mains[idx] != want:
            got = beat_mains[idx] if idx < len(beat_mains) else "<missing>"
            raise ValueError(
                f"subtitle self-check FAILED on beat {idx} (paired):\n"
                f"  expected: {want}\n  parsed:   {got}")
    return len(mains), 0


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

    events, expected = build_events(beats, durations,
                                    timings.get("pauses") or float(timings.get("pause", P.PAUSE)))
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
