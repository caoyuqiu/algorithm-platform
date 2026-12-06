#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json
from pathlib import Path

p = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\backups\descs.jsonl")
ok = 0
bad = 0
with p.open("r", encoding="utf-8", errors="replace") as f:
    for i, line in enumerate(f, 1):
        s = line.strip()
        if not s:
            continue
        try:
            json.loads(s)
            ok += 1
        except json.JSONDecodeError as e:
            bad += 1
            if bad <= 8:
                print(f"--- line {i} err={e} ---")
                print(repr(s[:300]))
print(f"ok={ok} bad={bad}")
