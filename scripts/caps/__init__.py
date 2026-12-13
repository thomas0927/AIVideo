"""caps validator package (split from caps.py 2026-12-13).

`import caps` resolves to this package (it shadows caps.py), so the
old module surface is re-exported here: main / fail / squash /
BRAND_EN / BRAND_ZH. CLI entry remains scripts/caps.py.
"""
from .caption_check import check_captions, write_captions
from .cli import main
from .common import BRAND_EN, BRAND_ZH, fail, squash
from .job_check import check_job
from .node_check import check_nodes
from .person_check import check_person

__all__ = ["main", "fail", "squash", "BRAND_EN", "BRAND_ZH",
           "check_job", "check_person", "check_nodes",
           "check_captions", "write_captions"]
