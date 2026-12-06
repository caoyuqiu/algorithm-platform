#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""消除翻译后标题冲突：与库内或批内重复的标题追加（原题来源）后缀，保证全局唯一。"""
import json
from pathlib import Path

ROOT = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目")
DIR = ROOT / "data" / "problems-apps-new"
DB_TITLES = ROOT / "data" / "backups" / "existing_titles.txt"
MANIFEST = ROOT / "data" / "backups" / "apps_new_manifest.jsonl"

db_titles = {l.strip() for l in DB_TITLES.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()}
manifest = {}
for line in MANIFEST.read_text(encoding="utf-8").splitlines():
    if line.strip():
        r = json.loads(line)
        manifest[r["slug"]] = r["en_title"]

taken = set(db_titles)
changed = 0
details = []
for d in sorted(DIR.iterdir()):
    if not d.is_dir():
        continue
    mp = d / "meta.json"
    if not mp.exists():
        continue
    meta = json.loads(mp.read_text(encoding="utf-8"))
    title = (meta.get("title") or "").strip()
    if title in taken:
        en = manifest.get(d.name, d.name)
        cand = f"{title}（{en}）"
        if cand in taken:
            cand = f"{title}（{en} #{meta.get('problemNo', d.name)}）"
        details.append(f"{d.name}: {title!r} -> {cand!r}")
        meta["title"] = cand
        mp.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        changed += 1
        taken.add(cand)
    else:
        taken.add(title)

print(f"changed={changed}")
for line in details[:120]:
    print(line)
if len(details) > 120:
    print(f"... 共 {len(details)} 条，省略 {len(details)-120} 条")
