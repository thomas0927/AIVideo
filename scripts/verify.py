#!/usr/bin/env python3
"""Verify a finished mp4 against the cron's step-11 checks:
audio non-silent (volumedetect mean_volume != -inf), 1080x1920, <100MB,
duration within ±1s of expected, subtitle .ass exists and non-empty.

Read-only: never modifies the mp4. Prints PASS/FAIL per check; exits 1 if
any check fails.
"""
import argparse
import json
import os
import subprocess
import sys

failures = []


def check(name, ok, detail=""):
    print(("PASS" if ok else "FAIL") + f": {name}"
          + (f" — {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", required=True)
    ap.add_argument("--ass", required=True)
    ap.add_argument("--expected-duration", type=float, required=True,
                    help="seconds; actual must be within ±1s")
    ap.add_argument("--band-min", type=float, default=0.0,
                    help="v2: finished video must be at least this long (25s)")
    ap.add_argument("--band-max", type=float, default=0.0,
                    help="v2: finished video must be at most this long (40s)")
    ap.add_argument("--image", default="",
                    help="v2: source still image; must exist and be "
                         "croppable to 9:16 (w/h ratio 0.40-0.80)")
    args = ap.parse_args()

    if not os.path.exists(args.mp4):
        print(f"FAIL: mp4 not found: {args.mp4}")
        sys.exit(1)

    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_streams", "-show_format",
         "-of", "json", args.mp4],
        capture_output=True, text=True)
    if r.returncode != 0:
        print(f"FAIL: ffprobe error: {r.stderr.strip()[-500:]}")
        sys.exit(1)
    info = json.loads(r.stdout)
    vstreams = [s for s in info["streams"] if s["codec_type"] == "video"]
    astreams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    dur = float(info["format"]["duration"])
    size = int(info["format"]["size"])

    if vstreams:
        v = vstreams[0]
        check("resolution 1080x1920",
              v.get("width") == 1080 and v.get("height") == 1920,
              f'{v.get("width")}x{v.get("height")}')
    else:
        check("resolution 1080x1920", False, "no video stream")

    check("size <100MB", size < 100 * 1024 * 1024,
          f"{size / 1048576:.1f}MB")
    check("duration within ±1s of expected",
          abs(dur - args.expected_duration) <= 1.0,
          f"{dur:.2f}s vs expected {args.expected_duration:.2f}s")
    check("has audio track", len(astreams) > 0)

    if astreams:
        # NOTE: volumedetect prints its stats at info level, so do NOT pass
        # -v error here or mean_volume will be missing.
        r = subprocess.run(
            ["ffmpeg", "-hide_banner", "-i", args.mp4, "-map", "0:a",
             "-af", "volumedetect", "-f", "null", "-"],
            capture_output=True, text=True)
        mean_vol = None
        for line in r.stderr.splitlines():
            if "mean_volume" in line:
                mean_vol = line.split("mean_volume:")[1].strip().split()[0]
        check("audio non-silent", mean_vol not in (None, "-inf", "-91dB"),
              f"mean_volume={mean_vol}")
    else:
        check("audio non-silent", False, "no audio track")

    ass_ok = os.path.exists(args.ass) and os.path.getsize(args.ass) > 0
    check("subtitle .ass exists and non-empty", ass_ok, args.ass)

    if args.band_max > 0:
        check(f"duration inside band {args.band_min:.0f}-{args.band_max:.0f}s",
              args.band_min <= dur <= args.band_max, f"{dur:.2f}s")

    if args.image:
        img_ok = os.path.exists(args.image)
        detail = args.image
        if img_ok:
            r = subprocess.run(
                ["ffprobe", "-v", "error", "-select_streams", "v:0",
                 "-show_entries", "stream=width,height", "-of", "json",
                 args.image], capture_output=True, text=True)
            try:
                st = json.loads(r.stdout)["streams"][0]
                ratio = st["width"] / st["height"]
                img_ok = 0.40 <= ratio <= 0.80
                detail = f'{st["width"]}x{st["height"]} (w/h {ratio:.2f})'
            except Exception:
                img_ok = False
                detail = "ffprobe could not read image dimensions"
        check("source image exists and is 9:16-croppable", img_ok, detail)

    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
