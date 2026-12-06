#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""分析库内题面哈希重复：列出同题异名的组，看是否该删。"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import question_hash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "backups" / "descs.jsonl"

groups = defaultdict(list)
with SRC.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        h = question_hash(obj.get("description") or "")
        groups[h].append((obj.get("id"), obj.get("title")))

dup_groups = [(h, items) for h, items in groups.items() if len(items) > 1]
out = []
out.append(f"total_groups={len(groups)} dup_groups={len(dup_groups)} extra_rows={sum(len(i)-1 for _,i in dup_groups)}")
out.append("=" * 80)
shown = 0
for h, items in dup_groups:
    if shown >= 60:
        break
    out.append(f"\n--- hash {h[:12]}  ({len(items)} problems) ---")
    for pid, title in items:
        out.append(f"   #{pid}  {title}")
    shown += 1
report = ROOT / "data" / "backups" / "db_hash_dup_report.txt"
report.write_text("\n".join(out) + "\n", encoding="utf-8")
print(f"report written -> {report}")
print(out[0])
