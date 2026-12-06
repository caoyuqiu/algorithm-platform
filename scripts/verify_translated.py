#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""翻译后校验：全部翻完？中文标题在批内/与库内是否重复？"""
import json
from collections import Counter
from pathlib import Path

ROOT = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目")
DIR = ROOT / "data" / "problems-apps-new"
DB_TITLES = ROOT / "data" / "backups" / "existing_titles.txt"
MARKER = "<!-- translated:zh -->"

db_titles = {l.strip() for l in DB_TITLES.read_text(encoding="utf-8", errors="replace").splitlines() if l.strip()}

dirs = sorted([d for d in DIR.iterdir() if d.is_dir()])
total = len(dirs)
translated = 0
untranslated = []
titles = []
no_title = []
for d in dirs:
    st = d / "statement.md"
    mt = d / "meta.json"
    has_marker = False
    if st.exists():
        txt = st.read_text(encoding="utf-8", errors="replace")
        has_marker = MARKER in txt
    if has_marker:
        translated += 1
    else:
        untranslated.append(d.name)
    if mt.exists():
        try:
            m = json.loads(mt.read_text(encoding="utf-8"))
            t = (m.get("title") or "").strip()
            if t:
                titles.append(t)
            else:
                no_title.append(d.name)
        except Exception:
            no_title.append(d.name)

c = Counter(titles)
dup_in_batch = {t: n for t, n in c.items() if n > 1}
collide_db = [t for t in c if t in db_titles]

print(f"total_dirs={total}")
print(f"translated={translated}  untranslated={len(untranslated)}")
if untranslated[:10]:
    print("  untranslated sample:", untranslated[:10])
print(f"unique_titles_in_batch={len(c)}  dup_groups_in_batch={len(dup_in_batch)}  extra={sum(n-1 for n in dup_in_batch.values())}")
for t, n in list(dup_in_batch.items())[:30]:
    print(f"   x{n}  {t!r}")
print(f"collide_with_db_titles={len(collide_db)}")
for t in collide_db[:30]:
    print(f"   COLLIDE {t!r}")
print(f"no_title={len(no_title)}", no_title[:10])
