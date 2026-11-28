#!/usr/bin/env python3
"""Print job.json media paths as KEY=VALUE lines for pipeline.sh to eval.

Schema-aware (T1, 2026-11-12 refactor):
  - schema 2 (current): exports IMAGE / MUSIC / VO_EN (+ legacy keys as
    optional), relative paths resolve against $AV_WORKSPACE (pipeline.sh
    defaults it to the job's own directory).
  - schema missing/1 (legacy): exports the original five keys unchanged,
    so old jobs keep parsing with a clear "legacy" note on stderr.
  - any other schema: hard error — do not guess.
"""
import argparse
import json
import os
import shlex
import sys

# env name -> (job media key, optional?)
KEYS_V2 = {
    "MEDIA_IMAGE": ("image", False),
    "MEDIA_MUSIC": ("music", True),
    "MEDIA_VO_EN": ("vo_en", False),
    "MEDIA_VO_ZH": ("vo_zh", True),
    "MEDIA_COVER": ("cover", True),
    "MEDIA_ANIM": ("anim", True),
    "MEDIA_HOOK3S": ("hook3s", True),
}
KEYS_V1 = {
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
    schema = job.get("schema", 1)
    if schema not in (1, 2):
        print(f"ERROR: unsupported job schema {schema!r}; this pipeline "
              f"understands schema 1 (legacy) and 2 (current). Migrate the "
              f"job to schema 2 — see REFACTOR_PLAN.md section 2.",
              file=sys.stderr)
        sys.exit(1)
    keys = KEYS_V2 if schema == 2 else KEYS_V1
    if schema == 1:
        print("# NOTE: legacy schema-1 job; pipeline.sh v2 only runs "
              "schema-2 jobs.", file=sys.stderr)
    media = job.get("media") or {}
    if schema == 2 and not media.get("image"):
        # v2 allows the image to live under visual.image instead.
        media = dict(media)
        media["image"] = (job.get("visual") or {}).get("image", "")
    print(f"SCHEMA={schema}")
    print(f"SLUG={shlex.quote(str(job.get('slug', 'video')))}")
    if schema == 2:
        # Story mode (2026-11-28): media.scenes is a LIST of animated
        # scene clips, one per beat; export comma-joined resolved paths.
        scenes = media.get("scenes") or []
        joined = ",".join(resolve(s) for s in scenes if str(s).strip())
        print(f"MEDIA_SCENES={shlex.quote(joined)}")
    for env, (key, optional) in keys.items():
        raw = (media.get(key) or "").strip()
        val = resolve(raw) if raw else ""
        if val and not os.path.exists(val) and not optional:
            print(f"# WARN: {env} file not found: {val}")
        print(f"{env}={shlex.quote(val)}")


if __name__ == "__main__":
    main()
