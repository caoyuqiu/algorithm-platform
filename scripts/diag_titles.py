#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
from collections import Counter
from pathlib import Path

p = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\backups\descs.jsonl")
rows = 0
stripped = []
raw = []
for line in p.open("r", encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    rows += 1
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    t = o.get("title")
    if t is None:
        t = ""
    stripped.append(t.strip())
    raw.append(t)

c = Counter(stripped)
dups = {k: v for k, v in c.items() if v > 1}
print(f"rows={rows}")
print(f"unique_stripped={len(set(stripped))}")
print(f"dup_stripped_groups={len(dups)} extra={sum(v-1 for v in dups.values())}")
for k, v in list(dups.items())[:30]:
    print(f"  x{v}  {k!r}")
