#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从正确 UTF-8 的 descs.jsonl 构建：题面哈希集、标题集、hash→题目 映射。"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import question_hash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "backups" / "descs.jsonl"
HASH_OUT = ROOT / "data" / "backups" / "existing_question_hashes.txt"
TITLE_OUT = ROOT / "data" / "backups" / "existing_titles.txt"
MAP_OUT = ROOT / "data" / "backups" / "db_hash_to_ids.json"

hashes = set()
titles = set()
hash_map = defaultdict(list)
rows = 0
dup_in_db = 0
with SRC.open("r", encoding="utf-8", errors="replace") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        rows += 1
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        pid = obj.get("id")
        title = obj.get("title") or ""
        desc = obj.get("description") or ""
        h = question_hash(desc)
        if h in hashes:
            dup_in_db += 1
        hashes.add(h)
        titles.add(title.strip())
        hash_map[h].append({"id": pid, "title": title})

HASH_OUT.write_text("\n".join(sorted(hashes)) + "\n", encoding="utf-8")
TITLE_OUT.write_text("\n".join(sorted(t for t in titles if t)) + "\n", encoding="utf-8")
MAP_OUT.write_text(json.dumps(dict(hash_map), ensure_ascii=False), encoding="utf-8")
print(f"rows={rows} unique_hashes={len(hashes)} unique_titles={len(titles)} dup_by_hash_in_db={dup_in_db}")
print(f"written -> {HASH_OUT.name}, {TITLE_OUT.name}, {MAP_OUT.name}")
