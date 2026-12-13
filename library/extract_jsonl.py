#!/usr/bin/env python3
"""Extract AIVideo library/*.md entries to library/data/*.jsonl (verbatim raw kept)."""
import pathlib, json, re
LIB = pathlib.Path.home()/"workspace/repos/AIVideo/library"
OUT = LIB/"data"; OUT.mkdir(exist_ok=True)
DATES = re.compile(r"\d{4}-\d{2}-\d{2}")
def dump(name, rows):
    p = OUT/name
    p.write_text("".join(json.dumps(r, ensure_ascii=False)+"\n" for r in rows))
    print(name, len(rows))
    return len(rows)
def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]

# history-facts: table data rows + note lines, by H2 section
rows=[]; section=""; src=(LIB/"history-facts.md").read_text()
for line in src.splitlines():
    if line.startswith("## "): section=line[3:].strip()
    elif line.startswith("|") and "---" not in line:
        c=cells(line)
        if c and c[0]=="数据": continue
        place=section.split("·")[0].strip() if "·" in section else section
        rows.append({"type":"history-fact","section":section,"place":place,
            "text":c[0] if c else "","date":c[1] if len(c)>1 else "",
            "scope":c[2] if len(c)>2 else "","source":c[3] if len(c)>3 else "",
            "verified_date":c[4] if len(c)>4 else "","used_dates":[],"raw":line})
    elif line.startswith("注："):
        rows.append({"type":"history-note","section":section,
            "place":section.split("·")[0].strip() if "·" in section else section,
            "text":line,"date":"","scope":"","source":"","verified_date":"",
            "used_dates":DATES.findall(line),"raw":line})
hist=rows; dump("history-facts.jsonl",rows)

# quotes: H2 cards with - **字段**：值
rows=[]; src=(LIB/"quotes.md").read_text()
for card in re.split(r"\n(?=## )", src):
    if not card.startswith("## "): continue
    title=card.splitlines()[0][3:].strip(); f={}
    for m in re.finditer(r"^- \*\*(.+?)\*\*：(.*)$", card, re.M): f[m.group(1)]=m.group(2).strip()
    grade=f.get("分级","").split("——")[0].split("（")[0].strip()
    rows.append({"type":"quote","title":title,"person":title.split("·")[0].strip(),
        "text":f.get("原文",""),"grade":grade,"grade_full":f.get("分级",""),
        "source":f.get("出处",""),"verify_source":f.get("核实源",""),
        "note":f.get("使用注记",""),"date":f.get("入库日期",""),
        "used_dates":DATES.findall(f.get("入库日期","")),"raw":card.strip()})
quotes=rows; dump("quotes.jsonl",rows)

# golden-lines: top-level - **「...」** blocks (HTML comment template excluded)
rows=[]; src=(LIB/"golden-lines.md").read_text()
src_nocomment=re.sub(r"<!--.*?-->", "", src, flags=re.S)
for blk in re.split(r"\n(?=- \*\*「)", src_nocomment):
    if not blk.startswith("- **「"): continue
    text=blk.splitlines()[0].strip()
    f={}
    for m in re.finditer(r"^  - (.+?)：(.*)$", blk, re.M): f[m.group(1)]=m.group(2).strip()
    rows.append({"type":"golden-line","text":text,"source":f.get("出处",""),
        "fact_base":f.get("事实根基",""),"note":f.get("使用注记",""),
        "date":(DATES.findall(f.get("出处","")) or [""])[0],
        "used_dates":DATES.findall(f.get("出处","")),"raw":blk.strip()})
golden=rows; dump("golden-lines.jsonl",rows)

# memo-days: table rows + maintenance rules
rows=[]; src=(LIB/"memo-days.md").read_text(); in_rules=False
for line in src.splitlines():
    if line.startswith("## "): in_rules="维护规则" in line
    elif line.startswith("|") and "---" not in line:
        c=cells(line)
        if c and c[0]=="人物": continue
        rows.append({"type":"memo-day","person":c[0],"birth":c[1] if len(c)>1 else "",
            "death":c[2] if len(c)>2 else "","text":c[3] if len(c)>3 else "",
            "date":c[1] if len(c)>1 else "","source":"memo-days.md",
            "used_dates":DATES.findall(c[3]) if len(c)>3 else [],"raw":line})
    elif in_rules and line.startswith("- "):
        rows.append({"type":"memo-rule","person":"","birth":"","death":"",
            "text":line[2:],"date":"","source":"memo-days.md","used_dates":[],"raw":line})
memo=rows; dump("memo-days.jsonl",rows)

# regions: H3 place seeds + pool paragraph + discipline bullets
rows=[]; src=(LIB/"regions-guangdong.md").read_text(); place=""; mode=""
for line in src.splitlines():
    if line.startswith("### "): place=line[4:].strip(); mode="seed"
    elif line.startswith("## "):
        mode="pool" if "地点池" in line else ("discipline" if "使用纪律" in line else ""); place=""
    elif mode=="seed" and line.startswith("- "):
        rows.append({"type":"region-seed","place":place,"text":line[2:],
            "source":"regions-guangdong.md","date":"","used_dates":[],"raw":line})
    elif mode=="discipline" and line.startswith("- "):
        rows.append({"type":"region-rule","place":"","text":line[2:],
            "source":"regions-guangdong.md","date":"","used_dates":[],"raw":line})
    elif mode=="pool" and line.strip() and not line.startswith("#"):
        rows.append({"type":"region-pool","place":"","text":line.strip(),
            "source":"regions-guangdong.md","date":"","used_dates":[],"raw":line})
regions=rows; dump("regions-guangdong.jsonl",rows)
print("counts hist/quotes/golden/memo/regions",
      len(hist),len(quotes),len(golden),len(memo),len(regions))
from collections import Counter
for nm,rr in [("hist",hist),("memo",memo),("regions",regions)]:
    print(nm, Counter(r["type"] for r in rr))
print("quotes grades", Counter(r["grade"] for r in quotes))
