#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""按 URL 精确去重：APPS 题的 metadata.url 命中库内 source_url 即跳过。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import iter_items, make_title, question_hash  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
APPS = ROOT / "data" / "apps" / "APPS"
URL_MAP = ROOT / "data" / "backups" / "url_map.jsonl"
HASH_FILE = ROOT / "data" / "backups" / "existing_question_hashes.txt"
TITLE_FILE = ROOT / "data" / "backups" / "existing_titles.txt"
RESULT = ROOT / "data" / "backups" / "apps_dedup_by_url.txt"


def norm(u):
    return (u or "").strip().rstrip("/").lower()


url_to_db = {}   # norm(url) -> [{id,title}]
exact_urls = set()
for line in URL_MAP.open("r", encoding="utf-8", errors="replace"):
    line = line.strip()
    if not line:
        continue
    try:
        o = json.loads(line)
    except json.JSONDecodeError:
        continue
    u = o.get("url") or ""
    exact_urls.add(u.strip())
    url_to_db.setdefault(norm(u), []).append({"id": o.get("id"), "title": o.get("title")})
print(f"db urls loaded: exact={len(exact_urls)} norm_keys={len(url_to_db)}", flush=True)

db_hashes = set(HASH_FILE.read_text(encoding="utf-8").split())
db_titles = {l.strip() for l in TITLE_FILE.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()}

seen_hashes = set(db_hashes)
seen_titles = set(db_titles)
new_count = 0
url_hit = 0
hash_hit = 0
title_hit = 0
no_url = 0
url_examples = []
new_examples = []
scanned = 0
for split in ("test", "train"):
    for item in iter_items(APPS / split, 0, split):
        scanned += 1
        if scanned % 2000 == 0:
            print(f"  scanned {scanned} ... url_hit={url_hit} new={new_count}", flush=True)
        q = item.get("question") or ""
        url = item.get("url") or item.get("source") or ""
        title = make_title(q, scanned, url, item.get("problem_id"))[:128]
        h = question_hash(q)
        # 1) URL match -> already in DB
        if url and (url.strip() in exact_urls or norm(url) in url_to_db):
            url_hit += 1
            if len(url_examples) < 20:
                dbs = url_to_db.get(norm(url), [])
                url_examples.append((title, url, [(x["id"], x["title"]) for x in dbs[:2]]))
            continue
        # 2) hash match
        if h in seen_hashes:
            hash_hit += 1
            continue
        # 3) title collision (DB or earlier in batch)
        if title in seen_titles:
            title_hit += 1
            continue
        if not url:
            no_url += 1
        seen_hashes.add(h)
        seen_titles.add(title)
        new_count += 1
        if len(new_examples) < 15:
            new_examples.append((title, url))

out = []
out.append(f"scanned={scanned}")
out.append(f"url_hit (already in DB by source_url -> skip)={url_hit}")
out.append(f"hash_hit (content match -> skip)={hash_hit}")
out.append(f"title_hit (title collides -> skip)={title_hit}")
out.append(f"new_without_url={no_url}")
out.append(f"truly_new (would import)={new_count}")
out.append("")
out.append(f"=== url-hit examples (APPS title/url -> DB), first {len(url_examples)} ===")
for at, au, dbs in url_examples:
    out.append(f"  APPS: {at!r}  url={au}")
    out.append(f"     DB : {dbs}")
out.append("")
out.append(f"=== truly-new examples, first {len(new_examples)} ===")
for t, u in new_examples:
    out.append(f"  {t!r}  url={u}")
RESULT.write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out[:7]), flush=True)
print(f"result written -> {RESULT}", flush=True)
