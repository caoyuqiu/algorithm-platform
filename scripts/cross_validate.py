#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""交叉验证 MySQL qhash == Python question_hash，并用 MySQL 数据重建权威 blocklist。"""
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目")
TSV = ROOT / "data" / "backups" / "hashes.tsv"
DESCS = ROOT / "data" / "backups" / "descs.jsonl"

import sys
sys.path.insert(0, str(ROOT / "scripts"))
from apps_to_problems import question_hash  # noqa: E402

mysql = {}  # id -> (title, qhash)
for line in TSV.open("r", encoding="utf-8", errors="replace"):
    parts = line.rstrip("\n").split("\t")
    if len(parts) < 3:
        continue
    try:
        pid = int(parts[0])
    except ValueError:
        continue
    mysql[pid] = (parts[1], parts[2])

print(f"mysql rows loaded: {len(mysql)}")

# cross-validate against parseable descs.jsonl
match = 0
mismatch = 0
samples = []
for line in DESCS.open("r", encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    pid = o.get("id")
    if pid not in mysql:
        continue
    py = question_hash(o.get("description") or "")
    if py == mysql[pid][1]:
        match += 1
    else:
        mismatch += 1
        if len(samples) < 5:
            samples.append((pid, py, mysql[pid][1]))

print(f"cross-validate: match={match} mismatch={mismatch}")
for pid, py, my in samples:
    print(f"  MISMATCH id={pid} py={py[:12]} mysql={my[:12]}")

# rebuild authoritative blocklists from MySQL data (covers ALL 6161)
hashes = set()
titles = set()
hash_to_ids = defaultdict(list)
for pid, (title, qh) in mysql.items():
    hashes.add(qh)
    titles.add(title.strip())
    hash_to_ids[qh].append({"id": pid, "title": title})

(ROOT / "data" / "backups" / "existing_question_hashes.txt").write_text(
    "\n".join(sorted(hashes)) + "\n", encoding="utf-8")
(ROOT / "data" / "backups" / "existing_titles.txt").write_text(
    "\n".join(sorted(t for t in titles if t)) + "\n", encoding="utf-8")
(ROOT / "data" / "backups" / "db_hash_to_ids.json").write_text(
    json.dumps(dict(hash_to_ids), ensure_ascii=False), encoding="utf-8")

dup_groups = [(h, v) for h, v in hash_to_ids.items() if len(v) > 1]
print(f"authoritative: total={len(mysql)} unique_hashes={len(hashes)} "
      f"unique_titles={len(titles)} dup_hash_groups={len(dup_groups)} "
      f"extra_rows={sum(len(v)-1 for _,v in dup_groups)}")
