#!/usr/bin/env python3
"""Generate a self-owned gentle BGM pad for assets/music/.

Pure numpy synthesis (sine chord pads + soft arpeggio, C-Am-F-G) — the
same recipe as the G1-approved pilot bgm. No third-party audio, no
licence encumbrance; safe for commercial platform use. The file is
generated once and reused from the library; compose.py loops it.
"""
import argparse
import struct
import wave

import numpy as np


def make_bgm(path, seconds=60):
    sr = 44100
    t = np.arange(int(sr * seconds)) / sr
    y = np.zeros_like(t)
    chords = [[130.81, 261.63, 329.63, 392.00],   # C
              [110.00, 220.00, 261.63, 329.63],   # Am
              [87.31, 174.61, 220.00, 261.63],    # F
              [98.00, 196.00, 246.94, 293.66]]    # G
    seg = seconds / len(chords)
    for ci, ch in enumerate(chords):
        start = ci * seg
        for f in ch:  # soft pad tones
            s0 = int(start * sr)
            s1 = int(min(seconds, start + seg + 1.5) * sr)
            tt = np.arange(s1 - s0) / sr
            env = np.minimum(1, tt / 1.2) * np.exp(-tt / (seg * 0.9))
            y[s0:s1] += 0.05 * env * np.sin(2 * np.pi * f * tt) \
                + 0.02 * env * np.sin(2 * np.pi * 2 * f * tt)
        for k in range(8):  # gentle arpeggio
            f = ch[1 + (k % 3)] * 2
            s0 = int((start + k * seg / 8) * sr)
            s1 = int(min(seconds, start + k * seg / 8 + 1.6) * sr)
            if s1 <= s0:
                continue
            tt = np.arange(s1 - s0) / sr
            env = np.exp(-tt / 0.9)
            y[s0:s1] += 0.035 * env * np.sin(2 * np.pi * f * tt)
    y *= np.minimum(1, t / 1.5) * np.minimum(1, (seconds - t) / 3)
    y = np.clip(y, -0.9, 0.9)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(struct.pack("<%dh" % len(y),
                                  *[int(v * 32767) for v in y]))
    print(f"OK: {path} ({seconds}s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seconds", type=int, default=60)
    a = ap.parse_args()
    make_bgm(a.out, a.seconds)
