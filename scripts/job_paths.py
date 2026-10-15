#!/usr/bin/env python3
"""Print job.json media paths as KEY=VALUE lines for pipeline.sh to eval.

Relative paths resolve against $AV_WORKSPACE (default
~/workspace/goals/goal-3/content-studio). Prints shell-quoted values.
"""
import argparse
import json
import os
import shlex

KEYS = {
    "MEDIA_COVER": ("cover", False),
    "MEDIA_ANIM": ("anim", False),
    "MEDIA_VO_EN": ("vo_en", False),
    "MEDIA_VO_ZH": ("vo_zh", False),
    "MEDIA_HOOK3S": ("hook3s", True),
}


def resolve(path):
    if os.path.isabs(path):
        return path
    base = os.environ.get("AV_WORKSPACE",
                          os.path.expanduser("~/workspace/goals/goal-3/content-studio"))
    return os.path.join(base, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", required=True)
    args = ap.parse_args()
    with open(args.job, encoding="utf-8") as f:
        job = json.load(f)
    media = job.get("media") or {}
    print(f"SLUG={shlex.quote(str(job.get('slug', 'video')))}")
    for env, (key, optional) in KEYS.items():
        raw = (media.get(key) or "").strip()
        val = resolve(raw) if raw else ""
        if val and not os.path.exists(val) and not optional:
            print(f"# WARN: {env} file not found: {val}")
        print(f"{env}={shlex.quote(val)}")


if __name__ == "__main__":
    main()
