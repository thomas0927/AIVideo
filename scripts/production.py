#!/usr/bin/env python3
"""Shared production constants + text helpers for the v2 (2026-11-12) line.

LOCKED at gate G1 by the user on 2026-11-12 — do not retune casually:
  - one voice for everything: avocado_v2:qvd_03965, English narration only,
    a single cut shared by Instagram + Douyin (no Chinese-narrated version)
  - bilingual burned subtitles: English main (serif 74), Chinese sub (46),
    timed to the MEASURED per-sentence TTS durations (never estimates)
  - per-sentence synthesis with emotion-shaped speeds + 0.4s pauses;
    auto-adjust so the finished video lands in the duration band incl.
    a 1.5s silent tail with no subtitles
  - self-generated BGM pad under the voice (assets/music/)

2026-12-03 — 《你习以为常的幸福》新模式 (user-approved after pilot
work/pilot-2026-12-03-happiness v1 -> v2 review). The G1 locks above
(voice identity, subtitle spec, single shared cut) are UNCHANGED; what
changed, on user decision:
  - duration band widened 25-40s -> 55-110s (fact-driven pieces carry a
    quote, historical + current data and a life mapping; they do not
    fit the old blessing-length band)
  - narration is synthesized sentence-by-sentence INSIDE each beat
    (SENTENCE_GAP of silence between sentences): a single TTS call for
    a multi-sentence beat left 0.5-0.7s of dead air between sentences
  - story-mode scene clips are time-stretched to their segment length
    in compose.py instead of looping (a 10s clip looped over a ~20s
    beat visibly repeated)
  - music is a per-day theme track (scripts/make_theme_music.py,
    tone-matched), no longer the same library pad every day
"""
import re

VOICE_ID = "avocado_v2:qvd_03965"
TTS_BIN = "/opt/hatch/bin/tts"
FPS = 30
PAUSE = 0.4          # seconds of silence between beats
SENTENCE_GAP = 0.22  # seconds of silence between sentences INSIDE a beat
                     # (2026-12-03: per-sentence synthesis; a whole-beat
                     # TTS call left 0.5-0.7s dead air between sentences)
TAIL = 1.5           # seconds of subtitle-free visual hold at the end
TOTAL_MIN, TOTAL_MAX = 55.0, 110.0   # finished-video duration band (seconds)
# (was 25.0-40.0 until 2026-12-03; widened by the user for the
# 《你习以为常的幸福》 fact-driven mode — see docstring above)
AUDIO_MIN, AUDIO_MAX = TOTAL_MIN - TAIL, TOTAL_MAX - TAIL

VOICE_GAIN = 4.5     # narration boost (~+13 dB) over raw TTS (2026-11-12 G2: voice must clearly dominate)
BGM_VOLUME = 0.55    # BGM level in gaps/tail; under speech it is ducked, not lowered globally
# amix must run with normalize=0, otherwise it silently halves both tracks.
# Masking is spectral, not just loudness: the pad's harmonics sit in the speech
# band and the pad is continuous, so the BGM is sidechain-ducked under speech.
DUCK = {"threshold": 0.015, "ratio": 12, "attack": 20, "release": 400}
# Clarity on small speakers: a low male voice loses its fundamental on phone
# speakers, so presence EQ carries intelligibility; the BGM is low-passed out
# of the presence band (level unchanged) so it stops competing there.
VOICE_HIGHPASS = 80
VOICE_PRESENCE = {"freq": 2800, "gain": 5, "width": 1}   # equalizer, octaves
BGM_LOWPASS = 1200
AHA_PAUSE = 1.0      # silence before the core-line (aha) beat, so the
                     # reversal lands after a breath (user, 2026-11-28)

# Story mode (2026-11-28, user-approved after the osmanthus-tea demo):
# per-beat animated scenes crossfaded on the beat timeline + cinematic
# master. The music gets stereo width and a light space reverb (the
# voice stays dry); the finished mix is loudness-mastered to -14 LUFS.
SCENE_XFADE = 0.6              # seconds of crossfade between scene clips
BGM_STEREO_WIDTH = 2.0         # extrastereo m applied to the mono pad
BGM_REVERB = "0.8:0.55:55:0.15"  # aecho gains:delay ms:mix (music only)
MASTER_LOUDNORM = "I=-14:TP=-1.5:LRA=11"

FONT = "Noto Serif CJK SC"
MAIN_FS = 74         # English main subtitle
SUB_FS = 46          # Chinese sub subtitle
MAIN_MARGINV = 235   # subtitle block top offset (upper whitespace area)
MAIN_COLOR = "&H003A342C"
SUB_COLOR = "&H006A6058"

