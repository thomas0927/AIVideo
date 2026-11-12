#!/usr/bin/env python3
"""Build the Douyin text cover (1080x1920) per the 2026-10-10 cover spec:
darkened base image (brightness -0.55) + drawtext title, white statement +
gold keyword/question, Noto Serif CJK SC Bold, centered, with shadow.

Use \\n inside --title/--gold for manual line breaks. Font size auto-shrinks
until the widest line fits 1000px. The cover text must come from the video's
first-3-seconds hook or core conclusion (content-match rule) — that judgment
stays with the agent; this script only renders.
"""
import argparse
import os
import subprocess
import sys
import tempfile

from PIL import ImageFont

FONT = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
W, H = 1080, 1920
GOLD = "#FFE080"  # matches the ASS Sub style (&H0080E0FF)


def run(cmd, desc):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        tail = (r.stderr or "")[-2000:]
        print(f"ERROR: {desc} failed (exit {r.returncode})\n{tail}",
              file=sys.stderr)
        sys.exit(1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", required=True, help="base image (AI cover art)")
    ap.add_argument("--title", required=True,
                    help="white statement text; \\n = line break")
    ap.add_argument("--gold", default="",
                    help="gold keyword/question text; \\n = line break")
    ap.add_argument("--out", required=True, help="output jpg")
    ap.add_argument("--fontsize", type=int, default=96)
    args = ap.parse_args()

    if not os.path.exists(args.base):
        print(f"ERROR: base image not found: {args.base}", file=sys.stderr)
        sys.exit(1)
    if not os.path.exists(FONT):
        print(f"ERROR: font not found: {FONT}", file=sys.stderr)
        sys.exit(1)

    title = args.title.replace("\\n", "\n").strip()
    gold = args.gold.replace("\\n", "\n").strip()
    if not title:
        print("ERROR: --title is empty", file=sys.stderr)
        sys.exit(1)

    # Auto-shrink until the widest line fits.
    fs = args.fontsize
    while fs > 40:
        font = ImageFont.truetype(FONT, fs)
        widths = [font.getbbox(line)[2] - font.getbbox(line)[0]
                  for line in (title + "\n" + gold).split("\n") if line.strip()]
        if max(widths or [0]) <= 1000:
            break
        fs -= 4
    font = ImageFont.truetype(FONT, fs)
    line_h = (font.getbbox("测")[3] - font.getbbox("测")[1]) + 24

    tmp = tempfile.mkdtemp(prefix="dycover_")
    dark = os.path.join(tmp, "dark.jpg")
    run(["ffmpeg", "-y", "-v", "error", "-i", args.base,
         "-vf", "scale=1080:1920,eq=brightness=-0.55", dark],
        "darken base image")

    def drawtext(text, y, color, tag):
        tf = os.path.join(tmp, f"text_{tag}.txt")
        with open(tf, "w", encoding="utf-8") as f:
            f.write(text)
        return (
            f"drawtext=fontfile={FONT}:textfile={tf}:fontsize={fs}:"
            f"fontcolor={color}:x=(w-text_w)/2:y={y}:"
            f"line_spacing=24:shadowcolor=black@0.8:shadowx=4:shadowy=4"
        )

    n_white = len(title.split("\n"))
    y_white = int(H / 2 - 60 - (n_white * line_h) / 2)
    filters = [drawtext(title, y_white, "white", "w")]
    if gold:
        y_gold = int(y_white + n_white * line_h + 40)
        filters.append(drawtext(gold, y_gold, GOLD, "g"))

    run(["ffmpeg", "-y", "-v", "error", "-i", dark,
         "-vf", ",".join(filters), "-q:v", "2", args.out],
        "render cover text")
    print(f"OK: {args.out} (fontsize {fs})")


if __name__ == "__main__":
    main()
