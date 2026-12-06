#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import question_hash

p = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\backups\descs.jsonl")
for line in p.open("r", encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    if o.get("id") == 1:
        desc = o.get("description") or ""
        print("len:", len(desc))
        print("has real newline:", "\n" in desc)
        print("has literal backslash-n:", "\\n" in desc)
        print("repr first 120:", repr(desc[:120]))
        print("py hash:", question_hash(desc))
        # python normalized
        import re
        norm = re.sub(r"\s+", " ", desc.strip())
        print("py norm first 120:", repr(norm[:120]))
        break
