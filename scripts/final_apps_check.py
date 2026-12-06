#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""最终比对：扫描 APPS，用正确的 MySQL 哈希集 + 标题集去重，记录命中样例。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import iter_items, make_title, question_hash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "data" / "apps" / "APPS"
HASH_FILE = ROOT / "data" / "backups" / "existing_question_hashes.txt"
TITLE_FILE = ROOT / "data" / "backups" / "existing_titles.txt"
MAP_FILE = ROOT / "data" / "backups" / "db_hash_to_ids.json"
RESULT = ROOT / "data" / "backups" / "apps_dedup_final.txt"

db_hashes = set(HASH_FILE.read_text(encoding="utf-8").split())
db_titles = {l.strip() for l in TITLE_FILE.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()}
hash_map = json.loads(MAP_FILE.read_text(encoding="utf-8"))
# title -> list of db ids (authoritative, from hashes.tsv via map)
title_to_ids = {}
for h, items in hash_map.items():
    for it in items:
        title_to_ids.setdefault((it.get("title") or "").strip(), []).append(it.get("id"))

seen_hashes = set(db_hashes)
seen_titles = set(db_titles)
new_count = 0
hit_hash = 0
hit_title = 0
hash_examples = []   # (apps_title, db_ids, db_titles)
title_examples = []  # (apps_title, apps_desc120, db_id, db_desc120)
scanned = 0
for split in ("test", "train"):
    for item in iter_items(APPS / split, 0, split):
        scanned += 1
        if scanned % 2000 == 0:
            print(f"  scanned {scanned} ... new={new_count} hit_hash={hit_hash}", flush=True)
        q = item.get("question") or ""
        url = item.get("url") or item.get("source") or ""
        title = make_title(q, scanned, url, item.get("problem_id"))[:128]
        h = question_hash(q)
        if h in seen_hashes:
            hit_hash += 1
            if len(hash_examples) < 25:
                dbitems = hash_map.get(h, [])
                hash_examples.append((title, [x.get("id") for x in dbitems],
                                      [x.get("title") for x in dbitems]))
            continue
        if title in seen_titles:
            hit_title += 1
            if len(title_examples) < 25:
                db_ids = title_to_ids.get(title, [])
                title_examples.append((title, q[:120].replace("\n", " "), db_ids))
            continue
        seen_hashes.add(h)
        seen_titles.add(title)
        new_count += 1

out = []
out.append(f"scanned={scanned}")
out.append(f"hit_db_hash (content already in DB -> skip)={hit_hash}")
out.append(f"hit_db_title_only (hash new, title collides -> skip)={hit_title}")
out.append(f"truly_new (would import)={new_count}")
out.append("")
out.append(f"=== hash-hit examples (APPS title -> DB ids/titles), first {len(hash_examples)} ===")
for at, dids, dts in hash_examples:
    out.append(f"  APPS: {at!r}")
    out.append(f"     DB: ids={dids} titles={dts!r}")
out.append("")
out.append(f"=== title-collision examples, first {len(title_examples)} ===")
for at, ad, dids in title_examples:
    out.append(f"  title={at!r} db_ids={dids}")
    out.append(f"     APPS desc: {ad!r}")
RESULT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[:6]), flush=True)
print(f"result written -> {RESULT}", flush=True)
