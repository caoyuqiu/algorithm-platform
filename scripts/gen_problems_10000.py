"""生成 3906 道可判题题目：写入测试用例文件 + 生成导入 SQL。

用法：python scripts/gen_problems_10000.py
输出：data/testcases/<problem_id>/... 与 scripts/out/problems_10000.sql
"""
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gen_types_a import TYPES_A  # noqa: E402
from gen_types_b import TYPES_B  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TC_ROOT = ROOT / "data" / "testcases"
OUT_DIR = ROOT / "scripts" / "out"

TYPES = TYPES_A + TYPES_B
PER_TYPE = 63
CASES = 10
START_NO = 10001
START_ID = 20000

LIMITS = {
    "EASY": (1000, 256),
    "MEDIUM": (1500, 256),
    "HARD": (2000, 512),
}

RANGE_TEXT = {
    "EASY": "数据规模较小，1 ≤ n ≤ 100，保证答案在常规整数范围内。",
    "MEDIUM": "1 ≤ n ≤ 10^4，请在 O(n log n) 以内完成。",
    "HARD": "1 ≤ n ≤ 2×10^5，请注意时间复杂度与常数优化。",
}

NEW_CATEGORIES = [
    (36, "图论", 30, 9),
    (37, "最短路径", 30, 10),
    (38, "拓扑排序", 30, 11),
    (39, "最小生成树", 30, 12),
    (40, "双指针", 30, 13),
    (41, "回溯", 30, 14),
    (42, "堆与优先队列", 31, 5),
    (43, "单调栈", 31, 6),
    (44, "单调队列", 31, 7),
    (45, "线段树与树状数组", 31, 8),
]


def esc(value):
    if value is None:
        return "NULL"
    s = str(value).replace("\\", "\\\\").replace("'", "''")
    return f"'{s}'"


def scale_for(diff, idx):
    if diff == "EASY":
        return 20 + (idx % 5) * 12
    if diff == "MEDIUM":
        return 120 + (idx % 6) * 120
    return 400 + (idx % 5) * 220


def build_description(t, diff):
    return t["desc"]


def main():
    TC_ROOT.mkdir(parents=True, exist_ok=True)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261205)

    sql = [
        "SET NAMES utf8mb4;",
        "START TRANSACTION;",
    ]
    for cid, name, parent, order in NEW_CATEGORIES:
        sql.append(
            "INSERT INTO problem_categories (id, name, parent_id, sort_order) VALUES "
            f"({cid}, {esc(name)}, {parent}, {order}) "
            "ON DUPLICATE KEY UPDATE name = VALUES(name);"
        )

    problem_no = START_NO
    problem_id = START_ID
    total_problems = 0
    total_cases = 0
    skipped = 0

    for t in TYPES:
        diff = t["difficulty"]
        time_ms, mem_mb = LIMITS[diff]
        for idx in range(PER_TYPE):
            pid = problem_id
            pno = problem_no
            problem_id += 1
            problem_no += 1

            cases = []
            for case_i in range(CASES):
                if case_i == 0:
                    scale = max(2, scale_for(diff, idx) // 4)
                elif case_i == 1:
                    scale = 2
                else:
                    scale = scale_for(diff, idx) + rng.randint(0, 40)
                try:
                    inp = t["gen"](rng, scale)
                    out = t["solve"](inp)
                except Exception:
                    skipped += 1
                    continue
                if inp is None or out is None:
                    skipped += 1
                    continue
                if not inp.endswith("\n"):
                    inp += "\n"
                if not out.endswith("\n"):
                    out += "\n"
                cases.append((inp, out))

            if len(cases) < 3:
                skipped += 1
                problem_id -= 1
                problem_no -= 1
                continue

            folder = TC_ROOT / str(pid)
            folder.mkdir(parents=True, exist_ok=True)
            for i, (inp, out) in enumerate(cases, start=1):
                name = f"{i:03d}"
                (folder / f"{name}.in").write_text(inp, encoding="utf-8", newline="\n")
                (folder / f"{name}.out").write_text(out, encoding="utf-8", newline="\n")
                sql.append(
                    "INSERT INTO problem_testcases "
                    "(problem_id, input_path, output_path, input_size, output_size, score, sort_order) VALUES "
                    f"({pid}, {esc(f'{pid}/{name}.in')}, {esc(f'{pid}/{name}.out')}, "
                    f"{len(inp.encode('utf-8'))}, {len(out.encode('utf-8'))}, 10, {i - 1});"
                )
                total_cases += 1

            tier = "小规模" if idx < 21 else ("中规模" if idx < 42 else "大规模")
            title = f"{t['title']}（{tier}）"
            desc = build_description(t, diff)
            sql.append(
                "INSERT INTO problems "
                "(id, problem_no, title, difficulty, category, subcategory, description, "
                "input_format, output_format, constraints, time_limit_ms, memory_limit_mb, "
                "scoring_mode, checker_type, source, status) VALUES ("
                f"{pid}, {pno}, {esc(title)}, {esc(diff)}, {esc(t['category'])}, {esc(t['subcategory'])}, "
                f"{esc(desc)}, {esc(t['input_format'])}, {esc(t['output_format'])}, {esc(RANGE_TEXT[diff])}, "
                f"{time_ms}, {mem_mb}, 'ACM', 'TOKEN', 'AlgoJudge 扩充题库', 'PUBLISHED');"
            )

            sample_in, sample_out = cases[0]
            sql.append(
                "INSERT INTO problem_samples (problem_id, input, output, explanation, sort_order) VALUES "
                f"({pid}, {esc(sample_in.rstrip())}, {esc(sample_out.rstrip())}, {esc('按题意计算即可。')}, 0);"
            )
            total_problems += 1

    sql.append("COMMIT;")
    out_file = OUT_DIR / "problems_10000.sql"
    out_file.write_text("\n".join(sql), encoding="utf-8", newline="\n")

    print(f"problems={total_problems} cases={total_cases} skipped={skipped}")
    print(f"problem_no={START_NO}..{problem_no - 1} id={START_ID}..{problem_id - 1}")
    print(f"sql={out_file} size={out_file.stat().st_size / 1024 / 1024:.1f}MB")


if __name__ == "__main__":
    main()
