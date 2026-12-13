#!/usr/bin/env python3
"""Entry shim: the validator lives in the caps/ package next to this
file (split 2026-12-13, logic verbatim). CLI unchanged:
caps.py --job <job.json> --out-dir <dir>. `import caps` resolves to
the package, which re-exports main/fail/squash/BRAND_EN/BRAND_ZH.
Full rule documentation: caps/cli.py module docstring.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caps.cli import main

if __name__ == "__main__":
    main()
