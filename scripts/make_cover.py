#!/usr/bin/env python3
"""Build a platform cover (1080x1920) for the v2 line (T6).

Replaces the old darkened + gold-text Douyin cover (make_dy_cover.py,
kept for legacy jobs): the watercolor base stays BRIGHT, and the title
block (core line + brand line) sits centered in the upper half of the
frame in the same dark serif as the subtitles (user 2026-11-14).

  --lang zh  core_line_zh + 每天一点美好，每天一点成长
  --lang en  core_line_en + A LITTLE BETTER, EVERY DAY.

The core line is read from the job so cover and script can never drift
(caps.py already guarantees the core line appears in the script).
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import production as P

from PIL import Image, ImageDraw, ImageFont

FONT_BOLD = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
FONT_REG = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc"
W, H = 1080, 1920
INK = (58, 52, 44)        # matches subtitle main color #3A342C
BRAND = (106, 96, 88)     # matches subtitle sub color #6A6058


def fit_font(text_lines, start_size, max_width, font_path):
    size = start_size
    while size > 30:
        font = ImageFont.truetype(font_path, size)
        widths = []
        for line in text_lines:
            bb = font.getbbox(line)
            widths.append(bb[2] - bb[0])
        if max(widths or [0]) <= max_width:
            return font, size
        size -= 4
    return ImageFont.truetype(font_path, size), size


def wrap_zh(s, n=8):
    lines, cur = [], ""
    for ch in s:
        cur += ch
        if len(cur) >= n and ch in "，。、；：！？":
            lines.append(cur)
            cur = ""
    if cur:
        lines.append(cur)
    return P.kinsoku_fix(lines)


def wrap_en(s, n=20):
    words, lines, cur = s.split(), [], ""
    for w in words:
        if cur and len(cur) + 1 + len(w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    ap.add_argument("--lang", choices=["zh", "en"], required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()

    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    job_dir = os.path.dirname(os.path.abspath(args.job))
    img_rel = (job.get("media") or {}).get("image") or \
        (job.get("visual") or {}).get("image", "")
    base_path = img_rel if os.path.isabs(img_rel) else os.path.join(job_dir, img_rel)
    if not os.path.exists(base_path):
        print(f"ERROR: base image not found: {base_path}", file=sys.stderr)
        sys.exit(1)
    for fp in (FONT_BOLD, FONT_REG):
        if not os.path.exists(fp):
            print(f"ERROR: font not found: {fp}", file=sys.stderr)
            sys.exit(1)

    if args.lang == "zh":
        core = job["core_line_zh"]
        lines = wrap_zh(core)
        brand = "每天一点美好 · 每天一点成长"
        start = 104
    else:
        core = job["core_line_en"]
        lines = wrap_en(core)
        brand = "A LITTLE BETTER, EVERY DAY."
        start = 88

    img = Image.open(base_path).convert("RGB")
    # Center-crop to 9:16 then resize — never stretch.
    target = W / H
    w, h = img.size
    if w / h > target:
        nw = int(h * target)
        img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
    else:
        nh = int(w / target)
        img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
    img = img.resize((W, H), Image.LANCZOS)

    draw = ImageDraw.Draw(img)
    font, fs = fit_font(lines, start, 940, FONT_BOLD)
    line_h = int(fs * 1.35)
    brand_font = ImageFont.truetype(FONT_REG, 36)
    # Title block (core lines + brand) centered within the UPPER HALF
    # of the frame — user 2026-11-14: full-frame centering dropped the
    # brand line onto the busy subject area (unreadable); the upper half
    # is where the generated watercolors keep their pale whitespace.
    block_h = line_h * len(lines) + 36 + int(36 * 1.3)
    y = max(0, (H // 2 - block_h) // 2)
    for line in lines:
        bb = font.getbbox(line)
        tw = bb[2] - bb[0]
        draw.text(((W - tw) / 2 - bb[0], y), line, font=font, fill=INK)
        y += line_h
    bb = brand_font.getbbox(brand)
    bw = bb[2] - bb[0]
    draw.text(((W - bw) / 2 - bb[0], y + 36), brand, font=brand_font, fill=BRAND)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    img.save(args.out, quality=92)
    print(f"OK: {args.out} (core line {core!r}, fontsize {fs})")


if __name__ == "__main__":
    main()