# Emotion tone -> (base speed, per-beat relative pattern).
# Bases recalibrated 2026-11-26 for qvd_03965 (user pick, Tony Robbins
# direction): it reads the 68-word standard sample at speed 95 in 27.9s,
# matching the previous voice at ~88, so bases = old bases +7/+8 to hold
# the same delivered pace. Voice itself is a locked parameter (G1).
# Pattern is resampled linearly when the beat count differs from 5.
TONES = {
    "gentle":  {"base": 94, "pattern": [1.00, 0.93, 1.05, 0.97, 0.95]},  # 关怀: steady, dip on the heavy line, soft close
    "taste":   {"base": 96, "pattern": [1.00, 0.95, 1.03, 1.00, 0.97]},  # 品味: light, relaxed
    "inspire": {"base": 97, "pattern": [0.97, 0.93, 1.02, 1.07, 1.10]},  # 激励: rising energy
    "quiet":   {"base": 86, "pattern": [1.00, 0.95, 0.97, 0.94, 0.92]},  # 安静/哲理: slowest, settling
}

# Constitution emotion_type (five registers) -> tone key.
EMOTION_TO_TONE = {
    "关怀与祝福": "gentle",
    "生活品味": "taste",
    "激励与勇气": "inspire",
    "人生哲理": "quiet",
    "感悟与遗憾": "quiet",
}

CATEGORIES = ["珍惜生活", "爱与关系", "勇气与成长", "内心与智慧",
              "品味与健康", "工作与人生", "自然与世界"]

# Dual-mode rotation (2026-12-11, user approved): happiness
# (《你习以为常的幸福》 fact-contrast structure) alternates daily with
# person (hero's-journey structure). job.mode defaults to "happiness"
# so every pre-existing job stays valid unchanged.
MODES = ["happiness", "person"]

# Person-mode beat roles in canonical story order. A beat's `role`
# field is one role string or a list of them (the closing beat often
# carries both "help" and "core"). caps.py requires every role except
# "hook" to appear, in this order, with the regret line inside a
# "regret" beat and the core line inside a "core" beat.
PERSON_BEAT_ROLES = ["hook", "ordinary", "fall", "regret",
                     "transform", "help", "core"]
PERSON_REQUIRED_ROLES = ["ordinary", "fall", "regret",
                         "transform", "help", "core"]


def speeds_for(tone, n_beats):
    """Per-beat TTS speeds for a tone, pattern resampled to n_beats."""
    spec = TONES[tone]
    pat = spec["pattern"]
    if n_beats == len(pat):
        rel = pat
    elif n_beats == 1:
        rel = [pat[len(pat) // 2]]
    else:
        rel = []
        for i in range(n_beats):
            x = i * (len(pat) - 1) / (n_beats - 1)
            lo = int(x)
            hi = min(lo + 1, len(pat) - 1)
            rel.append(pat[lo] + (pat[hi] - pat[lo]) * (x - lo))
    return [max(40, min(150, round(spec["base"] * r))) for r in rel]


NO_LINE_START = "，。、；：！？）】〕〉》」』％·"
NO_LINE_END = "（【〔〈《「『"


def kinsoku_fix(lines):
    """Enforce CJK line-break rules (禁则) on already-wrapped lines:
    a line never starts with closing punctuation, never ends with
    opening punctuation, and never consists of punctuation alone.
    (2026-11-14: the old hard split stranded a lone '。' on its own
    line in the rainy-Saturday sub — user flagged it, hence this pass.)"""
    out = []
    for line in lines:
        while line and line[0] in NO_LINE_START and out:
            out[-1] += line[0]
            line = line[1:]
        if line:
            out.append(line)
    for i in range(len(out) - 1):
        while out[i] and out[i][-1] in NO_LINE_END:
            out[i + 1] = out[i][-1] + out[i + 1]
            out[i] = out[i][:-1]
    return [l for l in out if l]


def wrap_zh(s, n=14):
    """Wrap a Chinese sentence at clause punctuation, <=n chars per line.
    Returns (text with \\N breaks, line count)."""
    clauses = re.findall(r"[^，。、；：！？]+[，。、；：！？]?", s)
    lines, cur = [], ""
    for c in clauses:
        while len(c) > n:
            if cur:
                lines.append(cur)
                cur = ""
            cut = n
            # Never strand closing punctuation at the start of the
            # remainder — let the line overflow to keep it attached.
            while cut < len(c) and c[cut] in NO_LINE_START:
                cut += 1
            lines.append(c[:cut])
            c = c[cut:]
        if len(cur) + len(c) <= n:
            cur += c
        else:
            lines.append(cur)
            cur = c
    if cur:
        lines.append(cur)
    lines = kinsoku_fix(lines)
    return r"\N".join(lines), max(1, len(lines))


def wrap_en(s, n=38):
    """Wrap an English sentence at spaces, ~<=n chars per line.
    Returns (text with \\N breaks, line count)."""
    if len(s) <= n:
        return s, 1
    cut = s.rfind(" ", 0, n + 8)
    if cut <= 10:
        return s, 1
    rest, cnt = wrap_en(s[cut + 1:], n)
    return s[:cut] + r"\N" + rest, cnt + 1


def ass_time(s):
    return f"{int(s // 3600)}:{int((s % 3600) // 60):02d}:{s % 60:05.2f}"


def norm_text(s):
    """Normalize for subtitle self-check comparisons."""
    return re.sub(r"[\s，。、；：！？,.!?;:'\"“”‘’—-]+", "", s or "")
