#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 APPS 数据集转成 AlgoJudge 导入目录，并做三重去重：
  1. 原题 URL 已存在于数据库 source_url -> 跳过（最可靠，挡住同题异版本）
  2. 题面哈希已存在 -> 跳过
  3. 批次内标题或题面哈希重复 -> 只保留第一道

题号从 --start 起（默认 303000），带 --with-tests 全部测试点。

用法：
  python scripts/gen_apps_dedup.py --input data/apps/APPS --output data/problems-apps-new \\
      --start 303000 --target 0
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from apps_to_problems import (  # noqa: E402
    convert, question_hash, write_problem, iter_items, select_balanced,
)

DEFAULT_TEMPLATES = None  # placeholder, convert() uses its own
BACKUP_DIR = Path(__file__).resolve().parent.parent / "data" / "backups"


def norm_url(u):
    return (u or "").strip().rstrip("/").lower()


def load_url_blocklist():
    """返回 (exact_urls_set, normalized_url_set)。"""
    p = BACKUP_DIR / "db_urls.txt"
    exact, norm = set(), set()
    if not p.exists():
        return exact, norm
    for line in p.read_text(encoding="utf-8", errors="replace").splitlines():
        u = line.strip()
        if u:
            exact.add(u)
            norm.add(norm_url(u))
    return exact, norm


def load_hash_blocklist():
    p = BACKUP_DIR / "existing_question_hashes.txt"
    if not p.exists():
        return set()
    return set(p.read_text(encoding="utf-8").split())


def load_blocklist(path: Path):
    titles = set()
    if not path.exists():
        return titles
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = line.strip()
        if line:
            titles.add(line)
    return titles


def main():
    try:
        sys.set_int_max_str_digits(2_000_000)
    except AttributeError:
        pass
    parser = argparse.ArgumentParser(description="Convert APPS to AlgoJudge dirs with dedup")
    parser.add_argument("--input", required=True, help="APPS 解压根目录（含 train/test）")
    parser.add_argument("--output", default="data/problems-apps-new")
    parser.add_argument("--blocklist", default="data/backups/existing_titles.txt",
                        help="数据库现有标题列表，每行一个")
    parser.add_argument("--start", type=int, default=303000)
    parser.add_argument("--target", type=int, default=4500, help="目标转换题量，0 表示全部可用")
    parser.add_argument("--max-tests", type=int, default=30, help="每题最多保留测试用例数")
    parser.add_argument("--balanced", action="store_true", help="按难度三等分抽样")
    parser.add_argument("--split", choices=["test", "train", "all"], default="all")
    args = parser.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.output)
    out_path.mkdir(parents=True, exist_ok=True)

    db_titles = load_blocklist(Path(args.blocklist))
    db_urls_exact, db_urls_norm = load_url_blocklist()
    db_hashes = load_hash_blocklist()
    print(f"数据库现有：标题 {len(db_titles)} / URL {len(db_urls_exact)} / 题面哈希 {len(db_hashes)}")

    seen_titles = set(db_titles)
    seen_hashes = set(db_hashes)
    converted = 0
    skipped_db_url = 0
    skipped_db_hash = 0
    skipped_db_title = 0
    skipped_batch_dup = 0
    skipped_bad = 0
    manifest = []  # (problem_no, url, en_title)

    def handle_item(item, index):
        nonlocal converted, skipped_db_url, skipped_db_hash, skipped_db_title, skipped_batch_dup, skipped_bad
        title_src = item.get("question") or ""
        url = item.get("url") or item.get("source") or ""
        from apps_to_problems import make_title
        title = make_title(title_src, index, url, item.get("problem_id"))[:128]
        qhash = question_hash(title_src)
        # 1) URL 命中库内 -> 同一道题（含翻译版），跳过
        if url and (url.strip() in db_urls_exact or norm_url(url) in db_urls_norm):
            skipped_db_url += 1
            return
        # 2) 题面哈希命中库内 -> 跳过
        if qhash in db_hashes:
            skipped_db_hash += 1
            return
        if title in seen_titles:
            skipped_db_title += 1
            return
        if qhash in seen_hashes:
            skipped_batch_dup += 1
            return
        problem_no = args.start + converted
        payload, reason = convert(item, index, problem_no, args.max_tests, "PUBLISHED")
        if payload is None:
            skipped_bad += 1
            return
        # convert 重新生成了 title，再校验一次
        final_title = payload["meta"]["title"]
        if final_title in seen_titles:
            skipped_db_title += 1
            return
        seen_titles.add(final_title)
        seen_hashes.add(qhash)
        slug = f"apps-{problem_no}"
        write_problem(out_path, slug, payload, with_tests=True)
        manifest.append({"problem_no": problem_no, "slug": slug, "url": url, "en_title": final_title})
        converted += 1
        if converted % 50 == 0:
            print(f"已转换 {converted} 道... (跳过 URL {skipped_db_url}，标题 {skipped_db_title}，批次重复 {skipped_batch_dup})")

    splits = ["test", "train"] if args.split == "all" else [args.split]
    scanned = 0
    for split in splits:
        base = in_path / split if (in_path / split).is_dir() else in_path
        if args.balanced:
            items = select_balanced(in_path, split, 0, False) if False else []
        # 直接遍历，不去重预筛选（去重在 handle_item）
        for item in iter_items(base, 0, split):
            scanned += 1
            handle_item(item, scanned)
            if args.target and args.target > 0 and converted >= args.target:
                break
        if args.target and args.target > 0 and converted >= args.target:
            break

    # 写清单，便于翻译后核对与追溯
    manifest_path = BACKUP_DIR / "apps_new_manifest.jsonl"
    with manifest_path.open("w", encoding="utf-8") as f:
        for m in manifest:
            f.write(json.dumps(m, ensure_ascii=False) + "\n")
    print(f"完成：扫描 {scanned} 道，转换 {converted} 道，输出 {out_path.resolve()}")
    print(f"  跳过：库内同 URL {skipped_db_url}，库内同哈希 {skipped_db_hash}，"
          f"库内同标题 {skipped_db_title}，批次重复 {skipped_batch_dup}，数据损坏 {skipped_bad}")
    print(f"  题号范围：{args.start} .. {args.start + converted - 1}")
    print(f"  清单 -> {manifest_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
