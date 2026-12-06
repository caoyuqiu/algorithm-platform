#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""列出库内精确标题重复组（Python 精确匹配，含尾部空白差异）。"""
import json
from collections import defaultdict
from pathlib import Path

p = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\backups\descs.jsonl")
groups = defaultdict(list)
for line in p.open("r", encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    groups[(o.get("title") or "").strip()].append((o.get("id"), repr(o.get("title"))))

dups = [(t, ids) for t, ids in groups.items() if len(ids) > 1]
print(f"exact_title_dup_groups={len(dups)} extra_rows={sum(len(i)-1 for _,i in dups)}")
for t, ids in dups[:60]:
    print(f"  stripped={t!r}")
    for pid, raw in ids:
        print(f"      #{pid}  raw={raw}")
