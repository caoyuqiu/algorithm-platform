#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""补翻被误判的题目：复用 translate_statements 的调用，但跳过敏感器。"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import translate_statements as T

ROOT = Path(r"c:\Users\曹雨秋\Desktop\Java刷题项目\data\problems-apps-new")
NAMES = ["apps-305569", "apps-307107"]

env = T.load_env(T.DEFAULT_ENV)
api_key = env.get("DASHSCOPE_API_KEY", "")
base_url = env.get("DASHSCOPE_BASE_URL", "https://api.deepseek.com")
model = "deepseek-chat"

for name in NAMES:
    d = ROOT / name
    statement = d / "statement.md"
    meta_path = d / "meta.json"
    backup = d / "statement.en.md"
    if backup.exists():
        src = T.strip_sections(backup.read_text(encoding="utf-8"))
    else:
        cur = statement.read_text(encoding="utf-8").replace(T.MARKER, "")
        src = T.strip_sections(cur)
        backup.write_text(src + "\n", encoding="utf-8")
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    data = T.parse_json_reply(T.call_chat(base_url, api_key, model, src, timeout=180))
    statement.write_text(data["description"].strip() + "\n\n" + T.MARKER + "\n", encoding="utf-8")
    meta["title"] = data["title"].strip()[:128]
    meta["inputFormat"] = data["inputFormat"].strip()
    meta["outputFormat"] = data["outputFormat"].strip()
    meta["constraints"] = data["constraints"].strip()
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{name} ok -> {data['title']!r}")
print("done")
