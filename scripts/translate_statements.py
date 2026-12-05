#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 APPS 题目本地化为中文结构化数据。

输出：
  - statement.md   ：中文题目描述（仅正文，样例由前端单独渲染）
  - meta.json      ：更新 title / inputFormat / outputFormat / constraints
  - statement.en.md：英文原文备份

用法：
  python scripts/translate_statements.py --dir data/problems-apps-300
  python scripts/translate_statements.py --dir data/problems-apps-300 --force --workers 6
"""

import argparse
import json
import re
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

MARKER = "<!-- translated:zh -->"
DEFAULT_ENV = r"C:\Users\曹雨秋\.agents\skills\claude-vision-skill\.env"

SYSTEM_PROMPT = """你是算法竞赛题目本地化专家。把英文题面转成简体中文，并严格按下面的分段格式输出（不要 JSON、不要代码围栏、不要任何额外解释）：
<TITLE>中文标题</TITLE>
<DESCRIPTION>题目描述</DESCRIPTION>
<INPUT>输入格式</INPUT>
<OUTPUT>输出格式</OUTPUT>
<CONSTRAINTS>数据范围与提示</CONSTRAINTS>

规则：
1. 数学公式必须转成可直接阅读的纯文本，去掉 $ 与反斜杠命令。例如：$3 \\le n \\le 2 \\cdot 10^5$ 写成 3 ≤ n ≤ 2 × 10^5；$a_i$ 写成 a_i；$\\mathcal{O}(n)$ 写成 O(n)；$10^9+7$ 写成 10^9+7；$\\lfloor x \\rfloor$ 写成 ⌊x⌋。使用 ≤ ≥ ≠ × · ⌈ ⌉ ⌊ ⌋ 等符号。
2. 不要输出样例输入/输出数据（框架会单独展示样例）。
3. 原文中的 -----Input----- / -----Output----- / -----Examples----- / -----Note----- 等分隔符不要保留，改写为对应字段。
4. 说明文字必须全部是简体中文；变量名、函数名、站点名（Codeforces、Kattis 等）保留英文。
5. title 用 8~20 字概括题意，不要包含站点编号。
6. constraints 写数据范围与必要的提示；原文 Note 的解释放在这里，并以“提示：”开头。
7. 必须完整输出上述 5 个标签，每个标签各出现一次，标签内部不要出现其他尖括号标签。
8. description 可包含多行，但请控制在 600 字以内，保留关键信息即可。
9. 各字段内容中不要使用英文双引号 "，需要引用时改用中文引号「」或“”。"""


def load_env(path):
    env = {}
    p = Path(path)
    if not p.exists():
        return env
    for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env[key.strip()] = value.strip().strip('"').strip("'")
    return env


def strip_sections(text):
    """去掉 APPS 的 -----Input----- 之类分隔行，保留正文。"""
    return re.sub(r"(?m)^\s*-{3,}\s*[A-Za-z ]{2,20}\s*-{3,}\s*$", "", text).strip()


def call_chat(base_url, api_key, model, text, timeout=180):
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": text},
        ],
        "temperature": 0.1,
        "max_tokens": 16000,
        "stream": False,
    }
    req = urllib.request.Request(
        base_url.rstrip("/") + "/chat/completions",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    return body["choices"][0]["message"]["content"].strip()


def parse_json_reply(reply):
    text = reply.strip()

    def grab(tag):
        match = re.search(rf"<{tag}>\s*(.*?)\s*</{tag}>", text, re.S | re.I)
        return match.group(1).strip() if match else ""

    data = {
        "title": grab("TITLE"),
        "description": grab("DESCRIPTION"),
        "inputFormat": grab("INPUT"),
        "outputFormat": grab("OUTPUT"),
        "constraints": grab("CONSTRAINTS"),
    }
    if data["description"]:
        return data

    # 兼容模型仍返回 JSON 的情况
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("回复中找不到分段标签或 JSON")
    data = json.loads(text[start:end + 1], strict=False)
    for key in ("title", "description", "inputFormat", "outputFormat", "constraints"):
        data.setdefault(key, "")
    if not data["description"].strip():
        raise ValueError("description 为空")
    return data


def looks_untranslated(text):
    """粗略判断是否残留大段英文散文（代码/变量名不算）。"""
    words = re.findall(r"[A-Za-z]{3,}", text)
    cjk = len(re.findall(r"[\u4e00-\u9fff]", text))
    return len(words) > 15 and cjk < len(words) * 2


def translate_one(dir_path: Path, base_url, api_key, model, force):
    statement = dir_path / "statement.md"
    meta_path = dir_path / "meta.json"
    if not statement.exists() or not meta_path.exists():
        return "fail: 缺少文件"
    current = statement.read_text(encoding="utf-8")
    if MARKER in current and not force:
        return "skip"

    backup = dir_path / "statement.en.md"
    if backup.exists():
        src_text = strip_sections(backup.read_text(encoding="utf-8"))
    else:
        src_text = strip_sections(current.replace(MARKER, ""))
        backup.write_text(src_text + "\n", encoding="utf-8")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    last_error = None
    for attempt in range(1, 4):
        try:
            data = parse_json_reply(call_chat(base_url, api_key, model, src_text))
            if looks_untranslated(data["description"]):
                raise ValueError("译文疑似仍为英文")
            statement.write_text(data["description"].strip() + "\n\n" + MARKER + "\n", encoding="utf-8")
            meta["title"] = data["title"].strip()[:128]
            meta["inputFormat"] = data["inputFormat"].strip()
            meta["outputFormat"] = data["outputFormat"].strip()
            meta["constraints"] = data["constraints"].strip()
            meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            return "ok"
        except Exception as ex:  # noqa: BLE001
            last_error = ex
            time.sleep(attempt * 2)
    return f"fail: {last_error}"


def main():
    parser = argparse.ArgumentParser(description="结构化翻译 APPS 题目为中文")
    parser.add_argument("--dir", required=True)
    parser.add_argument("--env", default=DEFAULT_ENV)
    parser.add_argument("--model", default="deepseek-chat")
    parser.add_argument("--workers", type=int, default=6)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()

    env = load_env(args.env)
    api_key = env.get("DASHSCOPE_API_KEY", "")
    base_url = env.get("DASHSCOPE_BASE_URL", "https://api.deepseek.com")
    if not api_key:
        print("缺少 API Key", file=sys.stderr)
        return 1

    root = Path(args.dir)
    targets = sorted([d for d in root.iterdir() if d.is_dir() and (d / "meta.json").exists()])
    if args.limit and args.limit > 0:
        targets = targets[: args.limit]
    if not targets:
        print("没有可处理的题目目录", file=sys.stderr)
        return 1

    print(f"待处理 {len(targets)} 题，模型 {args.model}，并发 {args.workers}")
    ok = skip = fail = 0
    failures = []
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        futures = {
            pool.submit(translate_one, d, base_url, api_key, args.model, args.force): d
            for d in targets
        }
        for index, future in enumerate(as_completed(futures), start=1):
            d = futures[future]
            try:
                result = future.result()
            except Exception as ex:  # noqa: BLE001
                result = f"fail: {ex}"
            if result == "ok":
                ok += 1
            elif result == "skip":
                skip += 1
            else:
                fail += 1
                failures.append((d.name, result))
                print(f"失败 {d.name}: {result}")
            if index % 10 == 0 or index == len(targets):
                print(f"进度 {index}/{len(targets)} 成功 {ok} 跳过 {skip} 失败 {fail}")

    if failures:
        print("\n失败列表：")
        for name, reason in failures:
            print(f"  {name}: {reason}")
        return 2
    print("全部完成")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
