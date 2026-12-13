"""Shared helpers for the caps validator package (split 2026-12-13
from the single-file caps.py; logic verbatim)."""
import os
import re
import sys

# production.py lives next to caps.py, one level up from this package.
sys.path.insert(0, os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))

BRAND_EN = "A Little Better, Every Day."
BRAND_ZH = "每天一点美好，每天一点成长。"


def fail(msg):
    print("ERROR: " + msg, file=sys.stderr)
    sys.exit(1)


def squash(s):
    return re.sub(r"\s+", "", s or "")
