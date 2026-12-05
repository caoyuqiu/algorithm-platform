#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
把 APPS 数据集转换成 AlgoJudge 的题目导入目录。

用法：
  # 官方 APPS.tar.gz 解压后的目录（推荐）
  python scripts/apps_to_problems.py --input data/apps/APPS/test --output data/problems --limit 20

  # HuggingFace 导出的 JSON / JSONL
  python scripts/apps_to_problems.py --input data/apps/test.json --output data/problems --limit 20

输出结构：
  data/problems/apps-200001/
    meta.json
    statement.md

生成完成后运行：
  cd backend
  mvn -pl algojudge-server -am spring-boot:run \
    -Dspring-boot.run.arguments="--import-problems=../data/problems"
"""

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

DIFFICULTY_MAP = {
    "introductory": "EASY",
    "interview": "MEDIUM",
    "competition": "HARD",
}

DEFAULT_TEMPLATES = {
    "C": "#include <stdio.h>\n\nint main(void) {\n    // TODO: 读取输入并输出结果\n    return 0;\n}\n",
    "CPP": "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    // TODO: 读取输入并输出结果\n    return 0;\n}\n",
    "JAVA": "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        // TODO: 读取输入并输出结果\n    }\n}\n",
    "PYTHON": "import sys\n\n\ndef main():\n    data = sys.stdin.read().split()\n    # TODO: 读取输入并输出结果\n\n\nif __name__ == \"__main__\":\n    main()\n",
}


def parse_input_output(raw):
    """APPS 的 input_output 是 JSON 字符串，部分样本可能损坏，损坏时返回空列表。"""
    if raw is None:
        return []
    if isinstance(raw, str):
        try:
            data = json.loads(raw)
        except (json.JSONDecodeError, TypeError):
            return []
    elif isinstance(raw, dict):
        data = raw
    else:
        return []
    inputs = data.get("inputs") or []
    outputs = data.get("outputs") or []
    return list(zip(inputs, outputs))


def as_text(value):
    if isinstance(value, str):
        text = value
    else:
        text = json.dumps(value, ensure_ascii=False)
    return text if text.endswith("\n") else text + "\n"


def make_title(question, index, url, problem_id):
    match = re.search(r"codeforces\.com/problemset/problem/(\d+)/([A-Za-z0-9]+)", url or "")
    if match:
        return f"Codeforces {match.group(1)}{match.group(2).upper()}"

    match = re.search(r"atcoder\.jp/contests/[^/]+/tasks/([^/?#]+)", url or "")
    if match:
        return f"AtCoder {match.group(1)}"

    match = re.search(r"open\.kattis\.com/problems/([^/?#]+)", url or "")
    if match:
        return f"Kattis {match.group(1)}"

    text = re.sub(r"\s+", " ", question).strip()
    if text:
        first_sentence = re.split(r"(?<=[.!?])\s", text, maxsplit=1)[0].strip()
        return first_sentence[:80] + ("…" if len(first_sentence) > 80 else "")
    return f"APPS {problem_id or index}"


def read_json_file(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def dir_sort_key(path: Path):
    name = path.name
    return (0, int(name)) if name.isdigit() else (1, name)


def detect_source_tag(url):
    """从题目来源 URL 推断站点标签，便于题库按来源筛选。"""
    url = url or ""
    if "codeforces.com" in url:
        return "Codeforces"
    if "atcoder.jp" in url:
        return "AtCoder"
    if "kattis" in url:
        return "Kattis"
    if "codechef.com" in url:
        return "CodeChef"
    if "hackerrank.com" in url:
        return "HackerRank"
    return "APPS"


def classify(question):
    """按题干关键词粗分到两级分类，尽量贴近入门题的实际考点。"""
    text = " " + re.sub(r"\s+", " ", (question or "").lower()) + " "

    if any(word in text for word in ("stack", "queue", "bracket", "parenthes")):
        return "数据结构", "栈与队列"
    if "binary search tree" in text:
        return "数据结构", "二叉树"
    if "binary search" in text:
        return "基础算法", "二分查找"
    if "binary tree" in text or ("tree" in text and ("root" in text or "leaf" in text or "node" in text)):
        return "数据结构", "二叉树"
    if "hash" in text or "dictionary" in text or "frequency" in text:
        return "数据结构", "哈希表"
    if "linked list" in text:
        return "数据结构", "链表"
    if "breadth" in text or " bfs " in text:
        return "搜索算法", "广度优先搜索"
    if "depth-first" in text or " dfs " in text or "backtrack" in text:
        return "搜索算法", "深度优先搜索"
    if "knapsack" in text or "backpack" in text:
        return "动态规划", "背包问题"
    if "dynamic programming" in text or "subsequence" in text or " dp " in text:
        return "动态规划", "线性动态规划"
    if any(word in text for word in ("prime", "divisor", "gcd", "greatest common", "least common",
                                     "lcm", "modulo", "factor", "coprime")):
        return "数学", "数论"
    if any(word in text for word in ("binary representation", "binary digit", "bitwise", "xor",
                                     "bits", "base 2")):
        return "数学", "进制与位运算"
    if any(word in text for word in ("combination", "permutation", "factorial", "binomial")):
        return "数学", "组合数学"
    if "substring" in text or ("pattern" in text and "string" in text):
        return "字符串算法", "字符串匹配"
    if any(word in text for word in ("sort", "ascending", "descending", "ordered")):
        return "基础算法", "排序"
    if "greedy" in text or "minimum number of" in text or "maximum number of" in text:
        return "基础算法", "贪心"
    if "prefix sum" in text:
        return "基础算法", "前缀和与差分"
    if "fibonacci" in text or "recurrence" in text:
        return "基础算法", "递推"
    if any(word in text for word in ("string", "word", "character", "letter", "palindrome", "vowel")):
        return "程序设计入门", "字符串"
    if any(word in text for word in ("array", "list", "sequence", "elements")):
        return "程序设计入门", "数组"
    if any(word in text for word in ("loop", "repeat", "iterate", "for each")):
        return "程序设计入门", "循环结构"
    if any(word in text for word in (" if ", "condition", "greater", "less than", "positive",
                                     "negative", "even", "odd", "divisible")):
        return "程序设计入门", "条件分支"
    if "print" in text and len(text) < 600:
        return "程序设计入门", "输入和输出"
    if any(word in text for word in ("sum", "calculate", "compute", "multiply", "average")):
        return "程序设计入门", "变量与运算"
    return "基础算法", "模拟"


def question_hash(question):
    return hashlib.sha1(re.sub(r"\s+", " ", (question or "").strip()).encode("utf-8")).hexdigest()


def even_sample(items, count):
    """等间隔抽样，避免只取到相邻编号的题。"""
    if count <= 0 or not items:
        return []
    if count >= len(items):
        return list(items)
    step = len(items) / count
    return [items[int(i * step)] for i in range(count)]


def select_balanced(root: Path, split: str, count: int, skip_starter: bool):
    """按难度三等分抽样：introductory/interview/competition 各占 1/3。"""
    base = root / split if (root / split).is_dir() else root
    buckets = {"introductory": [], "interview": [], "competition": []}
    for item in iter_items(base, 0, split):
        if skip_starter and (item.get("starter_code") or "").strip():
            continue
        key = (item.get("difficulty") or "").strip().lower()
        if key in buckets:
            buckets[key].append(item)

    per_bucket = count // 3
    remainder = count - per_bucket * 3
    order = ["introductory", "interview", "competition"]
    selected = []
    for idx, key in enumerate(order):
        want = per_bucket + (1 if idx < remainder else 0)
        selected.extend(even_sample(buckets[key], want))
    return selected


def iter_problem_directory(path: Path, split: str, limit: int):
    """兼容官方 APPS.tar.gz 的目录结构：APPS/test/<id>/question.txt 等。"""
    root = path
    if (root / split).is_dir():
        root = root / split
    elif (root / "test").is_dir():
        root = root / "test"

    dirs = sorted((item for item in root.iterdir() if item.is_dir()), key=dir_sort_key)
    for index, directory in enumerate(dirs):
        if limit and limit > 0 and index >= limit:
            return
        question_file = directory / "question.txt"
        io_file = directory / "input_output.json"
        if not question_file.exists() or not io_file.exists():
            continue
        question = question_file.read_text(encoding="utf-8", errors="replace").strip()
        input_output = read_json_file(io_file)
        metadata = read_json_file(directory / "metadata.json") or {}
        starter_file = directory / "starter_code.py"
        starter_code = starter_file.read_text(encoding="utf-8", errors="replace") if starter_file.exists() else ""
        yield {
            "question": question,
            "input_output": input_output,
            "difficulty": metadata.get("difficulty"),
            "starter_code": starter_code,
            "url": metadata.get("url"),
            "source": metadata.get("source"),
            "problem_id": directory.name,
        }


def iter_items(path, limit, split="test"):
    if path.is_dir():
        yield from iter_problem_directory(path, split, limit)
        return

    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        with path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                yield json.loads(line)
                if limit and limit > 0:
                    limit -= 1
                    if limit == 0:
                        return
        return

    with path.open("r", encoding="utf-8") as handle:
        data = json.load(handle)
    if isinstance(data, dict):
        # 兼容 {"tests": [...]} 之类的包装结构
        for key in ("test", "tests", "problems", "data"):
            if isinstance(data.get(key), list):
                data = data[key]
                break
    if not isinstance(data, list):
        raise ValueError("输入文件不是题目数组，无法转换")

    for item in data[: limit if limit and limit > 0 else None]:
        yield item


def convert(item, index, problem_no, max_tests=0, status="DRAFT"):
    question = (item.get("question") or "").strip()
    if not question:
        return None, "缺少 question"

    pairs = parse_input_output(item.get("input_output"))
    if not pairs:
        return None, "没有可用的样例输入输出"
    if max_tests and max_tests > 0:
        pairs = pairs[:max_tests]

    samples = []
    for test_input, test_output in pairs[:3]:
        samples.append({
            "input": as_text(test_input),
            "output": as_text(test_output),
            "explanation": "",
        })

    difficulty = DIFFICULTY_MAP.get((item.get("difficulty") or "").strip().lower(), "MEDIUM")
    url = item.get("url") or item.get("source") or "https://github.com/hendrycks/apps"
    title = make_title(question, index, url, item.get("problem_id"))[:128]
    starter = (item.get("starter_code") or "").strip()
    templates = dict(DEFAULT_TEMPLATES)
    if starter:
        templates["PYTHON"] = starter if starter.endswith("\n") else starter + "\n"
    tags = ["APPS"]
    source_tag = detect_source_tag(url)
    if source_tag not in tags:
        tags.append(source_tag)
    category, subcategory = classify(question)
    meta = {
        "problemNo": problem_no,
        "title": title,
        "difficulty": difficulty,
        "category": category,
        "subcategory": subcategory,
        "inputFormat": "",
        "outputFormat": "",
        "constraints": "",
        "expectedComplexity": None,
        "status": status,
        "timeLimitMs": 1000,
        "memoryLimitMb": 256,
        "source": "APPS",
        "license": "MIT (dataset framework)",
        "sourceUrl": url,
        "tags": tags,
        "samples": samples,
        "templates": templates,
    }
    return {"meta": meta, "statement": question + "\n", "pairs": pairs}, None


def write_problem(output: Path, slug: str, payload, with_tests=False):
    directory = output / slug
    directory.mkdir(parents=True, exist_ok=True)
    payload["meta"]["testCount"] = len(payload["pairs"])
    (directory / "meta.json").write_text(
        json.dumps(payload["meta"], ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    (directory / "statement.md").write_text(payload["statement"], encoding="utf-8")

    if with_tests:
        tests_dir = directory / "tests"
        if tests_dir.exists():
            for child in tests_dir.iterdir():
                if child.is_file():
                    child.unlink()
        tests_dir.mkdir(parents=True, exist_ok=True)
        for index, (test_input, test_output) in enumerate(payload["pairs"], start=1):
            (tests_dir / f"{index:03d}.in").write_text(as_text(test_input), encoding="utf-8")
            (tests_dir / f"{index:03d}.out").write_text(as_text(test_output), encoding="utf-8")


def load_existing_hashes(directory: Path):
    """读取已导入题库目录的英文题面，避免重复导入同一道题。"""
    hashes = set()
    if not directory.is_dir():
        return hashes
    for child in directory.iterdir():
        if not child.is_dir():
            continue
        source = child / "statement.en.md"
        if not source.exists():
            source = child / "statement.md"
        if not source.exists():
            continue
        text = source.read_text(encoding="utf-8", errors="replace")
        text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
        hashes.add(question_hash(text))
    return hashes


def main():
    try:
        sys.set_int_max_str_digits(2_000_000)
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Convert APPS JSON to AlgoJudge import directories")
    parser.add_argument("--input", required=True, help="APPS 的 test/ 目录、解压目录，或 JSON/JSONL 文件")
    parser.add_argument("--output", default="data/problems", help="输出目录")
    parser.add_argument("--split", choices=["test", "train"], default="test", help="目录模式下使用哪个 split")
    parser.add_argument("--limit", type=int, default=20, help="最多转换多少道题，0 表示全部")
    parser.add_argument("--balanced", type=int, default=0,
                        help="按难度三等分抽样 N 道题（优先于 --limit）")
    parser.add_argument("--skip-starter", action="store_true",
                        help="跳过带 starter_code 的函数签名题（标准 IO 判题不适用）")
    parser.add_argument("--max-tests", type=int, default=0, help="每题最多保留多少组测试用例，0 表示全部")
    parser.add_argument("--status", choices=["DRAFT", "PUBLISHED"], default="DRAFT", help="导入后的题目状态")
    parser.add_argument("--start", type=int, default=200001, help="起始题号")
    parser.add_argument("--with-tests", action="store_true", help="把全部输入输出对写入 tests/，供判题使用")
    parser.add_argument("--difficulty", choices=["introductory", "interview", "competition"],
                        help="只转换指定难度的题目")
    parser.add_argument("--exclude-dir", default="", help="跳过与该目录中已存在题目重复的题目")
    args = parser.parse_args()

    input_path = Path(args.input)
    output = Path(args.output)
    if not input_path.exists():
        print(f"输入文件不存在: {input_path}", file=sys.stderr)
        return 1

    excluded = load_existing_hashes(Path(args.exclude_dir)) if args.exclude_dir else set()
    if excluded:
        print(f"排除已存在题目 {len(excluded)} 道")

    if args.balanced and args.balanced > 0:
        items = select_balanced(input_path, args.split, args.balanced, args.skip_starter)
        print(f"难度均衡抽样：{len(items)} 道")
    else:
        items = []
        scanned = 0
        for item in iter_items(input_path, 0, args.split):
            scanned += 1
            if args.difficulty and (item.get("difficulty") or "").strip().lower() != args.difficulty:
                continue
            if args.skip_starter and (item.get("starter_code") or "").strip():
                continue
            if excluded and question_hash(item.get("question")) in excluded:
                continue
            items.append(item)
            if args.limit and args.limit > 0 and len(items) >= args.limit:
                break
        print(f"筛选完成：扫描 {scanned} 道，保留 {len(items)} 道")

    if excluded:
        items = [item for item in items if question_hash(item.get("question")) not in excluded]

    converted = 0
    skipped = 0
    for index, item in enumerate(items):
        problem_no = args.start + converted
        payload, reason = convert(item, index, problem_no, args.max_tests, args.status)
        if payload is None:
            skipped += 1
            print(f"跳过第 {index + 1} 条：{reason}")
            continue
        slug = f"apps-{problem_no}"
        write_problem(output, slug, payload, args.with_tests)
        converted += 1
        if converted % 10 == 0:
            print(f"已转换 {converted} 道...")

    print(f"完成：转换 {converted} 道，跳过 {skipped} 道，输出目录 {output.resolve()}")
    print("接下来执行导入：")
    print("  cd backend && mvn -pl algojudge-server -am spring-boot:run "
          "-Dspring-boot.run.arguments=\"--import-problems=../data/problems\"")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
