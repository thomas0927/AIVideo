#!/usr/bin/env python3
"""Publish a reel to Instagram.

Reads the caption from a text file and passes it via --caption (the
instagram-cli / skill documents --caption, not --caption-file). No --retries:
an automatic retry can double-publish; the cron's approval_expired handling
stays agent-side.

Account id from env IG_ACCOUNT_ID, defaulting to the main account
thomaszbright0927 (17841419136829916). Files must be under ~/workspace/
(per the instagram skill). Prints the CLI output (media_fbid / URL) on
success; exits 1 on failure.
"""
import argparse
import os
import subprocess
import sys

DEFAULT_ACCOUNT_ID = "17841419136829916"  # thomaszbright0927


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mp4", required=True)
    ap.add_argument("--cover", required=True, help="jpg/png cover")
    ap.add_argument("--caption-file", required=True,
                    help="txt file whose content is sent as --caption")
    ap.add_argument("--account-id",
                    default=os.environ.get("IG_ACCOUNT_ID", DEFAULT_ACCOUNT_ID))
    args = ap.parse_args()

    for p in (args.mp4, args.cover, args.caption_file):
        if not os.path.exists(p):
            print(f"ERROR: file not found: {p}", file=sys.stderr)
            sys.exit(1)

    with open(args.caption_file, encoding="utf-8") as f:
        caption = f.read().strip()
    if len(caption) > 2200:
        print(f"ERROR: caption is {len(caption)} chars, IG limit is 2200",
              file=sys.stderr)
        sys.exit(1)

    cmd = ["instagram-cli", "post-feed",
           "--account-id", args.account_id,
           "--file", args.mp4,
           "--cover", args.cover,
           "--caption", caption]
    r = subprocess.run(cmd, capture_output=True, text=True)
    out = (r.stdout or "")[-3000:]
    print(out)
    if r.returncode != 0:
        print("ERROR: post-feed failed:", file=sys.stderr)
        print((r.stderr or "")[-2000:], file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
