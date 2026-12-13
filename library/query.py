#!/usr/bin/env python3
"""Recall library/data/*.jsonl rows by key; prints only matching lines.

Usage: python3 library/query.py [--file history-facts] [--place 深圳]
       [--type quote] [--grade 原话] [--person 苏轼] [--date 12-05] [--grep 工夫茶]
No match criteria = refuse (never dump whole libraries into context).
"""
import argparse, json, pathlib, sys
DATA = pathlib.Path(__file__).parent / "data"
ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("--file", help="jsonl stem, e.g. history-facts (default: all)")
for k in ("place", "type", "grade", "person", "date", "grep"):
    ap.add_argument("--" + k)
a = ap.parse_args()
crit = {k: getattr(a, k) for k in ("place", "type", "grade", "person", "grep") if getattr(a, k)}
if not crit and not a.date:
    sys.exit("refuse: give at least one of --place/--type/--grade/--person/--date/--grep")
files = [DATA / (a.file + ".jsonl")] if a.file else sorted(DATA.glob("*.jsonl"))
n = 0
for f in files:
    for line in f.read_text().splitlines():
        r = json.loads(line)
        if any(v not in str(r.get(k, "")) for k, v in crit.items()):
            continue
        if a.date and a.date not in json.dumps(r, ensure_ascii=False):
            continue
        print(line); n += 1
print(f"# {n} row(s)", file=sys.stderr)
