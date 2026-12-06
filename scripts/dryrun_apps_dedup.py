#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""全量扫描 APPS：按题面哈希 + 标题双重去重，统计真正新增数，写结果文件。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import iter_items, make_title, question_hash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "data" / "apps" / "APPS"
HASH_FILE = ROOT / "data" / "backups" / "existing_question_hashes.txt"
TITLE_FILE = ROOT / "data" / "backups" / "existing_titles.txt"
RESULT = ROOT / "data" / "backups" / "apps_dedup_dryrun.txt"

db_hashes = set(HASH_FILE.read_text(encoding="utf-8").split())
db_titles = {l.strip() for l in TITLE_FILE.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()}
print(f"loaded db_hashes={len(db_hashes)} db_titles={len(db_titles)}", flush=True)

seen_hashes = set(db_hashes)
seen_titles = set(db_titles)
new_list = []
hit_hash = 0
hit_title_only = 0
batch_dup = 0
scanned = 0
for split in ("test", "train"):
    base = APPS / split
    for item in iter_items(base, 0, split):
        scanned += 1
        if scanned % 1000 == 0:
            print(f"  scanned {scanned} ... new={len(new_list)}", flush=True)
        q = item.get("question") or ""
        url = item.get("url") or item.get("source") or ""
        title = make_title(q, scanned, url, item.get("problem_id"))[:128]
        h = question_hash(q)
        if h in seen_hashes:
            hit_hash += 1
            continue
        if title in seen_titles:
            hit_title_only += 1
            continue
        seen_hashes.add(h)
        seen_titles.add(title)
        new_list.append((title, h, split, item.get("problem_id"), item.get("difficulty")))

lines = []
lines.append(f"scanned={scanned}")
lines.append(f"hit_db_hash (already in DB, skip)={hit_hash}")
lines.append(f"hit_db_title_only (hash new but title collides)={hit_title_only}")
lines.append(f"batch_dup (same question twice in APPS)={batch_dup}")
lines.append(f"truly_new (would import)={len(new_list)}")
lines.append("")
lines.append("=== first 20 truly new titles ===")
for t, h, sp, pid, diff in new_list[:20]:
    lines.append(f"  [{sp}/{pid}] ({diff}) {t[:75]!r}")
lines.append("")
lines.append("=== last 5 truly new titles ===")
for t, h, sp, pid, diff in new_list[-5:]:
    lines.append(f"  [{sp}/{pid}] ({diff}) {t[:75]!r}")
RESULT.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(lines), flush=True)
print(f"\nresult written -> {RESULT}", flush=True)
