#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成语法向基础题（约 340 个题型 × 3 个难度梯度 ≈ 1020 道）。

每个题型输出 3 道题（基础 / 进阶 / 挑战），每道题 10 组测试数据。
输出结构：
  data/problems-syntax-1020/syntax-300964/
    meta.json          题目元数据
    statement.md       中文题面
    tests/001.in|out   10 组测试数据（前 3 组同时作为公开样例）
    （输出根目录另有 _manifest.json，供校验脚本使用，不会被导入器读取）

用法：
  python scripts/gen_syntax_problems.py
  python scripts/gen_syntax_problems.py --verify
"""

import argparse
import json
import math
import random
import zlib
from pathlib import Path

LEVEL_NAMES = ["基础", "进阶", "挑战"]
LEVEL_DIFFICULTY = ["EASY", "EASY", "MEDIUM"]
TEST_COUNT = 10

TEMPLATES = {
    "C": "#include <stdio.h>\n\nint main(void) {\n    // TODO: 读取输入并输出结果\n    return 0;\n}\n",
    "CPP": "#include <bits/stdc++.h>\nusing namespace std;\n\nint main() {\n    // TODO: 读取输入并输出结果\n    return 0;\n}\n",
    "JAVA": "import java.util.*;\n\npublic class Main {\n    public static void main(String[] args) {\n        Scanner sc = new Scanner(System.in);\n        // TODO: 读取输入并输出结果\n    }\n}\n",
    "PYTHON": "import sys\n\n\ndef main():\n    data = sys.stdin.read().split()\n    # TODO: 读取输入并输出结果\n\n\nif __name__ == \"__main__\":\n    main()\n",
}

CATEGORIES = {
    "程序设计入门": ["变量与运算", "条件分支", "循环结构", "数组", "字符串", "函数与递归", "打印图形", "输入和输出"],
    "基础算法": ["枚举", "模拟", "排序", "二分查找", "贪心", "递推", "前缀和与差分"],
    "数据结构": ["栈与队列", "哈希表", "链表", "二叉树"],
    "字符串算法": ["字符串匹配", "字符串处理"],
    "搜索算法": ["深度优先搜索", "广度优先搜索"],
    "动态规划": ["线性动态规划", "背包问题"],
    "数学": ["组合数学", "进制与位运算", "数论"],
}

FAMILIES = []


def fam(key, title, cat, sub, desc, inf, outf, eng, params, cx="O(1)"):
    assert cat in CATEGORIES, cat
    assert sub in CATEGORIES[cat], (cat, sub)
    FAMILIES.append({
        "key": key, "title": title, "cat": cat, "sub": sub,
        "desc": desc, "inf": inf, "outf": outf,
        "engine": eng, "params": params, "cx": cx,
    })


def nt(v):
    for exp, text in ((9, "10^9"), (6, "10^6"), (5, "10^5"), (4, "10^4")):
        if v == 10 ** exp:
            return text
        if v == -(10 ** exp):
            return "-" + text
    return str(v)


def span(lo, hi):
    return f"{nt(lo)} ≤ x ≤ {nt(hi)}"


def join_ints(values):
    return " ".join(str(v) for v in values)


def word(rng, lo, hi, alphabet="abcdefghijklmnopqrstuvwxyz"):
    return "".join(rng.choice(alphabet) for _ in range(rng.randint(lo, hi)))


def sentence(rng, word_lo, word_hi, count_lo, count_hi):
    n = rng.randint(count_lo, count_hi)
    return " ".join(word(rng, word_lo, word_hi) for _ in range(n))


ENGINES = {}
CSTR = {}


def engine(name):
    def deco(fn):
        ENGINES[name] = fn
        return fn
    return deco


def cstr(name):
    def deco(fn):
        CSTR[name] = fn
        return fn
    return deco


# =====================================================================
# 1. 二元运算（binop）
# =====================================================================
BIN_SPEC = {
    "add": ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)]),
    "sub": ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)]),
    "mul": ([(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)], [(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)]),
    "div": ([(0, 100), (0, 10 ** 6), (0, 10 ** 9)], [(1, 9), (1, 999), (1, 10 ** 5)]),
    "mod": ([(0, 100), (0, 10 ** 6), (0, 10 ** 9)], [(1, 9), (1, 999), (1, 10 ** 5)]),
    "pow": ([(0, 9), (0, 20), (0, 30)], [(1, 3), (1, 4), (1, 5)]),
    "absdiff": ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)]),
    "sumprod": ([(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)], [(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)]),
    "divmod": ([(0, 100), (0, 10 ** 6), (0, 10 ** 9)], [(1, 9), (1, 999), (1, 10 ** 5)]),
    "avg2": ([(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)], [(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)]),
    "max2": ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)]),
    "min2": ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)]),
    "sqsum": ([(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)], [(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)]),
    "cubesum": ([(0, 99), (-999, 999), (-10 ** 4, 10 ** 4)], [(0, 99), (-999, 999), (-10 ** 4, 10 ** 4)]),
    "sumavg": ([(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)], [(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)]),
    "deltasq": ([(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)], [(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)]),
    "maxsq": ([(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)], [(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)]),
    "intavg": ([(0, 100), (0, 10 ** 6), (0, 10 ** 9)], [(0, 100), (0, 10 ** 6), (0, 10 ** 9)]),
    "sumpow": ([(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)], [(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)]),
    "absprod": ([(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)], [(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)]),
}

BIN_OPS = [
    ("add2", "两数求和", "输入两个整数 a 和 b，输出它们的和。",
     "输出一个整数，表示 a + b。", "add"),
    ("sub2", "两数求差", "输入两个整数 a 和 b，输出 a 减 b 的结果。",
     "输出一个整数，表示 a − b。", "sub"),
    ("mul2", "两数求积", "输入两个整数 a 和 b，输出它们的乘积。",
     "输出一个整数，表示 a × b。", "mul"),
    ("div2", "两数整除", "输入两个整数 a 和 b（b 大于 0），输出 a 除以 b 的整数商。"
     "这里的除法是整除，即只保留商的整数部分（向下取整）。",
     "输出一个整数，表示 a ÷ b 的整数商。", "div"),
    ("mod2", "两数取余", "输入两个整数 a 和 b（b 大于 0），输出 a 除以 b 的余数。",
     "输出一个整数，表示 a mod b 的结果。", "mod"),
    ("pow2", "两数乘方", "输入两个整数 a 和 b，计算 a 的 b 次方（b 至少为 1）。",
     "输出一个整数，表示 a^b。", "pow"),
    ("absdiff2", "两数之差的绝对值", "输入两个整数 a 和 b，输出它们之差的绝对值。",
     "输出一个整数，表示 |a − b|。", "absdiff"),
    ("sumprod2", "两数之和与积", "输入两个整数 a 和 b，输出它们的和与积，先输出和再输出积，用空格分隔。",
     "输出两个整数，依次为 a + b 和 a × b，用空格分隔。", "sumprod"),
    ("divmod2", "两数的商与余数", "输入两个整数 a 和 b（b 大于 0），输出 a 除以 b 的整数商和余数。",
     "输出两个整数，依次为整数商和余数，用空格分隔。", "divmod"),
    ("avg2", "两数的平均值", "输入两个整数 a 和 b，输出它们的平均值，保留两位小数。",
     "输出一个实数，表示平均值，保留两位小数。", "avg2"),
    ("max2", "两数中的较大值", "输入两个整数 a 和 b，输出其中较大的那个数。",
     "输出一个整数，表示 a 和 b 中的较大值。", "max2"),
    ("min2", "两数中的较小值", "输入两个整数 a 和 b，输出其中较小的那个数。",
     "输出一个整数，表示 a 和 b 中的较小值。", "min2"),
    ("sqsum2", "两数的平方和", "输入两个整数 a 和 b，输出 a 的平方与 b 的平方之和。",
     "输出一个整数，表示 a² + b²。", "sqsum"),
    ("cubesum2", "两数的立方和", "输入两个整数 a 和 b，输出 a 的立方与 b 的立方之和。",
     "输出一个整数，表示 a³ + b³。", "cubesum"),
    ("sumavg2", "两数的和与平均值", "输入两个整数 a 和 b，先输出它们的和，再输出它们的平均值（保留两位小数）。",
     "输出一个整数和一个实数，依次为 a + b 与 (a + b) / 2，平均值保留两位小数。", "sumavg"),
    ("deltasq2", "两数之差的平方", "输入两个整数 a 和 b，输出它们之差的平方。",
     "输出一个整数，表示 (a − b)²。", "deltasq"),
    ("maxsq2", "较大数的平方", "输入两个整数 a 和 b，输出其中较大数的平方。",
     "输出一个整数，表示较大数的平方。", "maxsq"),
    ("intavg2", "两数平均值的整数部分", "输入两个非负整数 a 和 b，输出它们平均值的整数部分（向下取整）。",
     "输出一个整数，表示 (a + b) ÷ 2 的整数部分。", "intavg"),
    ("sumpow2", "两数之和的平方", "输入两个整数 a 和 b，输出它们之和的平方。",
     "输出一个整数，表示 (a + b)²。", "sumpow"),
    ("absprod2", "两数乘积的绝对值", "输入两个整数 a 和 b，输出它们乘积的绝对值。",
     "输出一个整数，表示 |a × b|。", "absprod"),
]

BIN_OUT = {
    "add": lambda a, b: f"{a + b}",
    "sub": lambda a, b: f"{a - b}",
    "mul": lambda a, b: f"{a * b}",
    "div": lambda a, b: f"{a // b}",
    "mod": lambda a, b: f"{a % b}",
    "pow": lambda a, b: f"{a ** b}",
    "absdiff": lambda a, b: f"{abs(a - b)}",
    "sumprod": lambda a, b: f"{a + b} {a * b}",
    "divmod": lambda a, b: f"{a // b} {a % b}",
    "avg2": lambda a, b: f"{(a + b) / 2:.2f}",
    "max2": lambda a, b: f"{max(a, b)}",
    "min2": lambda a, b: f"{min(a, b)}",
    "sqsum": lambda a, b: f"{a * a + b * b}",
    "cubesum": lambda a, b: f"{a ** 3 + b ** 3}",
    "sumavg": lambda a, b: f"{a + b} {(a + b) / 2:.2f}",
    "deltasq": lambda a, b: f"{(a - b) ** 2}",
    "maxsq": lambda a, b: f"{max(a, b) ** 2}",
    "intavg": lambda a, b: f"{(a + b) // 2}",
    "sumpow": lambda a, b: f"{(a + b) ** 2}",
    "absprod": lambda a, b: f"{abs(a * b)}",
}


@engine("binop")
def gen_binop(level, rng, p):
    op = p["op"]
    (a_lo, a_hi), (b_lo, b_hi) = BIN_SPEC[op][0][level], BIN_SPEC[op][1][level]
    a = rng.randint(a_lo, a_hi)
    b = rng.randint(b_lo, b_hi)
    return f"{a} {b}\n", BIN_OUT[op](a, b) + "\n"


@cstr("binop")
def cstr_binop(level, p):
    op = p["op"]
    (a_lo, a_hi), (b_lo, b_hi) = BIN_SPEC[op][0][level], BIN_SPEC[op][1][level]
    return f"{nt(a_lo)} ≤ a ≤ {nt(a_hi)}，{nt(b_lo)} ≤ b ≤ {nt(b_hi)}"


for _key, _title, _desc, _outf, _op in BIN_OPS:
    fam(_key, _title, "程序设计入门", "变量与运算", _desc,
        "一行两个整数 a 和 b。", _outf, "binop", {"op": _op})


# =====================================================================
# 2. 三操作数运算（arith3）
# =====================================================================
ARITH3 = [
    ("add_mul3", "先加后乘", "(a + b) × c", lambda a, b, c: (a + b) * c, False, False),
    ("sub_mul3", "先减后乘", "(a − b) × c", lambda a, b, c: (a - b) * c, True, False),
    ("add_div3", "先加后整除", "(a + b) ÷ c", lambda a, b, c: (a + b) // c, False, True),
    ("mul_add3", "先乘后加", "a × b + c", lambda a, b, c: a * b + c, False, False),
    ("add_mod3", "先加后取余", "(a + b) 除以 c 的余数", lambda a, b, c: (a + b) % c, False, True),
    ("mul_div3", "先乘后整除", "(a × b) ÷ c", lambda a, b, c: (a * b) // c, False, True),
    ("sum3_double3", "三数之和的两倍", "(a + b + c) × 2", lambda a, b, c: (a + b + c) * 2, False, False),
    ("mul_sub3", "先乘后减", "a × b − c", lambda a, b, c: a * b - c, False, False),
    ("sub_div3", "先减后整除", "(a − b) ÷ c", lambda a, b, c: (a - b) // c, True, True),
    ("add_bc3", "加与乘的混合", "a + b × c", lambda a, b, c: a + b * c, False, False),
    ("diff_sq3", "平方差", "(a + b) × (a − b)", lambda a, b, c: (a + b) * (a - b), True, False),
    ("sum3_half3", "三数之和的一半", "(a + b + c) ÷ 2", lambda a, b, c: (a + b + c) // 2, False, False),
    ("mul3", "三数之积", "a × b × c", lambda a, b, c: a * b * c, False, False),
    ("sum3", "三数之和", "a + b + c", lambda a, b, c: a + b + c, False, False),
    ("sqsum3", "三数的平方和", "a² + b² + c²", lambda a, b, c: a * a + b * b + c * c, False, False),
    ("addmul3", "两组和相乘", "(a + b) × (b + c)", lambda a, b, c: (a + b) * (b + c), False, False),
]

ARITH3_RANGE = [(0, 9), (0, 100), (0, 1000)]
ARITH3_DIV = [(2, 9), (2, 99), (2, 999)]


@engine("arith3")
def gen_arith3(level, rng, p):
    item = next(x for x in ARITH3 if x[0] == p["f"])
    _, _, _, func, need_ge, has_div = item
    hi = ARITH3_RANGE[level][1]
    a = rng.randint(0, hi)
    b = rng.randint(0, hi)
    c = rng.randint(0, hi)
    if need_ge and a < b:
        a, b = b, a
    if has_div:
        c = rng.randint(*ARITH3_DIV[level])
    return f"{a} {b} {c}\n", f"{func(a, b, c)}\n"


@cstr("arith3")
def cstr_arith3(level, p):
    hi = ARITH3_RANGE[level][1]
    return f"0 ≤ a, b, c ≤ {nt(hi)}"


for _item in ARITH3:
    _key, _title, _expr, _, _, _has_div = _item
    _note = "其中 ÷ 表示整除，只保留商的整数部分。" if _has_div else ""
    fam(_key, _title, "程序设计入门", "变量与运算",
        f"输入三个整数 a、b、c，计算表达式 {_expr} 的值。{_note}",
        "一行三个整数 a、b、c。",
        f"输出一个整数，表示 {_expr} 的值。", "arith3", {"f": _key})


# =====================================================================
# 3. 数组统计（arrstat）
# =====================================================================
ARRAY_STATS = [
    ("sum", "数组求和", "求所有元素之和", "输出一个整数，表示所有元素之和。", None),
    ("product", "数组求积", "求所有元素的乘积", "输出一个整数，表示所有元素的乘积。", None),
    ("max", "数组最大值", "求最大的元素", "输出一个整数，表示最大的元素。", None),
    ("min", "数组最小值", "求最小的元素", "输出一个整数，表示最小的元素。", None),
    ("max_min", "数组最大值与最小值", "求最大和最小的元素", "输出两个整数，依次为最大值和最小值，用空格分隔。", None),
    ("avg2", "数组平均值", "求所有元素的平均值", "输出一个实数，表示平均值，保留两位小数。", None),
    ("count_even", "统计偶数个数", "统计其中偶数的个数", "输出一个整数，表示偶数的个数。", None),
    ("count_odd", "统计奇数个数", "统计其中奇数的个数", "输出一个整数，表示奇数的个数。", None),
    ("count_pos", "统计正数个数", "统计其中正数的个数", "输出一个整数，表示正数的个数。", None),
    ("count_neg", "统计负数个数", "统计其中负数的个数", "输出一个整数，表示负数的个数。", None),
    ("count_zero", "统计零的个数", "统计其中等于 0 的元素的个数", "输出一个整数，表示 0 的个数。", None),
    ("sum_even", "偶数之和", "求所有偶数之和", "输出一个整数，表示所有偶数之和。", None),
    ("sum_odd", "奇数之和", "求所有奇数之和", "输出一个整数，表示所有奇数之和。", None),
    ("sum_pos", "正数之和", "求所有正数之和", "输出一个整数，表示所有正数之和（若没有正数则输出 0）。", None),
    ("max_index", "最大值的位置", "找出最大值第一次出现的位置", "输出一个整数，表示最大值第一次出现的下标（下标从 1 开始）。", None),
    ("min_index", "最小值的位置", "找出最小值第一次出现的位置", "输出一个整数，表示最小值第一次出现的下标（下标从 1 开始）。", None),
    ("second_max", "第二大值", "求第二大的元素", "输出一个整数，表示把所有元素从大到小排序后的第 2 个元素。", None),
    ("second_min", "第二小值", "求第二小的元素", "输出一个整数，表示把所有元素从小到大排序后的第 2 个元素。", None),
    ("distinct", "不同元素的个数", "统计不同元素的个数", "输出一个整数，表示不同元素的个数。", None),
    ("abs_sum", "绝对值之和", "求所有元素绝对值之和", "输出一个整数，表示所有元素绝对值之和。", None),
    ("adj_abs_sum", "相邻差绝对值之和", "求相邻两个元素之差的绝对值之和", "输出一个整数，表示 |a1−a2|+|a2−a3|+…+|a(n−1)−an|。", None),
    ("span", "极差", "求最大值与最小值之差", "输出一个整数，表示最大值与最小值之差。", None),
    ("median", "中位数", "求中位数（n 为奇数）", "输出一个整数，表示排序后位于正中间的元素。", None),
    ("sort_asc", "升序排序", "把元素从小到大排序", "输出 n 个整数，为从小到大排序后的结果，用空格分隔。", None),
    ("sort_desc", "降序排序", "把元素从大到小排序", "输出 n 个整数，为从大到小排序后的结果，用空格分隔。", None),
    ("reverse", "逆序输出", "把元素按原顺序的逆序输出", "输出 n 个整数，为逆序后的结果，用空格分隔。", None),
    ("prefix_sum", "前缀和", "求每个位置的前缀和", "输出 n 个整数，第 i 个为前 i 个元素之和，用空格分隔。", None),
    ("suffix_sum", "后缀和", "求每个位置的后缀和", "输出 n 个整数，第 i 个为从第 i 个元素到最后一个元素之和，用空格分隔。", None),
    ("rotate_left", "循环左移", "把数组循环左移 k 位", "输出 n 个整数，为循环左移 k 位后的数组，用空格分隔。", "k"),
    ("rotate_right", "循环右移", "把数组循环右移 k 位", "输出 n 个整数，为循环右移 k 位后的数组，用空格分隔。", "k"),
    ("count_gt", "统计大于 k 的元素", "统计大于 k 的元素的个数", "输出一个整数，表示大于 k 的元素个数。", "k"),
    ("index_of_k", "查找元素 k", "找出 k 第一次出现的位置", "输出一个整数，表示 k 第一次出现的下标（下标从 1 开始）；若不存在则输出 0。", "k"),
    ("count_k", "统计元素 k 的个数", "统计等于 k 的元素的个数", "输出一个整数，表示等于 k 的元素个数。", "k"),
    ("count_in_range", "区间内的元素个数", "统计数值在 [l, r] 内的元素个数", "输出一个整数，表示满足 l ≤ ai ≤ r 的元素个数。", "lr"),
    ("sum_range", "下标区间求和", "求下标 l 到 r 的元素之和", "输出一个整数，表示 a(l)+a(l+1)+…+a(r) 的值。", "lr"),
    ("max_even", "最大偶数", "求最大的偶数", "输出一个整数，表示最大的偶数（数据保证至少有一个偶数）。", None),
    ("min_odd", "最小奇数", "求最小的奇数", "输出一个整数，表示最小的奇数（数据保证至少有一个奇数）。", None),
    ("gcd_all", "所有元素的最大公因数", "求所有元素的最大公因数", "输出一个整数，表示所有元素的最大公因数。", None),
    ("pos_odd_sum", "奇数位置元素之和", "求第 1、3、5…个元素（下标为奇数）之和", "输出一个整数，表示所有奇数位置元素之和。", None),
    ("pos_even_sum", "偶数位置元素之和", "求第 2、4、6…个元素（下标为偶数）之和", "输出一个整数，表示所有偶数位置元素之和。", None),
    ("max_abs", "绝对值最大的元素", "求绝对值最大的元素", "输出一个整数，表示绝对值最大的元素（若并列，输出最先出现的那个）。", None),
    ("count_multiple3", "统计 3 的倍数", "统计能被 3 整除的元素的个数", "输出一个整数，表示能被 3 整除的元素个数。", None),
    ("first_last_diff", "首尾之差的绝对值", "求第一个元素与最后一个元素之差的绝对值", "输出一个整数，表示 |a1 − an|。", None),
    ("max_adj_diff", "最大相邻差", "求相邻两个元素之差的最大绝对值", "输出一个整数，表示 max|a(i+1) − ai|。", None),
]

ARRAY_LINES_KEYS = ["sum", "max", "min", "max_min", "avg2", "count_even", "count_odd",
                    "count_pos", "sort_asc", "sort_desc", "reverse", "distinct",
                    "prefix_sum", "count_gt", "sum_range", "second_max"]

N_RANGES = [(3, 8), (10, 40), (100, 400)]
VAL_RANGES = [(-9, 9), (-100, 100), (-10000, 10000)]
STAT_OVERRIDE = {
    "product": {"n": [(3, 5), (3, 5), (4, 6)], "v": [(1, 9), (1, 9), (1, 5)]},
    "gcd_all": {"v": [(1, 50), (1, 100), (1, 1000)]},
    "distinct": {"v": [(0, 4), (0, 9), (0, 15)]},
    "median": {"n": [(3, 9), (11, 39), (101, 399)], "odd": True},
}


def gcd2(a, b):
    while b:
        a, b = b, a % b
    return a


def _array_values(level, rng, key):
    rule = STAT_OVERRIDE.get(key, {})
    n_lo, n_hi = rule.get("n", N_RANGES)[level]
    if rule.get("odd"):
        n = rng.randrange(n_lo, n_hi + 1, 2)
    else:
        n = rng.randint(n_lo, n_hi)
    v_lo, v_hi = rule.get("v", VAL_RANGES)[level]
    values = [rng.randint(v_lo, v_hi) for _ in range(n)]
    if key == "max_even":
        values[0] = rng.choice([v for v in range(v_lo, v_hi + 1) if v % 2 == 0])
    if key == "min_odd":
        values[0] = rng.choice([v for v in range(v_lo, v_hi + 1) if v % 2 != 0])
    if key == "avg2":
        # 保证平均值最多两位小数：调整最后一个元素，使 100·sum 能被 n 整除
        step = n // gcd2(100, n)
        rest = sum(values[:-1])
        candidate = (-rest) % step
        while candidate < v_lo:
            candidate += step
        if candidate <= v_hi:
            values[-1] = candidate
    return values


def arrstat_extra(level, rng, key, values, n):
    extra = {}
    v_lo, v_hi = STAT_OVERRIDE.get(key, {}).get("v", VAL_RANGES)[level]
    if key in ("count_gt", "index_of_k", "count_k"):
        if key == "index_of_k" and rng.random() < 0.6:
            extra["k"] = rng.choice(values)
        else:
            extra["k"] = rng.randint(max(v_lo, -9), min(v_hi, 9)) if level == 0 else rng.randint(v_lo, v_hi)
    elif key == "count_in_range":
        l = rng.randint(v_lo, v_hi)
        r = rng.randint(l, v_hi)
        extra["l"], extra["r"] = l, r
    elif key == "sum_range":
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        extra["l"], extra["r"] = l, r
    elif key in ("rotate_left", "rotate_right"):
        extra["k"] = rng.randint(1, n)
    return extra


def arrstat_solve(key, values, extra):
    n = len(values)
    if key == "sum":
        return str(sum(values))
    if key == "product":
        result = 1
        for v in values:
            result *= v
        return str(result)
    if key == "max":
        return str(max(values))
    if key == "min":
        return str(min(values))
    if key == "max_min":
        return f"{max(values)} {min(values)}"
    if key == "avg2":
        return f"{sum(values) / n:.2f}"
    if key == "count_even":
        return str(sum(1 for v in values if v % 2 == 0))
    if key == "count_odd":
        return str(sum(1 for v in values if v % 2 != 0))
    if key == "count_pos":
        return str(sum(1 for v in values if v > 0))
    if key == "count_neg":
        return str(sum(1 for v in values if v < 0))
    if key == "count_zero":
        return str(sum(1 for v in values if v == 0))
    if key == "sum_even":
        return str(sum(v for v in values if v % 2 == 0))
    if key == "sum_odd":
        return str(sum(v for v in values if v % 2 != 0))
    if key == "sum_pos":
        return str(sum(v for v in values if v > 0))
    if key == "max_index":
        return str(values.index(max(values)) + 1)
    if key == "min_index":
        return str(values.index(min(values)) + 1)
    if key == "second_max":
        return str(sorted(values)[-2])
    if key == "second_min":
        return str(sorted(values)[1])
    if key == "distinct":
        return str(len(set(values)))
    if key == "abs_sum":
        return str(sum(abs(v) for v in values))
    if key == "adj_abs_sum":
        return str(sum(abs(values[i + 1] - values[i]) for i in range(n - 1)))
    if key == "span":
        return str(max(values) - min(values))
    if key == "median":
        return str(sorted(values)[n // 2])
    if key == "sort_asc":
        return join_ints(sorted(values))
    if key == "sort_desc":
        return join_ints(sorted(values, reverse=True))
    if key == "reverse":
        return join_ints(list(reversed(values)))
    if key == "prefix_sum":
        total = 0
        out = []
        for v in values:
            total += v
            out.append(total)
        return join_ints(out)
    if key == "suffix_sum":
        total = 0
        out = []
        for v in reversed(values):
            total += v
            out.append(total)
        return join_ints(list(reversed(out)))
    if key == "rotate_left":
        k = extra["k"] % n
        return join_ints(values[k:] + values[:k])
    if key == "rotate_right":
        k = extra["k"] % n
        return join_ints(values[n - k:] + values[:n - k])
    if key == "count_gt":
        return str(sum(1 for v in values if v > extra["k"]))
    if key == "index_of_k":
        k = extra["k"]
        return str(values.index(k) + 1) if k in values else "0"
    if key == "count_k":
        return str(sum(1 for v in values if v == extra["k"]))
    if key == "count_in_range":
        return str(sum(1 for v in values if extra["l"] <= v <= extra["r"]))
    if key == "sum_range":
        return str(sum(values[extra["l"] - 1:extra["r"]]))
    if key == "max_even":
        return str(max(v for v in values if v % 2 == 0))
    if key == "min_odd":
        return str(min(v for v in values if v % 2 != 0))
    if key == "gcd_all":
        result = abs(values[0])
        for v in values[1:]:
            result = gcd2(result, abs(v))
        return str(result)
    if key == "pos_odd_sum":
        return str(sum(values[0::2]))
    if key == "pos_even_sum":
        return str(sum(values[1::2]))
    if key == "max_abs":
        best = values[0]
        for v in values[1:]:
            if abs(v) > abs(best):
                best = v
        return str(best)
    if key == "count_multiple3":
        return str(sum(1 for v in values if v % 3 == 0))
    if key == "first_last_diff":
        return str(abs(values[0] - values[-1]))
    if key == "max_adj_diff":
        return str(max(abs(values[i + 1] - values[i]) for i in range(n - 1)))
    raise KeyError(key)


def arrstat_solve2(key, values, extra):
    """独立实现，用于校验。"""
    n = len(values)
    if key == "sum":
        total = 0
        for v in values:
            total += v
        return str(total)
    if key == "product":
        result = 1
        for v in values:
            result = result * v
        return str(result)
    if key == "max":
        return str(sorted(values)[-1])
    if key == "min":
        return str(sorted(values)[0])
    if key == "max_min":
        ordered = sorted(values)
        return f"{ordered[-1]} {ordered[0]}"
    if key == "avg2":
        return f"{sum(values) / n:.2f}"
    if key == "count_even":
        return str(len([v for v in values if v % 2 == 0]))
    if key == "count_odd":
        return str(len([v for v in values if v % 2 == 1 or v % 2 == -1]))
    if key == "count_pos":
        return str(len([v for v in values if v > 0]))
    if key == "count_neg":
        return str(len([v for v in values if v < 0]))
    if key == "count_zero":
        return str(len([v for v in values if v == 0]))
    if key == "sum_even":
        return str(sum(filter(lambda v: v % 2 == 0, values)))
    if key == "sum_odd":
        return str(sum(filter(lambda v: v % 2 != 0, values)))
    if key == "sum_pos":
        return str(sum(filter(lambda v: v > 0, values)))
    if key == "max_index":
        best = sorted(values)[-1]
        for i, v in enumerate(values):
            if v == best:
                return str(i + 1)
        raise AssertionError
    if key == "min_index":
        best = sorted(values)[0]
        for i, v in enumerate(values):
            if v == best:
                return str(i + 1)
        raise AssertionError
    if key == "second_max":
        return str(sorted(values, reverse=True)[1])
    if key == "second_min":
        return str(sorted(values)[1])
    if key == "distinct":
        seen = {}
        for v in values:
            seen[v] = 1
        return str(len(seen))
    if key == "abs_sum":
        return str(sum(map(abs, values)))
    if key == "adj_abs_sum":
        total = 0
        for i in range(1, n):
            total += abs(values[i] - values[i - 1])
        return str(total)
    if key == "span":
        ordered = sorted(values)
        return str(ordered[-1] - ordered[0])
    if key == "median":
        return str(sorted(values)[(n - 1) // 2])
    if key == "sort_asc":
        return join_ints(sorted(values))
    if key == "sort_desc":
        return join_ints(sorted(values)[::-1])
    if key == "reverse":
        return join_ints(values[::-1])
    if key == "prefix_sum":
        return join_ints([sum(values[:i + 1]) for i in range(n)])
    if key == "suffix_sum":
        return join_ints([sum(values[i:]) for i in range(n)])
    if key == "rotate_left":
        k = extra["k"] % n
        return join_ints(values[k:] + values[:k])
    if key == "rotate_right":
        k = extra["k"] % n
        moved = values[-k:] if k else []
        return join_ints(moved + values[:n - k])
    if key == "count_gt":
        return str(len([v for v in values if v > extra["k"]]))
    if key == "index_of_k":
        pos = 0
        for i, v in enumerate(values):
            if v == extra["k"]:
                pos = i + 1
                break
        return str(pos)
    if key == "count_k":
        return str(len([v for v in values if v == extra["k"]]))
    if key == "count_in_range":
        return str(len([v for v in values if extra["l"] <= v <= extra["r"]]))
    if key == "sum_range":
        return str(sum(values[extra["l"] - 1:extra["r"]]))
    if key == "max_even":
        return str(max(filter(lambda v: v % 2 == 0, values)))
    if key == "min_odd":
        return str(min(filter(lambda v: v % 2 != 0, values)))
    if key == "gcd_all":
        from math import gcd as _gcd
        result = abs(values[0])
        for v in values:
            result = _gcd(result, abs(v))
        return str(result)
    if key == "pos_odd_sum":
        return str(sum(values[::2]))
    if key == "pos_even_sum":
        return str(sum(values[1::2]))
    if key == "max_abs":
        return str(max(values, key=lambda v: (abs(v), -values.index(v))))
    if key == "count_multiple3":
        return str(len([v for v in values if v % 3 == 0]))
    if key == "first_last_diff":
        return str(abs(values[0] - values[-1]))
    if key == "max_adj_diff":
        return str(max(abs(values[i] - values[i - 1]) for i in range(1, n)))
    raise KeyError(key)


@engine("arrstat")
def gen_arrstat(level, rng, p):
    key = p["stat"]
    style = p["style"]
    values = _array_values(level, rng, key)
    n = len(values)
    extra = arrstat_extra(level, rng, key, values, n)
    needs = next(x[4] for x in ARRAY_STATS if x[0] == key)
    if needs == "k":
        first = f"{n} {extra['k']}"
    elif needs == "lr":
        first = f"{n} {extra['l']} {extra['r']}"
    else:
        first = str(n)
    if style == "line":
        text = f"{first}\n{join_ints(values)}\n"
    else:
        text = first + "\n" + "\n".join(str(v) for v in values) + "\n"
    return text, arrstat_solve(key, values, extra) + "\n"


@cstr("arrstat")
def cstr_arrstat(level, p):
    key = p["stat"]
    rule = STAT_OVERRIDE.get(key, {})
    n_lo, n_hi = rule.get("n", N_RANGES)[level]
    v_lo, v_hi = rule.get("v", VAL_RANGES)[level]
    if rule.get("odd"):
        n_text = f"{nt(n_lo)} ≤ n ≤ {nt(n_hi)}，且 n 为奇数"
    else:
        n_text = f"{nt(n_lo)} ≤ n ≤ {nt(n_hi)}"
    extra_text = ""
    if key in ("count_gt", "index_of_k", "count_k"):
        extra_text = f"，{nt(v_lo)} ≤ k ≤ {nt(v_hi)}"
    elif key == "count_in_range":
        extra_text = f"，{nt(v_lo)} ≤ l ≤ r ≤ {nt(v_hi)}"
    elif key == "sum_range":
        extra_text = "，1 ≤ l ≤ r ≤ n"
    elif key in ("rotate_left", "rotate_right"):
        extra_text = "，1 ≤ k ≤ n"
    elif key in ("second_max", "second_min"):
        extra_text = "，n 至少为 2"
    return f"{n_text}，{nt(v_lo)} ≤ ai ≤ {nt(v_hi)}{extra_text}"


def _array_input_format(needs, style):
    if style == "line":
        tail = "第二行 n 个整数。"
    else:
        tail = "接下来 n 行，每行一个整数。"
    if needs == "k":
        return "第一行两个整数 n 和 k；" + tail
    if needs == "lr":
        return "第一行三个整数 n、l 和 r；" + tail
    return "第一行一个整数 n；" + tail


arrstat_by_key = {x[0]: x for x in ARRAY_STATS}
for _key, _title, _action, _outf, _needs in ARRAY_STATS:
    fam(f"arr_{_key}", _title, "程序设计入门", "数组",
        f"给定 n 个整数，{_action}。",
        _array_input_format(_needs, "line"), _outf, "arrstat",
        {"stat": _key, "style": "line"},
        "O(n log n)" if _key in ("sort_asc", "sort_desc", "median", "second_max", "second_min") else "O(n)")
for _key in ARRAY_LINES_KEYS:
    _item = arrstat_by_key[_key]
    fam(f"arr_{_key}_lines", f"{_item[1]}（分行输入）", "程序设计入门", "数组",
        f"给定 n 个整数（每个整数单独占一行），{_item[2]}。",
        _array_input_format(_item[4], "lines"), _item[3], "arrstat",
        {"stat": _key, "style": "lines"},
        "O(n log n)" if _key in ("sort_asc", "sort_desc", "median", "second_max", "second_min") else "O(n)")

# =====================================================================
# 4. 级数与递推（series）
# =====================================================================
SERIES_GEN = {}
SERIES_CONS = {}


def series(key, title, desc, inf, outf, cons, cat="程序设计入门", sub="循环结构", cx="O(n)"):
    def deco(fn):
        SERIES_GEN[key] = fn
        SERIES_CONS[key] = cons
        fam(key, title, cat, sub, desc, inf, outf, "series", {"f": key}, cx)
        return fn
    return deco


@cstr("series")
def cstr_series(level, p):
    return SERIES_CONS[p["f"]][level]


@engine("series")
def gen_series(level, rng, p):
    return SERIES_GEN[p["f"]](level, rng)


N3 = [(1, 100), (1, 10 ** 5), (1, 10 ** 9)]


@series("sum_1_n", "1 到 n 求和", "输入一个正整数 n，求 1 + 2 + … + n 的值。",
        "一行一个正整数 n。", "输出一个整数，表示 1 到 n 的和。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(*N3[level])
    return f"{n}\n", f"{n * (n + 1) // 2}\n"


@series("sum_odd_1_n", "1 到 n 的奇数之和", "输入一个正整数 n，求 1 到 n 之间所有奇数之和。",
        "一行一个正整数 n。", "输出一个整数，表示 1 到 n 之间所有奇数之和。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(*N3[level])
    count = (n + 1) // 2
    return f"{n}\n", f"{count * count}\n"


@series("sum_even_1_n", "1 到 n 的偶数之和", "输入一个正整数 n，求 1 到 n 之间所有偶数之和。",
        "一行一个正整数 n。", "输出一个整数，表示 1 到 n 之间所有偶数之和。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(*N3[level])
    count = n // 2
    return f"{n}\n", f"{count * (count + 1)}\n"


@series("sum_sq_1_n", "1 到 n 的平方和", "输入一个正整数 n，求 1² + 2² + … + n² 的值。",
        "一行一个正整数 n。", "输出一个整数，表示 1 到 n 的平方和。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^4", "1 ≤ n ≤ 10^5"], cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 4, 10 ** 5][level])
    return f"{n}\n", f"{n * (n + 1) * (2 * n + 1) // 6}\n"


@series("sum_cube_1_n", "1 到 n 的立方和", "输入一个正整数 n，求 1³ + 2³ + … + n³ 的值。",
        "一行一个正整数 n。", "输出一个整数，表示 1 到 n 的立方和。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^4"], cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 1000, 10 ** 4][level])
    s = n * (n + 1) // 2
    return f"{n}\n", f"{s * s}\n"


@series("factorial_n", "n 的阶乘", "输入一个非负整数 n，求 n!（n 的阶乘）。规定 0! = 1。",
        "一行一个整数 n。", "输出一个整数，表示 n!。",
        ["0 ≤ n ≤ 10", "0 ≤ n ≤ 15", "0 ≤ n ≤ 20"], cat="程序设计入门", sub="函数与递归", cx="O(n)")
def _(level, rng):
    n = rng.randint(0, [10, 15, 20][level])
    result = 1
    for i in range(1, n + 1):
        result *= i
    return f"{n}\n", f"{result}\n"


@series("fib_n", "斐波那契数列第 n 项", "斐波那契数列满足 F(1)=1，F(2)=1，F(n)=F(n−1)+F(n−2)（n ≥ 3）。"
        "输入 n，输出第 n 项。",
        "一行一个正整数 n。", "输出一个整数，表示第 n 项的值。",
        ["1 ≤ n ≤ 20", "1 ≤ n ≤ 50", "1 ≤ n ≤ 80"], cat="程序设计入门", sub="函数与递归", cx="O(n)")
def _(level, rng):
    n = rng.randint(1, [20, 50, 80][level])
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return f"{n}\n", f"{a}\n"


@series("digit_sum_n", "各位数字之和", "输入一个非负整数 n，求它各位数字之和。",
        "一行一个整数 n。", "输出一个整数，表示 n 的各位数字之和。",
        ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(0, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{sum(int(ch) for ch in str(n))}\n"


@series("digit_count_n", "数字的位数", "输入一个非负整数 n，求它十进制表示的位数。规定 0 是一位数。",
        "一行一个整数 n。", "输出一个整数，表示 n 的位数。",
        ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(0, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{len(str(n))}\n"


@series("reverse_num", "数字反转", "输入一个正整数 n，把它倒过来输出（去掉前导零）。",
        "一行一个正整数 n。", "输出一个整数，表示反转后的数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 12][level])
    return f"{n}\n", f"{int(str(n)[::-1])}\n"


@series("num_palindrome", "回文数判断", "输入一个正整数 n，判断它是否是回文数（正着读和倒着读相同）。",
        "一行一个正整数 n。", "如果 n 是回文数输出「是」，否则输出「不是」。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 12][level])
    text = str(n)
    return f"{n}\n", ("是\n" if text == text[::-1] else "不是\n")


@series("gcd_two", "两个数的最大公因数", "输入两个正整数 a 和 b，求它们的最大公因数。",
        "一行两个正整数 a 和 b。", "输出一个整数，表示 a 和 b 的最大公因数。",
        ["1 ≤ a, b ≤ 100", "1 ≤ a, b ≤ 10^5", "1 ≤ a, b ≤ 10^9"],
        cat="数学", sub="数论", cx="O(log min(a, b))")
def _(level, rng):
    hi = [100, 10 ** 5, 10 ** 9][level]
    a, b = rng.randint(1, hi), rng.randint(1, hi)
    return f"{a} {b}\n", f"{gcd2(a, b)}\n"


@series("lcm_two", "两个数的最小公倍数", "输入两个正整数 a 和 b，求它们的最小公倍数。",
        "一行两个正整数 a 和 b。", "输出一个整数，表示 a 和 b 的最小公倍数。",
        ["1 ≤ a, b ≤ 100", "1 ≤ a, b ≤ 10^4", "1 ≤ a, b ≤ 10^6"],
        cat="数学", sub="数论", cx="O(log min(a, b))")
def _(level, rng):
    hi = [100, 10 ** 4, 10 ** 6][level]
    a, b = rng.randint(1, hi), rng.randint(1, hi)
    return f"{a} {b}\n", f"{a // gcd2(a, b) * b}\n"


@series("hanoi_steps", "汉诺塔步数", "汉诺塔有 n 个圆盘，要求把所有圆盘从第一根柱子移动到第三根柱子，"
        "每次只能移动一个圆盘且大盘不能放在小盘上面。求最少移动次数。",
        "一行一个正整数 n。", "输出一个整数，表示最少移动次数。",
        ["1 ≤ n ≤ 10", "1 ≤ n ≤ 20", "1 ≤ n ≤ 30"], cat="程序设计入门", sub="函数与递归", cx="O(2^n)")
def _(level, rng):
    n = rng.randint(1, [10, 20, 30][level])
    return f"{n}\n", f"{(1 << n) - 1}\n"


@series("multiples_sum", "倍数的和", "输入两个正整数 n 和 k，求 1 到 n 之间所有 k 的倍数之和。",
        "一行两个正整数 n 和 k。", "输出一个整数，表示所有 k 的倍数之和。",
        ["1 ≤ n ≤ 100，1 ≤ k ≤ 9", "1 ≤ n ≤ 10^5，1 ≤ k ≤ 100", "1 ≤ n ≤ 10^8，1 ≤ k ≤ 1000"],
        cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 8][level])
    k = rng.randint(1, [9, 100, 1000][level])
    m = n // k
    return f"{n} {k}\n", f"{k * m * (m + 1) // 2}\n"


@series("multiples_count", "倍数的个数", "输入两个正整数 n 和 k，求 1 到 n 之间 k 的倍数的个数。",
        "一行两个正整数 n 和 k。", "输出一个整数，表示 k 的倍数的个数。",
        ["1 ≤ n ≤ 100，1 ≤ k ≤ 9", "1 ≤ n ≤ 10^5，1 ≤ k ≤ 100", "1 ≤ n ≤ 10^9，1 ≤ k ≤ 10^5"],
        cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    k = rng.randint(1, [9, 100, 10 ** 5][level])
    return f"{n} {k}\n", f"{n // k}\n"


@series("prime_check", "素数判断", "输入一个大于 1 的整数 n，判断它是否为素数。",
        "一行一个整数 n。", "如果 n 是素数输出「是素数」，否则输出「不是素数」。",
        ["2 ≤ n ≤ 1000", "2 ≤ n ≤ 10^5", "2 ≤ n ≤ 10^9"], cat="数学", sub="数论", cx="O(√n)")
def _(level, rng):
    n = rng.randint(2, [1000, 10 ** 5, 10 ** 9][level])
    ok = n > 1
    i = 2
    while i * i <= n:
        if n % i == 0:
            ok = False
            break
        i += 1
    return f"{n}\n", ("是素数\n" if ok else "不是素数\n")


@series("divisor_count", "约数个数", "输入一个正整数 n，求它的正约数个数。",
        "一行一个正整数 n。", "输出一个整数，表示 n 的正约数个数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"], cat="数学", sub="数论", cx="O(√n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 9][level])
    count = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            count += 1 if i * i == n else 2
        i += 1
    return f"{n}\n", f"{count}\n"


@series("divisor_sum", "约数之和", "输入一个正整数 n，求它所有正约数之和。",
        "一行一个正整数 n。", "输出一个整数，表示 n 的所有正约数之和。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"], cat="数学", sub="数论", cx="O(√n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 9][level])
    total = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            total += i
            if i * i != n:
                total += n // i
        i += 1
    return f"{n}\n", f"{total}\n"


@series("perfect_check", "完全数判断", "如果一个正整数等于它所有小于自身的正约数之和，就称为完全数。"
        "输入 n，判断它是否为完全数。",
        "一行一个正整数 n。", "如果 n 是完全数输出「是」，否则输出「不是」。",
        ["2 ≤ n ≤ 1000", "2 ≤ n ≤ 10^5", "2 ≤ n ≤ 10^6"], cat="数学", sub="数论", cx="O(√n)")
def _(level, rng):
    n = rng.randint(2, [1000, 10 ** 5, 10 ** 6][level])
    total = 0
    i = 1
    while i * i <= n:
        if n % i == 0:
            if i != n:
                total += i
            if i * i != n and n // i != n:
                total += n // i
        i += 1
    return f"{n}\n", ("是\n" if total == n else "不是\n")


@series("arithmetic_sum", "等差数列求和", "输入首项 a1、公差 d 和项数 n，求等差数列前 n 项之和。",
        "一行三个整数 a1、d、n。", "输出一个整数，表示前 n 项之和。",
        ["-100 ≤ a1 ≤ 100，1 ≤ d ≤ 10，1 ≤ n ≤ 50",
         "-1000 ≤ a1 ≤ 1000，-100 ≤ d ≤ 100，1 ≤ n ≤ 10^4",
         "-10^6 ≤ a1 ≤ 10^6，-10^3 ≤ d ≤ 10^3，1 ≤ n ≤ 10^5"],
        cat="基础算法", sub="递推", cx="O(1)")
def _(level, rng):
    a1 = rng.randint(*[(-100, 100), (-1000, 1000), (-10 ** 6, 10 ** 6)][level])
    d = rng.randint(*[(1, 10), (-100, 100), (-10 ** 3, 10 ** 3)][level])
    n = rng.randint(1, [50, 10 ** 4, 10 ** 5][level])
    return f"{a1} {d} {n}\n", f"{n * a1 + n * (n - 1) * d // 2}\n"


@series("collatz_steps", "冰雹猜想步数", "对一个正整数反复执行：若为偶数则除以 2，若为奇数则乘 3 加 1，"
        "直到变成 1。输入 n，输出需要执行的步数。",
        "一行一个正整数 n。", "输出一个整数，表示变为 1 所需的步数。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^6"], cx="O(步数)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 6][level])
    start = n
    steps = 0
    while n != 1:
        n = n // 2 if n % 2 == 0 else 3 * n + 1
        steps += 1
    return f"{start}\n", f"{steps}\n"


@series("digit_product", "各位数字之积", "输入一个正整数 n，求它各位数字之积。",
        "一行一个正整数 n。", "输出一个整数，表示 n 的各位数字之积。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    result = 1
    for ch in str(n):
        result *= int(ch)
    return f"{n}\n", f"{result}\n"


@series("max_digit", "最大数位", "输入一个正整数 n，输出它各位数字中最大的一个。",
        "一行一个正整数 n。", "输出一个整数，表示最大的数位。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{max(int(ch) for ch in str(n))}\n"


@series("min_digit", "最小数位", "输入一个正整数 n，输出它各位数字中最小的一个。",
        "一行一个正整数 n。", "输出一个整数，表示最小的数位。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{min(int(ch) for ch in str(n))}\n"


@series("count_digit_k", "数位 k 的出现次数", "输入一个正整数 n 和一个数字 k（0 到 9），统计 n 的十进制表示中 k 出现的次数。",
        "一行两个整数 n 和 k。", "输出一个整数，表示数字 k 出现的次数。",
        ["1 ≤ n ≤ 1000，0 ≤ k ≤ 9", "1 ≤ n ≤ 10^9，0 ≤ k ≤ 9", "1 ≤ n ≤ 10^12，0 ≤ k ≤ 9"],
        cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    k = rng.randint(0, 9)
    return f"{n} {k}\n", f"{str(n).count(str(k))}\n"


@series("trailing_zeros", "阶乘末尾零的个数", "输入一个非负整数 n，求 n! 的十进制表示末尾有多少个连续的 0。",
        "一行一个整数 n。", "输出一个整数，表示末尾连续 0 的个数。",
        ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^5", "0 ≤ n ≤ 10^9"], cat="数学", sub="数论", cx="O(log n)")
def _(level, rng):
    n = rng.randint(0, [100, 10 ** 5, 10 ** 9][level])
    count = 0
    power = 5
    while power <= n:
        count += n // power
        power *= 5
    return f"{n}\n", f"{count}\n"


@series("count_primes_upto", "统计素数个数", "输入一个正整数 n，统计 1 到 n 之间素数的个数。",
        "一行一个正整数 n。", "输出一个整数，表示素数的个数。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^4", "1 ≤ n ≤ 10^5"], cat="数学", sub="数论", cx="O(n log log n)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 4, 10 ** 5][level])
    if n < 2:
        return f"{n}\n", "0\n"
    sieve = bytearray([1]) * (n + 1)
    sieve[0] = sieve[1] = 0
    i = 2
    while i * i <= n:
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
        i += 1
    return f"{n}\n", f"{sum(sieve)}\n"


@series("gcd_three", "三个数的最大公因数", "输入三个正整数 a、b、c，求它们的最大公因数。",
        "一行三个正整数 a、b、c。", "输出一个整数，表示三个数的最大公因数。",
        ["1 ≤ a, b, c ≤ 100", "1 ≤ a, b, c ≤ 10^5", "1 ≤ a, b, c ≤ 10^9"],
        cat="数学", sub="数论", cx="O(log A)")
def _(level, rng):
    hi = [100, 10 ** 5, 10 ** 9][level]
    a, b, c = rng.randint(1, hi), rng.randint(1, hi), rng.randint(1, hi)
    return f"{a} {b} {c}\n", f"{gcd2(gcd2(a, b), c)}\n"


@series("armstrong3", "水仙花数判断", "如果一个三位数等于它各位数字的立方和，就称为水仙花数。"
        "输入一个三位数 n，判断它是否为水仙花数。",
        "一行一个三位数 n。", "如果 n 是水仙花数输出「是」，否则输出「不是」。",
        ["100 ≤ n ≤ 999", "100 ≤ n ≤ 999", "100 ≤ n ≤ 999"],
        cat="数学", sub="数论", cx="O(1)")
def _(level, rng):
    n = rng.randint(100, 999)
    total = sum(int(ch) ** 3 for ch in str(n))
    return f"{n}\n", ("是\n" if total == n else "不是\n")


@series("next_prime", "下一个素数", "输入一个整数 n，输出大于 n 的最小素数。",
        "一行一个整数 n。", "输出一个整数，表示大于 n 的最小素数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^7"], cat="数学", sub="数论", cx="O(g·√n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 5, 10 ** 7][level])
    candidate = n + 1
    while True:
        ok = candidate > 1
        i = 2
        while i * i <= candidate:
            if candidate % i == 0:
                ok = False
                break
            i += 1
        if ok:
            return f"{n}\n", f"{candidate}\n"
        candidate += 1


@series("count_squares_upto", "完全平方数的个数", "输入一个非负整数 n，统计 1 到 n 之间完全平方数的个数。",
        "一行一个整数 n。", "输出一个整数，表示 1 到 n 之间完全平方数的个数。",
        ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^12"], cx="O(1)")
def _(level, rng):
    n = rng.randint(0, [100, 10 ** 6, 10 ** 12][level])
    return f"{n}\n", f"{math.isqrt(n)}\n"


@series("digital_root", "数根", "把一个数的各位数字相加，若结果仍然大于等于 10，则继续相加，"
        "直到得到一个 0 到 9 的数，这个数称为数根。输入 n，输出它的数根。",
        "一行一个非负整数 n。", "输出一个整数，表示 n 的数根。",
        ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"], cx="O(1)")
def _(level, rng):
    n = rng.randint(0, [1000, 10 ** 9, 10 ** 12][level])
    root = 0 if n == 0 else (n - 1) % 9 + 1
    return f"{n}\n", f"{root}\n"


@series("count_even_upto", "1 到 n 的偶数个数", "输入一个正整数 n，统计 1 到 n 之间偶数的个数。",
        "一行一个正整数 n。", "输出一个整数，表示偶数的个数。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(*N3[level])
    return f"{n}\n", f"{n // 2}\n"


@series("count_odd_upto", "1 到 n 的奇数个数", "输入一个正整数 n，统计 1 到 n 之间奇数的个数。",
        "一行一个正整数 n。", "输出一个整数，表示奇数的个数。",
        ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(*N3[level])
    return f"{n}\n", f"{(n + 1) // 2}\n"


@series("square_check", "完全平方数判断", "输入一个非负整数 n，判断它是否是完全平方数。",
        "一行一个非负整数 n。", "如果 n 是完全平方数输出「是」，否则输出「不是」。",
        ["0 ≤ n ≤ 10000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"], cx="O(√n)")
def _(level, rng):
    n = rng.randint(0, [10 ** 4, 10 ** 9, 10 ** 12][level])
    r = math.isqrt(n)
    return f"{n}\n", ("是\n" if r * r == n else "不是\n")


# =====================================================================
# 5. 条件分支（cond）
# =====================================================================
COND_GEN = {}
COND_CONS = {}


def cond(key, title, desc, inf, outf, cons, cx="O(1)"):
    def deco(fn):
        COND_GEN[key] = fn
        COND_CONS[key] = cons
        fam(key, title, "程序设计入门", "条件分支", desc, inf, outf, "cond", {"f": key}, cx)
        return fn
    return deco


@cstr("cond")
def cstr_cond(level, p):
    return COND_CONS[p["f"]][level]


@engine("cond")
def gen_cond(level, rng, p):
    return COND_GEN[p["f"]](level, rng)


C3 = [(-99, 99), (-9999, 9999), (-10 ** 9, 10 ** 9)]
C3_TEXT = ["-99 ≤ 每个整数 ≤ 99", "-9999 ≤ 每个整数 ≤ 9999", "-10^9 ≤ 每个整数 ≤ 10^9"]


@cond("max3", "三个数的最大值", "输入三个整数，输出其中最大的数。",
      "一行三个整数 a、b、c。", "输出一个整数，表示三个数中的最大值。",
      ["-99 ≤ a, b, c ≤ 99", "-9999 ≤ a, b, c ≤ 9999", "-10^9 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    a, b, c = (rng.randint(*C3[level]) for _ in range(3))
    return f"{a} {b} {c}\n", f"{max(a, b, c)}\n"


@cond("min3", "三个数的最小值", "输入三个整数，输出其中最小的数。",
      "一行三个整数 a、b、c。", "输出一个整数，表示三个数中的最小值。",
      ["-99 ≤ a, b, c ≤ 99", "-9999 ≤ a, b, c ≤ 9999", "-10^9 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    a, b, c = (rng.randint(*C3[level]) for _ in range(3))
    return f"{a} {b} {c}\n", f"{min(a, b, c)}\n"


@cond("max_min3", "三个数的最大值与最小值", "输入三个整数，先输出最大值，再输出最小值。",
      "一行三个整数 a、b、c。", "输出两个整数，依次为最大值和最小值，用空格分隔。",
      ["-99 ≤ a, b, c ≤ 99", "-9999 ≤ a, b, c ≤ 9999", "-10^9 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    a, b, c = (rng.randint(*C3[level]) for _ in range(3))
    return f"{a} {b} {c}\n", f"{max(a, b, c)} {min(a, b, c)}\n"


@cond("sort2", "两数升序输出", "输入两个整数，按从小到大的顺序输出。",
      "一行两个整数 a 和 b。", "输出两个整数，为从小到大排序后的结果，用空格分隔。",
      ["-99 ≤ a, b ≤ 99", "-9999 ≤ a, b ≤ 9999", "-10^9 ≤ a, b ≤ 10^9"])
def _(level, rng):
    a, b = rng.randint(*C3[level]), rng.randint(*C3[level])
    return f"{a} {b}\n", f"{min(a, b)} {max(a, b)}\n"


@cond("sort3", "三数升序输出", "输入三个整数，按从小到大的顺序输出。",
      "一行三个整数 a、b、c。", "输出三个整数，为从小到大排序后的结果，用空格分隔。",
      ["-99 ≤ a, b, c ≤ 99", "-9999 ≤ a, b, c ≤ 9999", "-10^9 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    a, b, c = (rng.randint(*C3[level]) for _ in range(3))
    return f"{a} {b} {c}\n", join_ints(sorted([a, b, c])) + "\n"


@cond("sign", "判断正负数", "输入一个整数，判断它是正数、负数还是零。",
      "一行一个整数 n。", "如果 n 是正数输出「正数」，是负数输出「负数」，是零输出「零」。",
      ["-99 ≤ n ≤ 99", "-10^9 ≤ n ≤ 10^9", "-10^12 ≤ n ≤ 10^12"])
def _(level, rng):
    lo, hi = [(-99, 99), (-10 ** 9, 10 ** 9), (-10 ** 12, 10 ** 12)][level]
    n = rng.randint(lo, hi)
    text = "正数" if n > 0 else ("负数" if n < 0 else "零")
    return f"{n}\n", f"{text}\n"


@cond("parity", "判断奇偶", "输入一个整数，判断它是偶数还是奇数。",
      "一行一个整数 n。", "如果 n 是偶数输出「偶数」，否则输出「奇数」。",
      ["0 ≤ n ≤ 99", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"])
def _(level, rng):
    n = rng.randint(0, [99, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", ("偶数\n" if n % 2 == 0 else "奇数\n")


@cond("grade", "成绩等级", "输入一个 0 到 100 的整数成绩，按下面的规则输出等级："
      "90 分及以上为「优秀」，80 到 89 分为「良好」，60 到 79 分为「及格」，60 分以下为「不及格」。",
      "一行一个整数 score。", "输出一个字符串，表示成绩等级。",
      ["0 ≤ score ≤ 100", "0 ≤ score ≤ 100", "0 ≤ score ≤ 100"])
def _(level, rng):
    score = rng.randint(0, 100)
    if score >= 90:
        text = "优秀"
    elif score >= 80:
        text = "良好"
    elif score >= 60:
        text = "及格"
    else:
        text = "不及格"
    return f"{score}\n", f"{text}\n"


@cond("leap", "闰年判断", "输入一个年份，判断它是不是闰年。闰年的规则是：能被 4 整除但不能被 100 整除，"
      "或者能被 400 整除。",
      "一行一个整数 year。", "如果是闰年输出「闰年」，否则输出「平年」。",
      ["1900 ≤ year ≤ 2100", "1 ≤ year ≤ 9999", "1000 ≤ year ≤ 99999"])
def _(level, rng):
    year = rng.randint(*[(1900, 2100), (1, 9999), (1000, 99999)][level])
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    return f"{year}\n", ("闰年\n" if leap else "平年\n")


@cond("triangle_valid", "三角形判定", "输入三个正整数，判断它们能否作为三角形的三条边。"
      "任意两边之和大于第三边即可构成三角形。",
      "一行三个正整数 a、b、c。", "如果能构成三角形输出「能构成三角形」，否则输出「不能构成三角形」。",
      ["1 ≤ a, b, c ≤ 20", "1 ≤ a, b, c ≤ 1000", "1 ≤ a, b, c ≤ 10^6"])
def _(level, rng):
    hi = [20, 1000, 10 ** 6][level]
    a, b, c = rng.randint(1, hi), rng.randint(1, hi), rng.randint(1, hi)
    ok = a + b > c and a + c > b and b + c > a
    return f"{a} {b} {c}\n", ("能构成三角形\n" if ok else "不能构成三角形\n")


@cond("abs_val", "绝对值", "输入一个整数，输出它的绝对值。",
      "一行一个整数 n。", "输出一个整数，表示 |n|。",
      ["-99 ≤ n ≤ 99", "-10^9 ≤ n ≤ 10^9", "-10^12 ≤ n ≤ 10^12"])
def _(level, rng):
    lo, hi = [(-99, 99), (-10 ** 9, 10 ** 9), (-10 ** 12, 10 ** 12)][level]
    n = rng.randint(lo, hi)
    return f"{n}\n", f"{abs(n)}\n"


@cond("level_score", "分数等级（A~E）", "输入一个 0 到 100 的整数成绩，按下面的规则输出等级："
      "90 分及以上为 A，80 到 89 分为 B，70 到 79 分为 C，60 到 69 分为 D，60 分以下为 E。",
      "一行一个整数 score。", "输出一个大写字母，表示等级。",
      ["0 ≤ score ≤ 100", "0 ≤ score ≤ 100", "0 ≤ score ≤ 100"])
def _(level, rng):
    score = rng.randint(0, 100)
    if score >= 90:
        text = "A"
    elif score >= 80:
        text = "B"
    elif score >= 70:
        text = "C"
    elif score >= 60:
        text = "D"
    else:
        text = "E"
    return f"{score}\n", f"{text}\n"


@cond("median3", "三个数的中位数", "输入三个整数，输出它们的中位数（从小到大排列后位于中间的数）。",
      "一行三个整数 a、b、c。", "输出一个整数，表示中位数。",
      ["-99 ≤ a, b, c ≤ 99", "-9999 ≤ a, b, c ≤ 9999", "-10^9 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    a, b, c = (rng.randint(*C3[level]) for _ in range(3))
    return f"{a} {b} {c}\n", f"{sorted([a, b, c])[1]}\n"


@cond("compare2", "两个数的大小关系", "输入两个整数 a 和 b，判断它们的大小关系。",
      "一行两个整数 a 和 b。",
      "如果 a 大于 b 输出「大于」，如果 a 小于 b 输出「小于」，如果相等输出「等于」。",
      ["-99 ≤ a, b ≤ 99", "-9999 ≤ a, b ≤ 9999", "-10^9 ≤ a, b ≤ 10^9"])
def _(level, rng):
    a, b = rng.randint(*C3[level]), rng.randint(*C3[level])
    text = "大于" if a > b else ("小于" if a < b else "等于")
    return f"{a} {b}\n", f"{text}\n"


@cond("classify_age", "年龄分段", "输入一个 0 到 120 的整数年龄，按下面的规则输出人群："
      "小于 12 岁为「儿童」，12 到 17 岁为「少年」，18 到 59 岁为「成年」，60 岁及以上为「老年」。",
      "一行一个整数 age。", "输出一个字符串，表示所属人群。",
      ["0 ≤ age ≤ 120", "0 ≤ age ≤ 120", "0 ≤ age ≤ 120"])
def _(level, rng):
    age = rng.randint(0, 120)
    if age < 12:
        text = "儿童"
    elif age < 18:
        text = "少年"
    elif age < 60:
        text = "成年"
    else:
        text = "老年"
    return f"{age}\n", f"{text}\n"


@cond("classify_temp", "温度体感", "输入一个整数温度 t，按下面的规则输出体感："
      "小于 10 为「冷」，10 到 25 为「舒适」，大于 25 为「热」。",
      "一行一个整数 t。", "输出一个字符串，表示体感。",
      ["-50 ≤ t ≤ 50", "-100 ≤ t ≤ 100", "-1000 ≤ t ≤ 1000"])
def _(level, rng):
    t = rng.randint(*[(-50, 50), (-100, 100), (-1000, 1000)][level])
    text = "冷" if t < 10 else ("舒适" if t <= 25 else "热")
    return f"{t}\n", f"{text}\n"


@cond("is_multiple", "倍数判断", "输入两个正整数 a 和 b，判断 a 是不是 b 的倍数。",
      "一行两个正整数 a 和 b。", "如果 a 是 b 的倍数输出「是」，否则输出「不是」。",
      ["1 ≤ a, b ≤ 99", "1 ≤ a, b ≤ 10^6", "1 ≤ a, b ≤ 10^9"])
def _(level, rng):
    hi = [99, 10 ** 6, 10 ** 9][level]
    a, b = rng.randint(1, hi), rng.randint(1, hi)
    return f"{a} {b}\n", ("是\n" if a % b == 0 else "不是\n")


@cond("triangle_type", "三角形类型", "输入三个正整数作为三角形的三条边。如果它们不能构成三角形，"
      "输出「不能构成三角形」；如果能构成三角形，再判断类型：三边相等输出「等边三角形」，"
      "有两边相等输出「等腰三角形」，三边互不相等输出「一般三角形」。",
      "一行三个正整数 a、b、c。", "输出三角形的类型。",
      ["1 ≤ a, b, c ≤ 20", "1 ≤ a, b, c ≤ 1000", "1 ≤ a, b, c ≤ 10^6"])
def _(level, rng):
    hi = [20, 1000, 10 ** 6][level]
    a, b, c = rng.randint(1, hi), rng.randint(1, hi), rng.randint(1, hi)
    if not (a + b > c and a + c > b and b + c > a):
        text = "不能构成三角形"
    elif a == b == c:
        text = "等边三角形"
    elif a == b or a == c or b == c:
        text = "等腰三角形"
    else:
        text = "一般三角形"
    return f"{a} {b} {c}\n", f"{text}\n"


@cond("weekday", "星期几", "输入一个 1 到 7 的整数，输出对应的星期名称。1 表示星期一，7 表示星期日。",
      "一行一个整数 d。", "输出一个字符串，表示对应的星期。",
      ["1 ≤ d ≤ 7", "1 ≤ d ≤ 7", "1 ≤ d ≤ 7"])
def _(level, rng):
    d = rng.randint(1, 7)
    return f"{d}\n", "星期" + "一二三四五六日"[d - 1] + "\n"


@cond("max_of_four", "四个数的最大值", "输入四个整数，输出其中最大的数。",
      "一行四个整数 a、b、c、d。", "输出一个整数，表示四个数中的最大值。",
      ["-99 ≤ 每个数 ≤ 99", "-9999 ≤ 每个数 ≤ 9999", "-10^9 ≤ 每个数 ≤ 10^9"])
def _(level, rng):
    values = [rng.randint(*C3[level]) for _ in range(4)]
    return join_ints(values) + "\n", f"{max(values)}\n"


@cond("year_days", "一年的天数", "输入一个年份，输出这一年有多少天（闰年 366 天，平年 365 天）。",
      "一行一个整数 year。", "输出一个整数，表示这一年的天数。",
      ["1900 ≤ year ≤ 2100", "1 ≤ year ≤ 9999", "1000 ≤ year ≤ 99999"])
def _(level, rng):
    year = rng.randint(*[(1900, 2100), (1, 9999), (1000, 99999)][level])
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    return f"{year}\n", f"{366 if leap else 365}\n"


# =====================================================================
# 6. 格式化输出与单位换算（fmt）
# =====================================================================
FMT_GEN = {}
FMT_CONS = {}


def fmt(key, title, desc, inf, outf, cons, cx="O(1)"):
    def deco(fn):
        FMT_GEN[key] = fn
        FMT_CONS[key] = cons
        fam(key, title, "程序设计入门", "输入和输出", desc, inf, outf, "fmt", {"f": key}, cx)
        return fn
    return deco


@cstr("fmt")
def cstr_fmt(level, p):
    return FMT_CONS[p["f"]][level]


@engine("fmt")
def gen_fmt(level, rng, p):
    return FMT_GEN[p["f"]](level, rng)


@fmt("avg2_n", "n 个数的平均值", "输入 n 个整数，输出它们的平均值，保留两位小数。",
     "第一行一个整数 n；第二行 n 个整数。",
     "输出一个实数，表示平均值，保留两位小数。",
     ["3 ≤ n ≤ 8，0 ≤ ai ≤ 100", "10 ≤ n ≤ 40，-1000 ≤ ai ≤ 1000", "100 ≤ n ≤ 400，-10000 ≤ ai ≤ 10000"],
     cx="O(n)")
def _(level, rng):
    n = rng.randint(*[(3, 8), (10, 40), (100, 400)][level])
    lo, hi = [(0, 100), (-1000, 1000), (-10000, 10000)][level]
    values = [rng.randint(lo, hi) for _ in range(n)]
    step = n // gcd2(100, n)
    rest = sum(values[:-1])
    candidate = (-rest) % step
    while candidate < lo:
        candidate += step
    if candidate <= hi:
        values[-1] = candidate
    return f"{n}\n{join_ints(values)}\n", f"{sum(values) / n:.2f}\n"


@fmt("circle_area", "圆的面积", "输入圆的半径 r，取圆周率 π = 3.14，计算圆的面积并保留两位小数。",
     "一行一个正整数 r。", "输出一个实数，表示面积，保留两位小数。",
     ["1 ≤ r ≤ 100", "1 ≤ r ≤ 1000", "1 ≤ r ≤ 2000"])
def _(level, rng):
    r = rng.randint(1, [100, 1000, 2000][level])
    return f"{r}\n", f"{3.14 * r * r:.2f}\n"


@fmt("circle_circ", "圆的周长", "输入圆的半径 r，取圆周率 π = 3.14，计算圆的周长并保留两位小数。",
     "一行一个正整数 r。", "输出一个实数，表示周长，保留两位小数。",
     ["1 ≤ r ≤ 100", "1 ≤ r ≤ 1000", "1 ≤ r ≤ 2000"])
def _(level, rng):
    r = rng.randint(1, [100, 1000, 2000][level])
    return f"{r}\n", f"{2 * 3.14 * r:.2f}\n"


@fmt("rect_area_peri", "矩形的面积与周长", "输入矩形的长和宽（正整数），输出它的面积与周长。",
     "一行两个正整数 w 和 h。", "输出两个整数，依次为面积和周长，用空格分隔。",
     ["1 ≤ w, h ≤ 100", "1 ≤ w, h ≤ 10^6", "1 ≤ w, h ≤ 10^9"])
def _(level, rng):
    hi = [100, 10 ** 6, 10 ** 9][level]
    w, h = rng.randint(1, hi), rng.randint(1, hi)
    return f"{w} {h}\n", f"{w * h} {2 * (w + h)}\n"


@fmt("percent_int", "百分比（四舍五入到整数）", "输入两个正整数 a 和 b，求 a 占 b 的百分比（a × 100 ÷ b），"
     "结果四舍五入到整数，输出整数部分并带上百分号。",
     "一行两个正整数 a 和 b（a 不大于 b）。", "输出一个百分数，例如 75%。",
     ["1 ≤ a ≤ b ≤ 100", "1 ≤ a ≤ b ≤ 10^4", "1 ≤ a ≤ b ≤ 10^6"])
def _(level, rng):
    hi = [100, 10 ** 4, 10 ** 6][level]
    b = rng.randint(1, hi)
    a = rng.randint(1, b)
    value = (200 * a + b) // (2 * b)
    return f"{a} {b}\n", f"{value}%\n"


@fmt("c_to_f", "摄氏度转华氏度", "输入一个摄氏温度 c（5 的倍数），按公式 F = 9 × c ÷ 5 + 32 换算成华氏温度。",
     "一行一个整数 c。", "输出一个整数，表示华氏温度。",
     ["-100 ≤ c ≤ 100", "-1000 ≤ c ≤ 1000", "-10000 ≤ c ≤ 10000"])
def _(level, rng):
    lo, hi = [(-100, 100), (-1000, 1000), (-10000, 10000)][level]
    c = rng.randrange(lo, hi + 1, 5)
    return f"{c}\n", f"{9 * c // 5 + 32}\n"


@fmt("sec_to_hms", "秒数转时分秒", "输入一个非负整数表示秒数，把它换算成「小时:分钟:秒」的形式。"
     "小时、分钟、秒都用两位数字表示，不足两位时在左边补 0。",
     "一行一个整数 t。", "输出形如 01:02:03 的时间。",
     ["0 ≤ t ≤ 86399", "0 ≤ t ≤ 10^6", "0 ≤ t ≤ 10^8"])
def _(level, rng):
    t = rng.randint(0, [86399, 10 ** 6, 10 ** 8][level])
    return f"{t}\n", f"{t // 3600:02d}:{t % 3600 // 60:02d}:{t % 60:02d}\n"


@fmt("min_to_hm", "分钟转小时分钟", "输入一个非负整数表示分钟数，换算成多少小时多少分钟。",
     "一行一个整数 m。", "输出两个整数，依次为小时数和剩余分钟数，用空格分隔。",
     ["0 ≤ m ≤ 10000", "0 ≤ m ≤ 10^6", "0 ≤ m ≤ 10^9"])
def _(level, rng):
    m = rng.randint(0, [10000, 10 ** 6, 10 ** 9][level])
    return f"{m}\n", f"{m // 60} {m % 60}\n"


@fmt("cm_to_m_cm", "厘米转米和厘米", "输入一个非负整数表示厘米数，换算成多少米多少厘米。",
     "一行一个整数 cm。", "输出两个整数，依次为米数和剩余厘米数，用空格分隔。",
     ["0 ≤ cm ≤ 10000", "0 ≤ cm ≤ 10^6", "0 ≤ cm ≤ 10^9"])
def _(level, rng):
    cm = rng.randint(0, [10000, 10 ** 6, 10 ** 9][level])
    return f"{cm}\n", f"{cm // 100} {cm % 100}\n"


@fmt("days_to_weeks", "天数转星期", "输入一个非负整数表示天数，换算成多少周多少天。",
     "一行一个整数 d。", "输出两个整数，依次为周数和剩余天数，用空格分隔。",
     ["0 ≤ d ≤ 1000", "0 ≤ d ≤ 10^6", "0 ≤ d ≤ 10^9"])
def _(level, rng):
    d = rng.randint(0, [1000, 10 ** 6, 10 ** 9][level])
    return f"{d}\n", f"{d // 7} {d % 7}\n"


@fmt("money_split", "金额拆分", "输入一个非负整数表示金额（单位：分），输出它等于多少元、多少角、多少分。",
     "一行一个整数 total。", "输出三个整数，依次为元数、角数、分数，用空格分隔。",
     ["0 ≤ total ≤ 10000", "0 ≤ total ≤ 10^6", "0 ≤ total ≤ 10^9"])
def _(level, rng):
    total = rng.randint(0, [10000, 10 ** 6, 10 ** 9][level])
    return f"{total}\n", f"{total // 100} {total // 10 % 10} {total % 10}\n"


@fmt("price_qty", "总价计算", "输入商品的单价（整数元）和数量，输出总价，保留两位小数。",
     "一行两个正整数 price 和 count。", "输出一个实数，表示总价，保留两位小数。",
     ["1 ≤ price ≤ 100，1 ≤ count ≤ 100", "1 ≤ price ≤ 10^4，1 ≤ count ≤ 1000", "1 ≤ price ≤ 10^6，1 ≤ count ≤ 10^4"])
def _(level, rng):
    p_hi, c_hi = [(100, 100), (10 ** 4, 1000), (10 ** 6, 10 ** 4)][level]
    price = rng.randint(1, p_hi)
    count = rng.randint(1, c_hi)
    return f"{price} {count}\n", f"{price * count:.2f}\n"


@fmt("change", "找零计算", "用 100 元买一件价格为 price 元的商品，输出应找回的钱数，保留两位小数。",
     "一行一个正整数 price（不超过 100）。", "输出一个实数，表示找零金额，保留两位小数。",
     ["1 ≤ price ≤ 100", "1 ≤ price ≤ 100", "1 ≤ price ≤ 100"])
def _(level, rng):
    price = rng.randint(1, 100)
    return f"{price}\n", f"{100 - price:.2f}\n"


@fmt("discount", "打折计算", "输入商品原价（整数元）和折扣百分比 percent，实付金额为原价 × percent ÷ 100，"
     "输出实付金额并保留两位小数。",
     "一行两个正整数 price 和 percent。", "输出一个实数，表示实付金额，保留两位小数。",
     ["1 ≤ price ≤ 100，1 ≤ percent ≤ 100", "1 ≤ price ≤ 10^4，1 ≤ percent ≤ 100", "1 ≤ price ≤ 10^6，1 ≤ percent ≤ 100"])
def _(level, rng):
    hi = [100, 10 ** 4, 10 ** 6][level]
    price = rng.randint(1, hi)
    percent = rng.randint(1, 100)
    return f"{price} {percent}\n", f"{price * percent / 100:.2f}\n"


@fmt("split_bill", "均摊费用", "输入总费用（整数元）和人数，求每人应付金额，保留两位小数。"
     "数据保证每人应付金额最多有两位小数。",
     "一行两个正整数 total 和 people。", "输出一个实数，表示每人应付金额，保留两位小数。",
     ["1 ≤ total ≤ 1000，people ∈ {2, 4, 5}", "1 ≤ total ≤ 10^5，people ∈ {2, 4, 5, 8, 10}",
      "1 ≤ total ≤ 10^9，people ∈ {2, 4, 5, 8, 10, 20, 25}"])
def _(level, rng):
    total = rng.randint(1, [1000, 10 ** 5, 10 ** 9][level])
    people = rng.choice([2, 4, 5] if level == 0 else ([2, 4, 5, 8, 10] if level == 1 else [2, 4, 5, 8, 10, 20, 25]))
    return f"{total} {people}\n", f"{total / people:.2f}\n"


@fmt("km_to_m", "千米转米", "输入一个非负整数表示千米数，换算成米。",
     "一行一个整数 km。", "输出一个整数，表示米数。",
     ["0 ≤ km ≤ 1000", "0 ≤ km ≤ 10^6", "0 ≤ km ≤ 10^9"])
def _(level, rng):
    km = rng.randint(0, [1000, 10 ** 6, 10 ** 9][level])
    return f"{km}\n", f"{km * 1000}\n"


@fmt("hours_to_min", "小时转分钟", "输入一个非负整数表示小时数，换算成分钟。",
     "一行一个整数 h。", "输出一个整数，表示分钟数。",
     ["0 ≤ h ≤ 1000", "0 ≤ h ≤ 10^6", "0 ≤ h ≤ 10^9"])
def _(level, rng):
    h = rng.randint(0, [1000, 10 ** 6, 10 ** 9][level])
    return f"{h}\n", f"{h * 60}\n"


@fmt("zero_pad", "补零编号", "输入一个非负整数 n，输出它的 5 位编号形式：不足 5 位时在左边补 0。",
     "一行一个整数 n。", "输出一个 5 位数字字符串。",
     ["0 ≤ n ≤ 9", "0 ≤ n ≤ 9999", "0 ≤ n ≤ 99999"])
def _(level, rng):
    n = rng.randint(0, [9, 9999, 99999][level])
    return f"{n}\n", f"{n:05d}\n"


@fmt("sum_then_avg", "总和与平均值", "输入 n 个整数，先输出它们的总和，再输出平均值（保留两位小数）。",
     "第一行一个整数 n；第二行 n 个整数。",
     "输出一个整数和一个实数，依次为总和与平均值，平均值保留两位小数。",
     ["3 ≤ n ≤ 8，0 ≤ ai ≤ 100", "10 ≤ n ≤ 40，-1000 ≤ ai ≤ 1000", "100 ≤ n ≤ 400，-10000 ≤ ai ≤ 10000"],
     cx="O(n)")
def _(level, rng):
    n = rng.randint(*[(3, 8), (10, 40), (100, 400)][level])
    lo, hi = [(0, 100), (-1000, 1000), (-10000, 10000)][level]
    values = [rng.randint(lo, hi) for _ in range(n)]
    step = n // gcd2(100, n)
    candidate = (-sum(values[:-1])) % step
    while candidate < lo:
        candidate += step
    if candidate <= hi:
        values[-1] = candidate
    total = sum(values)
    return f"{n}\n{join_ints(values)}\n", f"{total} {total / n:.2f}\n"


@fmt("tri_area", "三角形面积", "输入三角形的底和高（正整数），输出面积，保留两位小数。",
     "一行两个正整数 base 和 height。", "输出一个实数，表示面积，保留两位小数。",
     ["1 ≤ base, height ≤ 100", "1 ≤ base, height ≤ 10^4", "1 ≤ base, height ≤ 10^6"])
def _(level, rng):
    hi = [100, 10 ** 4, 10 ** 6][level]
    b, h = rng.randint(1, hi), rng.randint(1, hi)
    return f"{b} {h}\n", f"{b * h / 2:.2f}\n"


@fmt("speed", "速度计算", "输入路程（整数千米）和用时（整数小时），输出速度（千米每小时），保留两位小数。"
     "数据保证速度最多有两位小数。",
     "一行两个正整数 distance 和 time。", "输出一个实数，表示速度，保留两位小数。",
     ["1 ≤ distance ≤ 100，time ∈ {2, 4, 5}", "1 ≤ distance ≤ 10^5，time ∈ {2, 4, 5, 8, 10}",
      "1 ≤ distance ≤ 10^9，time ∈ {2, 4, 5, 8, 10, 20, 25}"])
def _(level, rng):
    distance = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    time = rng.choice([2, 4, 5] if level == 0 else ([2, 4, 5, 8, 10] if level == 1 else [2, 4, 5, 8, 10, 20, 25]))
    return f"{distance} {time}\n", f"{distance / time:.2f}\n"


@fmt("hms_to_sec", "时分秒转秒数", "输入小时、分钟和秒，换算成总秒数。",
     "一行三个整数 h、m、s。", "输出一个整数，表示总秒数。",
     ["0 ≤ h ≤ 23，0 ≤ m ≤ 59，0 ≤ s ≤ 59", "0 ≤ h ≤ 10^5，0 ≤ m ≤ 59，0 ≤ s ≤ 59",
      "0 ≤ h ≤ 10^9，0 ≤ m ≤ 59，0 ≤ s ≤ 59"])
def _(level, rng):
    h = rng.randint(0, [23, 10 ** 5, 10 ** 9][level])
    m = rng.randint(0, 59)
    s = rng.randint(0, 59)
    return f"{h} {m} {s}\n", f"{h * 3600 + m * 60 + s}\n"


@fmt("rect_perimeter", "矩形周长", "输入矩形的长和宽（正整数），输出周长。",
     "一行两个正整数 w 和 h。", "输出一个整数，表示周长。",
     ["1 ≤ w, h ≤ 100", "1 ≤ w, h ≤ 10^6", "1 ≤ w, h ≤ 10^9"])
def _(level, rng):
    hi = [100, 10 ** 6, 10 ** 9][level]
    w, h = rng.randint(1, hi), rng.randint(1, hi)
    return f"{w} {h}\n", f"{2 * (w + h)}\n"


@fmt("exam_four", "四门课总分与平均分", "输入四门课的整数成绩，输出总分和平均分（保留两位小数）。",
     "一行四个整数，表示四门课的成绩。", "输出一个整数和一个实数，依次为总分与平均分，平均分保留两位小数。",
     ["0 ≤ 每门成绩 ≤ 100", "0 ≤ 每门成绩 ≤ 1000", "0 ≤ 每门成绩 ≤ 10000"])
def _(level, rng):
    hi = [100, 1000, 10000][level]
    scores = [rng.randint(0, hi) for _ in range(4)]
    return join_ints(scores) + "\n", f"{sum(scores)} {sum(scores) / 4:.2f}\n"


@fmt("ratio2", "两数之比", "输入两个正整数 a 和 b，输出 a 除以 b 的结果，保留两位小数。"
     "数据保证结果最多有两位小数。",
     "一行两个正整数 a 和 b。", "输出一个实数，表示 a ÷ b，保留两位小数。",
     ["1 ≤ a ≤ 100，b ∈ {2, 4, 5}", "1 ≤ a ≤ 10^5，b ∈ {2, 4, 5, 8, 10}",
      "1 ≤ a ≤ 10^9，b ∈ {2, 4, 5, 8, 10, 20, 25}"])
def _(level, rng):
    a = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    b = rng.choice([2, 4, 5] if level == 0 else ([2, 4, 5, 8, 10] if level == 1 else [2, 4, 5, 8, 10, 20, 25]))
    return f"{a} {b}\n", f"{a / b:.2f}\n"


# =====================================================================
# 7. 字符串基础（strb）
# =====================================================================
STRB_GEN = {}
STRB_CONS = {}
WLEN = [(3, 8), (10, 40), (50, 200)]


def strb(key, title, desc, inf, outf, cons, cat="程序设计入门", sub="字符串", cx="O(L)"):
    def deco(fn):
        STRB_GEN[key] = fn
        STRB_CONS[key] = cons
        fam(key, title, cat, sub, desc, inf, outf, "strb", {"f": key}, cx)
        return fn
    return deco


@cstr("strb")
def cstr_strb(level, p):
    return STRB_CONS[p["f"]][level]


@engine("strb")
def gen_strb(level, rng, p):
    return STRB_GEN[p["f"]](level, rng)


S_LEN_TEXT = ["1 ≤ |s| ≤ 100", "1 ≤ |s| ≤ 1000", "1 ≤ |s| ≤ 10^5"]


@strb("str_len", "字符串长度", "输入一个只含小写字母的字符串 s，输出它的长度。",
      "一行一个字符串 s。", "输出一个整数，表示 s 的长度。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", f"{len(s)}\n"


@strb("str_reverse", "字符串反转", "输入一个只含小写字母的字符串 s，把它倒过来输出。",
      "一行一个字符串 s。", "输出一个字符串，表示反转后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", s[::-1] + "\n"


@strb("str_upper", "转大写", "输入一个只含小写字母的字符串 s，输出它的大写形式。",
      "一行一个字符串 s。", "输出一个字符串，表示 s 的大写形式。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", s.upper() + "\n"


@strb("str_lower", "转小写", "输入一个只含大写字母的字符串 s，输出它的小写形式。",
      "一行一个字符串 s。", "输出一个字符串，表示 s 的小写形式。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level], alphabet="ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return f"{s}\n", s.lower() + "\n"


@strb("str_swapcase", "大小写互换", "输入一个只含字母的字符串 s，把其中的大写字母改成小写、小写字母改成大写后输出。",
      "一行一个字符串 s。", "输出一个字符串，表示大小写互换后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level], alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return f"{s}\n", s.swapcase() + "\n"


@strb("str_vowels", "统计元音字母", "输入一个只含小写字母的字符串 s，统计其中元音字母 a、e、i、o、u 的个数。",
      "一行一个字符串 s。", "输出一个整数，表示元音字母的个数。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", f"{sum(1 for ch in s if ch in 'aeiou')}\n"


@strb("str_count_char", "统计指定字符", "输入一个只含小写字母的字符串 s 和一个字符 ch，统计 ch 在 s 中出现的次数。",
      "第一行一个字符串 s；第二行一个字符 ch。", "输出一个整数，表示 ch 出现的次数。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    ch = rng.choice("abcdefghijklmnopqrstuvwxyz")
    return f"{s}\n{ch}\n", f"{s.count(ch)}\n"


@strb("str_first_char", "首字符", "输入一个非空字符串 s（不含空格），输出它的第一个字符。",
      "一行一个字符串 s。", "输出一个字符，表示 s 的第一个字符。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", s[0] + "\n"


@strb("str_last_char", "末字符", "输入一个非空字符串 s（不含空格），输出它的最后一个字符。",
      "一行一个字符串 s。", "输出一个字符，表示 s 的最后一个字符。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", s[-1] + "\n"


@strb("str_char_at", "指定位置的字符", "输入一个字符串 s 和一个整数 i，输出 s 中第 i 个字符（下标从 1 开始）。",
      "第一行一个字符串 s；第二行一个整数 i。", "输出一个字符，表示 s 的第 i 个字符。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    i = rng.randint(1, len(s))
    return f"{s}\n{i}\n", s[i - 1] + "\n"


@strb("str_substring", "截取子串", "输入一个字符串 s 和两个整数 l、r，输出 s 中第 l 个到第 r 个字符组成的子串"
      "（下标从 1 开始，包含两端）。",
      "第一行一个字符串 s；第二行两个整数 l 和 r。", "输出一个字符串，表示截取出的子串。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    l = rng.randint(1, len(s))
    r = rng.randint(l, len(s))
    return f"{s}\n{l} {r}\n", s[l - 1:r] + "\n"


@strb("str_concat", "连接两个字符串", "输入两个不含空格的字符串 s 和 t，把它们直接连接后输出。",
      "一行两个字符串 s 和 t。", "输出一个字符串，表示 s 与 t 连接的结果。",
      ["1 ≤ |s|, |t| ≤ 8", "1 ≤ |s|, |t| ≤ 40", "1 ≤ |s|, |t| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    t = word(rng, *WLEN[level])
    return f"{s} {t}\n", s + t + "\n"


@strb("str_repeat", "重复字符串", "输入一个不含空格的字符串 s 和一个正整数 k，把 s 重复 k 次后输出。",
      "第一行一个字符串 s；第二行一个整数 k。", "输出一个字符串，表示重复 k 次的结果。",
      ["1 ≤ |s| ≤ 8，1 ≤ k ≤ 5", "1 ≤ |s| ≤ 40，1 ≤ k ≤ 5", "1 ≤ |s| ≤ 200，1 ≤ k ≤ 5"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    k = rng.randint(1, 5)
    return f"{s}\n{k}\n", s * k + "\n"


@strb("str_palindrome", "回文字符串判断", "输入一个只含小写字母的字符串 s，判断它是不是回文串（正着读和倒着读相同）。",
      "一行一个字符串 s。", "如果 s 是回文串输出「是」，否则输出「不是」。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", ("是\n" if s == s[::-1] else "不是\n")


@strb("str_digit_sum", "数字字符串求和", "输入一个只含数字的字符串 s，求它所有数位之和。",
      "一行一个数字字符串 s。", "输出一个整数，表示各位数字之和。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = "".join(rng.choice("0123456789") for _ in range(rng.randint(*WLEN[level])))
    return f"{s}\n", f"{sum(int(ch) for ch in s)}\n"


@strb("str_word_count", "单词个数", "输入一行由小写字母单词组成的句子，单词之间用一个空格分隔，"
      "统计其中单词的个数。",
      "一行一个句子，单词之间用单个空格分隔。", "输出一个整数，表示单词个数。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    return f"{text}\n", f"{len(text.split())}\n"


@strb("str_replace_char", "替换字符", "输入一个字符串 s 和两个字符 x、y，把 s 中所有的 x 替换成 y 后输出。",
      "第一行一个字符串 s；第二行两个字符 x 和 y。", "输出一个字符串，表示替换后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    x = rng.choice("abcdefghijklmnopqrstuvwxyz")
    y = rng.choice("abcdefghijklmnopqrstuvwxyz")
    return f"{s}\n{x} {y}\n", s.replace(x, y) + "\n"


@strb("str_remove_char", "删除指定字符", "输入一个字符串 s 和一个字符 ch，删除 s 中所有的 ch 后输出（结果可能为空字符串）。",
      "第一行一个字符串 s；第二行一个字符 ch。", "输出一个字符串，表示删除后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    ch = rng.choice("abcdefghijklmnopqrstuvwxyz")
    return f"{s}\n{ch}\n", (s.replace(ch, "") + "\n")


@strb("str_first_upper", "首字母大写", "输入一个只含小写字母的字符串 s，把它的第一个字母改成大写后输出，其余字母不变。",
      "一行一个字符串 s。", "输出一个字符串，表示首字母大写后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", s[0].upper() + s[1:] + "\n"


@strb("str_compare", "字符串比较", "输入两个只含小写字母的字符串 s 和 t，按字典序比较它们的大小。"
      "字典序与英文词典的顺序相同。",
      "一行两个字符串 s 和 t。", "如果 s 小于 t 输出「小于」，相等输出「等于」，大于输出「大于」。",
      ["1 ≤ |s|, |t| ≤ 8", "1 ≤ |s|, |t| ≤ 40", "1 ≤ |s|, |t| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    t = word(rng, *WLEN[level])
    text = "小于" if s < t else ("等于" if s == t else "大于")
    return f"{s} {t}\n", f"{text}\n"


@strb("str_char_code", "字符编码", "输入一个可见字符（字母、数字或标点符号，不含空格），输出它的 ASCII 编码。",
      "一行一个字符。", "输出一个整数，表示该字符的 ASCII 编码。",
      ["1 ≤ |s| = 1", "1 ≤ |s| = 1", "1 ≤ |s| = 1"])
def _(level, rng):
    ch = rng.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789!@#$%")
    return f"{ch}\n", f"{ord(ch)}\n"


@strb("str_char_from_code", "编码转字符", "输入一个 65 到 90 之间的整数，输出它对应的 ASCII 字符（大写字母）。",
      "一行一个整数 code。", "输出一个字符，表示对应的 ASCII 字符。",
      ["65 ≤ code ≤ 90", "65 ≤ code ≤ 90", "65 ≤ code ≤ 90"])
def _(level, rng):
    code = rng.randint(65, 90)
    return f"{code}\n", chr(code) + "\n"


@strb("str_count_upper", "统计大写字母", "输入一个只含字母的字符串 s，统计其中大写字母的个数。",
      "一行一个字符串 s。", "输出一个整数，表示大写字母的个数。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level], alphabet="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ")
    return f"{s}\n", f"{sum(1 for ch in s if ch.isupper())}\n"


@strb("str_longest_word", "最长单词", "输入一行由小写字母单词组成的句子（单词之间用单个空格分隔），"
      "输出最长的单词。如果有多个最长的单词，输出最先出现的那个。",
      "一行一个句子。", "输出一个字符串，表示最长的单词。",
      ["1 ≤ 单词数 ≤ 8，1 ≤ 单词长度 ≤ 6", "1 ≤ 单词数 ≤ 20，1 ≤ 单词长度 ≤ 10",
       "1 ≤ 单词数 ≤ 50，1 ≤ 单词长度 ≤ 20"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    wmax = [6, 10, 20][level]
    words = [word(rng, 1, wmax) for _ in range(rng.randint(lo, hi))]
    text = " ".join(words)
    best = words[0]
    for w in words[1:]:
        if len(w) > len(best):
            best = w
    return f"{text}\n", best + "\n"


@strb("str_reverse_words", "单词逆序", "输入一行由小写字母单词组成的句子（单词之间用单个空格分隔），"
      "把单词的先后顺序颠倒后输出，单词内部字母顺序不变。",
      "一行一个句子。", "输出一个字符串，表示单词逆序后的句子，单词之间用单个空格分隔。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    return f"{text}\n", " ".join(reversed(text.split())) + "\n"


@strb("str_starts_with", "前缀判断", "输入两个不含空格的字符串 s 和 t，判断 s 是否以 t 开头。",
      "一行两个字符串 s 和 t。", "如果 s 以 t 开头输出「是」，否则输出「不是」。",
      ["1 ≤ |s|, |t| ≤ 8", "1 ≤ |s|, |t| ≤ 40", "1 ≤ |s|, |t| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    if rng.random() < 0.5:
        cut = rng.randint(1, len(s))
        t = s[:cut]
    else:
        t = word(rng, 1, min(6, WLEN[level][1]))
    return f"{s} {t}\n", ("是\n" if s.startswith(t) else "不是\n")


@strb("str_ends_with", "后缀判断", "输入两个不含空格的字符串 s 和 t，判断 s 是否以 t 结尾。",
      "一行两个字符串 s 和 t。", "如果 s 以 t 结尾输出「是」，否则输出「不是」。",
      ["1 ≤ |s|, |t| ≤ 8", "1 ≤ |s|, |t| ≤ 40", "1 ≤ |s|, |t| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    if rng.random() < 0.5:
        cut = rng.randint(1, len(s))
        t = s[len(s) - cut:]
    else:
        t = word(rng, 1, min(6, WLEN[level][1]))
    return f"{s} {t}\n", ("是\n" if s.endswith(t) else "不是\n")


@strb("str_index_of", "查找字符位置", "输入一个字符串 s 和一个字符 ch，输出 ch 第一次出现的位置"
      "（下标从 1 开始）；如果 ch 不在 s 中，输出 0。",
      "第一行一个字符串 s；第二行一个字符 ch。", "输出一个整数，表示 ch 第一次出现的下标，找不到输出 0。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    ch = rng.choice("abcdefghijklmnopqrstuvwxyz")
    pos = s.find(ch)
    return f"{s}\n{ch}\n", f"{pos + 1 if pos >= 0 else 0}\n"


@strb("str_capitalize_words", "单词首字母大写", "输入一行由小写字母单词组成的句子（单词之间用单个空格分隔），"
      "把每个单词的首字母改成大写后输出，其余字母不变。",
      "一行一个句子。", "输出一个字符串，表示处理后的句子。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    return f"{text}\n", " ".join(w[0].upper() + w[1:] for w in text.split()) + "\n"


@strb("str_contains", "子串判断", "输入两个不含空格的字符串 s 和 t，判断 t 是否在 s 中出现过。",
      "一行两个字符串 s 和 t。", "如果 t 是 s 的子串输出「是」，否则输出「不是」。",
      ["1 ≤ |s|, |t| ≤ 8", "1 ≤ |s|, |t| ≤ 40", "1 ≤ |s|, |t| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level])
    if len(s) >= 2 and rng.random() < 0.5:
        l = rng.randint(0, len(s) - 2)
        r = rng.randint(l + 1, len(s))
        t = s[l:r]
    else:
        t = word(rng, 1, min(6, WLEN[level][1]))
    return f"{s} {t}\n", ("是\n" if t in s else "不是\n")


@strb("str_count_letters", "统计字母个数", "输入一个由字母和数字组成的字符串 s，统计其中字母的个数。",
      "一行一个字符串 s。", "输出一个整数，表示字母的个数。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level], alphabet="abcdefghijklmnopqrstuvwxyz0123456789")
    return f"{s}\n", f"{sum(1 for ch in s if ch.isalpha())}\n"


@strb("str_count_digits_in_str", "统计数字字符", "输入一个由字母和数字组成的字符串 s，统计其中数字字符的个数。",
      "一行一个字符串 s。", "输出一个整数，表示数字字符的个数。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, *WLEN[level], alphabet="abcdefghijklmnopqrstuvwxyz0123456789")
    return f"{s}\n", f"{sum(1 for ch in s if ch.isdigit())}\n"


@strb("str_initials", "提取单词首字母", "输入一行由小写字母单词组成的句子（单词之间用单个空格分隔），"
      "依次取出每个单词的首字母并改成大写，连接成一个字符串输出。",
      "一行一个句子。", "输出一个字符串，表示各单词首字母的大写形式。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    return f"{text}\n", "".join(w[0].upper() for w in text.split()) + "\n"


@strb("str_sort_chars", "字符排序", "输入一个只含小写字母的字符串 s，把其中所有字符按字典序从小到大排列后输出。",
      "一行一个字符串 s。", "输出一个字符串，表示排序后的结果。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"], cx="O(L log L)")
def _(level, rng):
    s = word(rng, *WLEN[level])
    return f"{s}\n", "".join(sorted(s)) + "\n"


# =====================================================================
# 8. 打印图形（graphic）
# =====================================================================
GRAF_GEN = {}
GRAF_CONS = {}
GRAF_N = [(3, 5), (5, 8), (8, 12)]


def graphic(key, title, desc, inf, outf, cons, cx="O(n^2)"):
    def deco(fn):
        GRAF_GEN[key] = fn
        GRAF_CONS[key] = cons
        fam(key, title, "程序设计入门", "打印图形", desc, inf, outf, "graphic", {"f": key}, cx)
        return fn
    return deco


@cstr("graphic")
def cstr_graphic(level, p):
    return GRAF_CONS[p["f"]][level]


@engine("graphic")
def gen_graphic(level, rng, p):
    return GRAF_GEN[p["f"]](level, rng)


def _blk(rows):
    return "\n".join(rows) + "\n"


@graphic("g_rect", "打印实心矩形", "输入两个正整数 n 和 m，输出 n 行，每行 m 个星号（*）。",
         "一行两个整数 n 和 m。", "输出 n 行，每行 m 个星号。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(*GRAF_N[level])
    return f"{n} {m}\n", _blk(["*" * m for _ in range(n)])


@graphic("g_hollow_rect", "打印空心矩形", "输入两个正整数 n 和 m（均不小于 3），输出一个 n 行 m 列的空心矩形："
         "第一行、最后一行以及每行的第一个和最后一个位置是星号（*），其余位置是空格。",
         "一行两个整数 n 和 m。", "输出 n 行，每行 m 个字符。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(*GRAF_N[level])
    rows = []
    for i in range(n):
        if i == 0 or i == n - 1:
            rows.append("*" * m)
        else:
            rows.append("*" + " " * (m - 2) + "*")
    return f"{n} {m}\n", _blk(rows)


@graphic("g_right_tri", "打印直角三角形", "输入一个正整数 n，输出 n 行直角三角形，第 i 行有 i 个星号（*）。",
         "一行一个整数 n。", "输出 n 行，第 i 行有 i 个星号。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk(["*" * i for i in range(1, n + 1)])


@graphic("g_inv_right_tri", "打印倒直角三角形", "输入一个正整数 n，输出 n 行倒直角三角形，第 i 行有 n − i + 1 个星号（*）。",
         "一行一个整数 n。", "输出 n 行，第 i 行有 n − i + 1 个星号。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk(["*" * (n - i + 1) for i in range(1, n + 1)])


@graphic("g_iso_tri", "打印等腰三角形", "输入一个正整数 n，输出 n 行等腰三角形：第 i 行先输出 n − i 个空格，"
         "再输出 2 × i − 1 个星号（*）。",
         "一行一个整数 n。", "输出 n 行，每行由空格和星号组成。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" " * (n - i) + "*" * (2 * i - 1) for i in range(1, n + 1)])


@graphic("g_inv_iso_tri", "打印倒等腰三角形", "输入一个正整数 n，输出 n 行倒等腰三角形：第 i 行先输出 i − 1 个空格，"
         "再输出 2 × (n − i) + 1 个星号（*）。",
         "一行一个整数 n。", "输出 n 行，每行由空格和星号组成。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(1, n + 1)])


@graphic("g_diamond", "打印菱形", "输入一个正整数 n，输出一个菱形：前 n 行与等腰三角形相同（第 i 行 n − i 个空格"
         "加 2 × i − 1 个星号），后 n − 1 行再从大到小排列。",
         "一行一个整数 n。", "输出 2 × n − 1 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    rows = [" " * (n - i) + "*" * (2 * i - 1) for i in range(1, n + 1)]
    rows += [" " * (n - i) + "*" * (2 * i - 1) for i in range(n - 1, 0, -1)]
    return f"{n}\n", _blk(rows)


@graphic("g_num_tri", "打印数字三角形", "输入一个正整数 n，输出 n 行：第 i 行输出 1 到 i，数字之间用一个空格分隔。",
         "一行一个整数 n。", "输出 n 行数字。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" ".join(str(k) for k in range(1, i + 1)) for i in range(1, n + 1)])


@graphic("g_num_square", "打印数字方阵", "输入一个正整数 n，输出 n 行，每行都是 1 到 n，数字之间用一个空格分隔。",
         "一行一个整数 n。", "输出 n 行数字。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    row = " ".join(str(k) for k in range(1, n + 1))
    return f"{n}\n", _blk([row] * n)


@graphic("g_square_char", "打印字符方阵", "输入一个正整数 n 和一个字符 c，输出 n 行，每行 n 个字符 c。",
         "第一行一个整数 n；第二行一个字符 c。", "输出 n 行字符。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    c = rng.choice("#@$%&")
    return f"{n}\n{c}\n", _blk([c * n] * n)


@graphic("g_checker", "打印棋盘", "输入两个正整数 n 和 m，输出 n 行 m 列的棋盘。对第 i 行第 j 列（i、j 都从 1 开始），"
         "如果 i + j 是偶数就输出星号（*），否则输出减号（-）。",
         "一行两个整数 n 和 m。", "输出 n 行，每行 m 个字符。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(*GRAF_N[level])
    rows = ["".join("*" if (i + j) % 2 == 0 else "-" for j in range(1, m + 1)) for i in range(1, n + 1)]
    return f"{n} {m}\n", _blk(rows)


@graphic("g_parallelogram", "打印平行四边形", "输入两个正整数 n 和 m，输出 n 行平行四边形：第 i 行先输出 n − i 个空格，"
         "再输出 m 个星号（*）。",
         "一行两个整数 n 和 m。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(3, 6)
    return f"{n} {m}\n", _blk([" " * (n - i) + "*" * m for i in range(1, n + 1)])


@graphic("g_hollow_square", "打印空心正方形", "输入一个正整数 n（不小于 3），输出一个 n 行 n 列的空心正方形："
         "第一行和最后一行输出 n 个星号（*），中间各行只在首尾输出星号，其余位置是空格。",
         "一行一个整数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    rows = ["*" * n] + ["*" + " " * (n - 2) + "*" for _ in range(n - 2)] + ["*" * n]
    return f"{n}\n", _blk(rows)


@graphic("g_x_shape", "打印 X 形", "输入一个奇数 n，输出 n 行 n 列图形：第 i 行第 j 列（都从 1 开始），"
         "如果 j 等于 i 或者 j 等于 n − i + 1 就输出星号（*），否则输出空格。",
         "一行一个奇数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 9", "9 ≤ n ≤ 13"], cx="O(n^2)")
def _(level, rng):
    n = rng.randrange(GRAF_N[level][0], GRAF_N[level][1] + 1, 2)
    rows = []
    for i in range(1, n + 1):
        rows.append("".join("*" if (j == i or j == n - i + 1) else " " for j in range(1, n + 1)))
    return f"{n}\n", _blk(rows)


@graphic("g_hourglass", "打印沙漏", "输入一个奇数 n，输出一个沙漏：上面 n 行依次为 0 到 n − 1 个前导空格和"
         "2 × (n − i) + 1 个星号（第 i 行，i 从 1 开始），下面 n − 1 行从小到大排列。",
         "一行一个奇数 n。", "输出 2 × n − 1 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 9", "9 ≤ n ≤ 13"])
def _(level, rng):
    n = rng.randrange(GRAF_N[level][0], GRAF_N[level][1] + 1, 2)
    rows = [" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(1, n + 1)]
    rows += [" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(n - 1, 0, -1)]
    return f"{n}\n", _blk(rows)


@graphic("g_staircase", "打印右对齐阶梯", "输入一个正整数 n，输出 n 行：第 i 行先输出 n − i 个空格，"
         "再输出 i 个星号（*）。",
         "一行一个整数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" " * (n - i) + "*" * i for i in range(1, n + 1)])


@graphic("g_pyramid_num", "打印数字金字塔", "输入一个正整数 n，输出 n 行：第 i 行先输出 n − i 个空格，"
         "再输出 1 到 i，数字之间用一个空格分隔。",
         "一行一个整数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    rows = [" " * (n - i) + " ".join(str(k) for k in range(1, i + 1)) for i in range(1, n + 1)]
    return f"{n}\n", _blk(rows)


@graphic("g_hollow_tri", "打印空心直角三角形", "输入一个正整数 n（不小于 3），输出 n 行空心直角三角形："
         "第 1 行和最后一行是连续的星号；中间第 i 行先输出一个星号，再输出 i − 2 个空格，最后输出一个星号。",
         "一行一个整数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    rows = ["*"]
    for i in range(2, n):
        rows.append("*" + " " * (i - 2) + "*")
    rows.append("*" * n)
    return f"{n}\n", _blk(rows)


@graphic("g_number_grid", "打印连续数字方阵", "输入两个正整数 n 和 m，输出 n 行，每行 m 个整数，"
         "从 1 开始按行依次递增，同一行的数字之间用一个空格分隔。",
         "一行两个整数 n 和 m。", "输出 n 行数字。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(3, 6)
    value = 1
    rows = []
    for _ in range(n):
        rows.append(" ".join(str(value + k) for k in range(m)))
        value += m
    return f"{n} {m}\n", _blk(rows)


@graphic("g_frame", "打印边框方阵", "输入两个正整数 n 和 m（均不小于 3），输出 n 行 m 列图形："
         "最外一圈是星号（*），内部是点号（.）。",
         "一行两个整数 n 和 m。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "5 ≤ n ≤ 8，5 ≤ m ≤ 8", "8 ≤ n ≤ 12，8 ≤ m ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    m = rng.randint(*GRAF_N[level])
    rows = []
    for i in range(1, n + 1):
        if i == 1 or i == n:
            rows.append("*" * m)
        else:
            rows.append("*" + "." * (m - 2) + "*")
    return f"{n} {m}\n", _blk(rows)


# =====================================================================
# 9. 进制与位运算（bits / base）
# =====================================================================
BITS_GEN = {}
BITS_CONS = {}


def bits(key, title, desc, inf, outf, cons, cx="O(1)"):
    def deco(fn):
        BITS_GEN[key] = fn
        BITS_CONS[key] = cons
        fam(key, title, "数学", "进制与位运算", desc, inf, outf, "bits", {"f": key}, cx)
        return fn
    return deco


@cstr("bits")
def cstr_bits(level, p):
    return BITS_CONS[p["f"]][level]


@engine("bits")
def gen_bits(level, rng, p):
    return BITS_GEN[p["f"]](level, rng)


BITS_N = [(0, 1023), (0, 10 ** 6), (0, 2 ** 31 - 1)]
BITS_T = ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 2^31 − 1"]
BITS_I = ["0 ≤ i ≤ 9", "0 ≤ i ≤ 19", "0 ≤ i ≤ 30"]


@bits("bit_and", "按位与", "输入两个非负整数 a 和 b，输出 a 与 b 按位与的结果。",
      "一行两个整数 a 和 b。", "输出一个整数，表示 a & b。",
      ["0 ≤ a, b ≤ 1023", "0 ≤ a, b ≤ 10^6", "0 ≤ a, b ≤ 2^31 − 1"])
def _(level, rng):
    a, b = rng.randint(*BITS_N[level]), rng.randint(*BITS_N[level])
    return f"{a} {b}\n", f"{a & b}\n"


@bits("bit_or", "按位或", "输入两个非负整数 a 和 b，输出 a 与 b 按位或的结果。",
      "一行两个整数 a 和 b。", "输出一个整数，表示 a | b。",
      ["0 ≤ a, b ≤ 1023", "0 ≤ a, b ≤ 10^6", "0 ≤ a, b ≤ 2^31 − 1"])
def _(level, rng):
    a, b = rng.randint(*BITS_N[level]), rng.randint(*BITS_N[level])
    return f"{a} {b}\n", f"{a | b}\n"


@bits("bit_xor", "按位异或", "输入两个非负整数 a 和 b，输出 a 与 b 按位异或的结果。",
      "一行两个整数 a 和 b。", "输出一个整数，表示 a ^ b。",
      ["0 ≤ a, b ≤ 1023", "0 ≤ a, b ≤ 10^6", "0 ≤ a, b ≤ 2^31 − 1"])
def _(level, rng):
    a, b = rng.randint(*BITS_N[level]), rng.randint(*BITS_N[level])
    return f"{a} {b}\n", f"{a ^ b}\n"


@bits("bit_shl", "左移运算", "输入两个非负整数 a 和 b，输出 a 左移 b 位的结果，即 a × 2^b。",
      "一行两个整数 a 和 b。", "输出一个整数，表示 a << b。",
      ["0 ≤ a ≤ 1023，0 ≤ b ≤ 9", "0 ≤ a ≤ 10^5，0 ≤ b ≤ 10", "0 ≤ a ≤ 2^30，0 ≤ b ≤ 10"])
def _(level, rng):
    a = rng.randint(0, [1023, 10 ** 5, 2 ** 30][level])
    b = rng.randint(0, [9, 10, 10][level])
    return f"{a} {b}\n", f"{a << b}\n"


@bits("bit_shr", "右移运算", "输入两个非负整数 a 和 b，输出 a 右移 b 位的结果，即 a 除以 2^b 向下取整。",
      "一行两个整数 a 和 b。", "输出一个整数，表示 a >> b。",
      ["0 ≤ a ≤ 1023，0 ≤ b ≤ 9", "0 ≤ a ≤ 10^6，0 ≤ b ≤ 19", "0 ≤ a ≤ 2^31 − 1，0 ≤ b ≤ 30"])
def _(level, rng):
    a = rng.randint(*BITS_N[level])
    b = rng.randint(0, [9, 19, 30][level])
    return f"{a} {b}\n", f"{a >> b}\n"


@bits("bit_lowbit", "最低位的 1", "输入一个正整数 n，输出只保留 n 二进制最低位的 1 所得到的数（即 n 与 −n 按位与）。",
      "一行一个整数 n。", "输出一个整数，表示 n 的最低位的 1 对应的值。",
      ["1 ≤ n ≤ 1023", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 2^31 − 1"])
def _(level, rng):
    n = rng.randint(1, [1023, 10 ** 6, 2 ** 31 - 1][level])
    return f"{n}\n", f"{n & -n}\n"


@bits("bit_popcount", "二进制中 1 的个数", "输入一个非负整数 n，统计它二进制表示中 1 的个数。",
      "一行一个整数 n。", "输出一个整数，表示二进制中 1 的个数。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 2^31 − 1"])
def _(level, rng):
    n = rng.randint(*BITS_N[level])
    return f"{n}\n", f"{bin(n).count('1')}\n"


@bits("bit_is_pow2", "判断 2 的幂", "输入一个正整数 n，判断它是不是 2 的整数次幂。",
      "一行一个整数 n。", "如果 n 是 2 的整数次幂输出「是」，否则输出「不是」。",
      ["1 ≤ n ≤ 1023", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(1, [1023, 10 ** 6, 10 ** 9][level])
    ok = n > 0 and n & (n - 1) == 0
    return f"{n}\n", ("是\n" if ok else "不是\n")


@bits("bit_set", "把某一位设为 1", "输入一个非负整数 n 和一个位下标 i（从 0 开始），把 n 的第 i 位设为 1 后输出。",
      "一行两个整数 n 和 i。", "输出一个整数，表示操作后的结果。",
      ["0 ≤ n ≤ 1023，0 ≤ i ≤ 9", "0 ≤ n ≤ 10^6，0 ≤ i ≤ 19", "0 ≤ n ≤ 10^9，0 ≤ i ≤ 20"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    i = rng.randint(0, [9, 19, 20][level])
    return f"{n} {i}\n", f"{n | (1 << i)}\n"


@bits("bit_clear", "把某一位设为 0", "输入一个非负整数 n 和一个位下标 i（从 0 开始），把 n 的第 i 位设为 0 后输出。",
      "一行两个整数 n 和 i。", "输出一个整数，表示操作后的结果。",
      ["0 ≤ n ≤ 1023，0 ≤ i ≤ 9", "0 ≤ n ≤ 10^6，0 ≤ i ≤ 19", "0 ≤ n ≤ 10^9，0 ≤ i ≤ 20"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    i = rng.randint(0, [9, 19, 20][level])
    return f"{n} {i}\n", f"{n & ~(1 << i)}\n"


@bits("bit_toggle", "翻转某一位", "输入一个非负整数 n 和一个位下标 i（从 0 开始），把 n 的第 i 位取反后输出。",
      "一行两个整数 n 和 i。", "输出一个整数，表示操作后的结果。",
      ["0 ≤ n ≤ 1023，0 ≤ i ≤ 9", "0 ≤ n ≤ 10^6，0 ≤ i ≤ 19", "0 ≤ n ≤ 10^9，0 ≤ i ≤ 20"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    i = rng.randint(0, [9, 19, 20][level])
    return f"{n} {i}\n", f"{n ^ (1 << i)}\n"


@bits("bit_get", "读取某一位", "输入一个非负整数 n 和一个位下标 i（从 0 开始），输出 n 的第 i 位（0 或 1）。",
      "一行两个整数 n 和 i。", "输出 0 或 1。",
      ["0 ≤ n ≤ 1023，0 ≤ i ≤ 9", "0 ≤ n ≤ 10^6，0 ≤ i ≤ 19", "0 ≤ n ≤ 10^9，0 ≤ i ≤ 20"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    i = rng.randint(0, [9, 19, 20][level])
    return f"{n} {i}\n", f"{(n >> i) & 1}\n"


@bits("bit_clear_low", "去掉最低位的 1", "输入一个正整数 n，输出去掉二进制最低位 1 之后的数（即 n 与 n − 1 按位与）。",
      "一行一个整数 n。", "输出一个整数，表示去掉最低位 1 后的结果。",
      ["1 ≤ n ≤ 1023", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(1, [1023, 10 ** 6, 10 ** 9][level])
    return f"{n}\n", f"{n & (n - 1)}\n"


@bits("bit_to_bin", "转二进制字符串", "输入一个非负整数 n，输出它的二进制表示（不含前导零）。",
      "一行一个整数 n。", "输出一个由 0 和 1 组成的字符串。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(*BITS_N[level])
    return f"{n}\n", f"{bin(n)[2:]}\n"


# =====================================================================
# 10. 坐标与几何（geo）
# =====================================================================
GEO_GEN = {}
GEO_CONS = {}


def geo(key, title, desc, inf, outf, cons, cx="O(1)"):
    def deco(fn):
        GEO_GEN[key] = fn
        GEO_CONS[key] = cons
        fam(key, title, "程序设计入门", "变量与运算", desc, inf, outf, "geo", {"f": key}, cx)
        return fn
    return deco


@cstr("geo")
def cstr_geo(level, p):
    return GEO_CONS[p["f"]][level]


@engine("geo")
def gen_geo(level, rng, p):
    return GEO_GEN[p["f"]](level, rng)


GEO_R = [(-100, 100), (-10 ** 4, 10 ** 4), (-10 ** 9, 10 ** 9)]
GEO_T = ["-100 ≤ x, y ≤ 100", "-10^4 ≤ x, y ≤ 10^4", "-10^9 ≤ x, y ≤ 10^9"]


@geo("geo_manhattan", "曼哈顿距离", "输入两个点的坐标 (x1, y1) 和 (x2, y2)，输出它们的曼哈顿距离，"
      "即 |x1 − x2| + |y1 − y2|。",
      "一行四个整数 x1、y1、x2、y2。", "输出一个整数，表示曼哈顿距离。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    x1, y1, x2, y2 = (rng.randint(*GEO_R[level]) for _ in range(4))
    return f"{x1} {y1} {x2} {y2}\n", f"{abs(x1 - x2) + abs(y1 - y2)}\n"


@geo("geo_chebyshev", "切比雪夫距离", "输入两个点的坐标 (x1, y1) 和 (x2, y2)，输出它们的切比雪夫距离，"
      "即 max(|x1 − x2|, |y1 − y2|)。",
      "一行四个整数 x1、y1、x2、y2。", "输出一个整数，表示切比雪夫距离。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    x1, y1, x2, y2 = (rng.randint(*GEO_R[level]) for _ in range(4))
    return f"{x1} {y1} {x2} {y2}\n", f"{max(abs(x1 - x2), abs(y1 - y2))}\n"


@geo("geo_midpoint", "两点中点", "输入两个点的坐标 (x1, y1) 和 (x2, y2)，输出它们的中点坐标，保留两位小数。",
      "一行四个整数 x1、y1、x2、y2。", "输出两个实数，依次为中点的横坐标和纵坐标，保留两位小数。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    x1, y1, x2, y2 = (rng.randint(*GEO_R[level]) for _ in range(4))
    return f"{x1} {y1} {x2} {y2}\n", f"{(x1 + x2) / 2:.2f} {(y1 + y2) / 2:.2f}\n"


@geo("geo_dist2", "两点距离的平方", "输入两个点的坐标 (x1, y1) 和 (x2, y2)，输出它们欧氏距离的平方。",
      "一行四个整数 x1、y1、x2、y2。", "输出一个整数，表示 (x1−x2)² + (y1−y2)²。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    x1, y1, x2, y2 = (rng.randint(*GEO_R[level]) for _ in range(4))
    return f"{x1} {y1} {x2} {y2}\n", f"{(x1 - x2) ** 2 + (y1 - y2) ** 2}\n"


@geo("geo_rect_area", "轴对齐矩形面积", "输入矩形的左下角 (x1, y1) 和右上角 (x2, y2)，输出矩形面积。"
      "数据保证 x1 < x2 且 y1 < y2。",
      "一行四个整数 x1、y1、x2、y2。", "输出一个整数，表示面积。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x1 = rng.randint(lo, hi - 1)
    x2 = rng.randint(x1 + 1, hi)
    y1 = rng.randint(lo, hi - 1)
    y2 = rng.randint(y1 + 1, hi)
    return f"{x1} {y1} {x2} {y2}\n", f"{(x2 - x1) * (y2 - y1)}\n"


@geo("geo_rect_peri", "轴对齐矩形周长", "输入矩形的左下角 (x1, y1) 和右上角 (x2, y2)，输出矩形周长。"
      "数据保证 x1 < x2 且 y1 < y2。",
      "一行四个整数 x1、y1、x2、y2。", "输出一个整数，表示周长。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x1 = rng.randint(lo, hi - 1)
    x2 = rng.randint(x1 + 1, hi)
    y1 = rng.randint(lo, hi - 1)
    y2 = rng.randint(y1 + 1, hi)
    return f"{x1} {y1} {x2} {y2}\n", f"{2 * ((x2 - x1) + (y2 - y1))}\n"


@geo("geo_quadrant", "象限判断", "输入一个点的坐标 (x, y)，x 和 y 都不等于 0，判断它位于第几象限。",
      "一行两个整数 x 和 y。", "输出「第一象限」「第二象限」「第三象限」或「第四象限」。",
      ["-100 ≤ x, y ≤ 100，且 x, y 不为 0", "-10^4 ≤ x, y ≤ 10^4，且 x, y 不为 0",
       "-10^9 ≤ x, y ≤ 10^9，且 x, y 不为 0"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x = rng.choice([v for v in (rng.randint(lo, hi), rng.randint(lo, hi)) if v != 0])
    y = rng.choice([v for v in (rng.randint(lo, hi), rng.randint(lo, hi)) if v != 0])
    if x > 0 and y > 0:
        text = "第一象限"
    elif x < 0 and y > 0:
        text = "第二象限"
    elif x < 0 and y < 0:
        text = "第三象限"
    else:
        text = "第四象限"
    return f"{x} {y}\n", f"{text}\n"


@geo("geo_on_axis", "坐标轴判断", "输入一个点的坐标 (x, y)，判断它与坐标轴的位置关系。",
      "一行两个整数 x 和 y。",
      "如果在原点上输出「原点」，如果在 x 轴上输出「在 x 轴上」，如果在 y 轴上输出「在 y 轴上」，"
      "否则输出「不在坐标轴上」。",
      ["-100 ≤ x, y ≤ 100", "-10^4 ≤ x, y ≤ 10^4", "-10^9 ≤ x, y ≤ 10^9"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x = rng.choice([0, 0, rng.randint(lo, hi)])
    y = rng.choice([0, 0, rng.randint(lo, hi)])
    if x == 0 and y == 0:
        text = "原点"
    elif y == 0:
        text = "在 x 轴上"
    elif x == 0:
        text = "在 y 轴上"
    else:
        text = "不在坐标轴上"
    return f"{x} {y}\n", f"{text}\n"


@geo("geo_tri_area2", "三角形面积的二倍", "输入三角形的三个顶点坐标，输出该三角形面积的 2 倍。"
      "结果等于 |x1(y2−y3) + x2(y3−y1) + x3(y1−y2)|。",
      "一行六个整数 x1、y1、x2、y2、x3、y3。", "输出一个整数，表示面积的 2 倍。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^3 ≤ 坐标 ≤ 10^3"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x1, y1, x2, y2, x3, y3 = (rng.randint(lo, hi) for _ in range(6))
    value = abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2))
    return f"{x1} {y1} {x2} {y2} {x3} {y3}\n", f"{value}\n"


@geo("geo_point_in_rect", "点是否在矩形内", "输入矩形的左下角 (x1, y1)、右上角 (x2, y2) 以及点 (px, py)，"
      "判断该点是否在矩形内部或边界上。数据保证 x1 ≤ x2 且 y1 ≤ y2。",
      "一行六个整数 x1、y1、x2、y2、px、py。", "如果点在矩形内或边界上输出「是」，否则输出「不是」。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    lo, hi = GEO_R[level]
    x1 = rng.randint(lo, hi - 1)
    x2 = rng.randint(x1, hi)
    y1 = rng.randint(lo, hi - 1)
    y2 = rng.randint(y1, hi)
    px = rng.randint(lo, hi)
    py = rng.randint(lo, hi)
    ok = x1 <= px <= x2 and y1 <= py <= y2
    return f"{x1} {y1} {x2} {y2} {px} {py}\n", ("是\n" if ok else "不是\n")


@geo("geo_circle_diameter", "圆的直径", "输入圆的半径 r，输出直径。",
      "一行一个正整数 r。", "输出一个整数，表示直径。",
      ["1 ≤ r ≤ 100", "1 ≤ r ≤ 10^6", "1 ≤ r ≤ 10^9"])
def _(level, rng):
    r = rng.randint(1, [100, 10 ** 6, 10 ** 9][level])
    return f"{r}\n", f"{2 * r}\n"


# =====================================================================
# 11. 进制转换（base）
# =====================================================================
BASE_GEN = {}
BASE_CONS = {}


def base(key, title, desc, inf, outf, cons, cx="O(log n)"):
    def deco(fn):
        BASE_GEN[key] = fn
        BASE_CONS[key] = cons
        fam(key, title, "数学", "进制与位运算", desc, inf, outf, "base", {"f": key}, cx)
        return fn
    return deco


@cstr("base")
def cstr_base(level, p):
    return BASE_CONS[p["f"]][level]


@engine("base")
def gen_base(level, rng, p):
    return BASE_GEN[p["f"]](level, rng)


@base("base_bin_to_dec", "二进制转十进制", "输入一个二进制字符串（只含 0 和 1，不含前导零），输出它对应的十进制整数。",
      "一行一个二进制字符串。", "输出一个整数，表示对应的十进制数。",
      ["1 ≤ 二进制串长度 ≤ 10", "1 ≤ 二进制串长度 ≤ 20", "1 ≤ 二进制串长度 ≤ 31"])
def _(level, rng):
    length = rng.randint(1, [10, 20, 31][level])
    s = "1" + "".join(rng.choice("01") for _ in range(length - 1)) if length > 1 else "1"
    return f"{s}\n", f"{int(s, 2)}\n"


@base("base_dec_to_bin", "十进制转二进制", "输入一个非负整数 n，输出它的二进制表示（不含前导零）。",
      "一行一个整数 n。", "输出一个由 0 和 1 组成的字符串。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    return f"{n}\n", f"{bin(n)[2:]}\n"


@base("base_oct_to_dec", "八进制转十进制", "输入一个八进制字符串（只含 0 到 7），输出它对应的十进制整数。",
      "一行一个八进制字符串。", "输出一个整数，表示对应的十进制数。",
      ["1 ≤ 字符串长度 ≤ 5", "1 ≤ 字符串长度 ≤ 10", "1 ≤ 字符串长度 ≤ 11"])
def _(level, rng):
    length = rng.randint(1, [5, 10, 11][level])
    s = rng.choice("1234567") + "".join(rng.choice("01234567") for _ in range(length - 1))
    return f"{s}\n", f"{int(s, 8)}\n"


@base("base_dec_to_oct", "十进制转八进制", "输入一个非负整数 n，输出它的八进制表示（不含前导零）。",
      "一行一个整数 n。", "输出一个由八进制数字组成的字符串。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    return f"{n}\n", f"{oct(n)[2:]}\n"


@base("base_hex_to_dec", "十六进制转十进制", "输入一个十六进制字符串（使用小写字母 a 到 f），输出它对应的十进制整数。",
      "一行一个十六进制字符串。", "输出一个整数，表示对应的十进制数。",
      ["1 ≤ 字符串长度 ≤ 3", "1 ≤ 字符串长度 ≤ 6", "1 ≤ 字符串长度 ≤ 8"])
def _(level, rng):
    length = rng.randint(1, [3, 6, 8][level])
    s = rng.choice("123456789abcdef") + "".join(rng.choice("0123456789abcdef") for _ in range(length - 1))
    return f"{s}\n", f"{int(s, 16)}\n"


@base("base_dec_to_hex", "十进制转十六进制", "输入一个非负整数 n，输出它的十六进制表示（不含前导零，字母用小写）。",
      "一行一个整数 n。", "输出一个十六进制字符串。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(0, [1023, 10 ** 6, 10 ** 9][level])
    return f"{n}\n", f"{format(n, 'x')}\n"


@base("base_n_to_dec", "任意进制转十进制", "输入一个 2 到 9 之间的进制 b 和一个该进制下的非负整数字符串 s，"
      "输出 s 对应的十进制整数。",
      "第一行一个整数 b；第二行一个字符串 s。", "输出一个整数，表示十进制值。",
      ["2 ≤ b ≤ 9，1 ≤ |s| ≤ 5", "2 ≤ b ≤ 9，1 ≤ |s| ≤ 10", "2 ≤ b ≤ 9，1 ≤ |s| ≤ 12"])
def _(level, rng):
    b = rng.randint(2, 9)
    length = rng.randint(1, [5, 10, 12][level])
    digits = [str(rng.randint(0, b - 1)) for _ in range(length)]
    digits[0] = str(rng.randint(1, b - 1))
    s = "".join(digits)
    return f"{b}\n{s}\n", f"{int(s, b)}\n"


@base("base_dec_to_n", "十进制转任意进制", "输入一个 2 到 9 之间的进制 b 和一个非负整数 n，输出 n 在 b 进制下的表示"
      "（不含前导零）。",
      "第一行一个整数 b；第二行一个整数 n。", "输出一个字符串，表示 n 的 b 进制表示。",
      ["2 ≤ b ≤ 9，0 ≤ n ≤ 1000", "2 ≤ b ≤ 9，0 ≤ n ≤ 10^6", "2 ≤ b ≤ 9，0 ≤ n ≤ 10^9"])
def _(level, rng):
    b = rng.randint(2, 9)
    n = rng.randint(0, [1000, 10 ** 6, 10 ** 9][level])
    if n == 0:
        s = "0"
    else:
        digits = []
        value = n
        while value:
            digits.append(str(value % b))
            value //= b
        s = "".join(reversed(digits))
    return f"{b}\n{n}\n", f"{s}\n"


@base("base_bin_palindrome", "二进制回文判断", "输入一个二进制字符串，判断它是不是回文串。",
      "一行一个二进制字符串。", "如果它是回文串输出「是」，否则输出「不是」。",
      ["1 ≤ 长度 ≤ 10", "1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 31"])
def _(level, rng):
    length = rng.randint(1, [10, 20, 31][level])
    s = "".join(rng.choice("01") for _ in range(length))
    return f"{s}\n", ("是\n" if s == s[::-1] else "不是\n")


@base("base_bin_ones", "二进制串中 1 的个数", "输入一个二进制字符串，统计其中 1 的个数。",
      "一行一个二进制字符串。", "输出一个整数，表示 1 的个数。",
      ["1 ≤ 长度 ≤ 10", "1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 31"])
def _(level, rng):
    length = rng.randint(1, [10, 20, 31][level])
    s = "".join(rng.choice("01") for _ in range(length))
    return f"{s}\n", f"{s.count('1')}\n"


# =====================================================================
# 12. 矩阵基础（matrix）
# =====================================================================
MAT_GEN = {}
MAT_CONS = {}
MAT_R = [(2, 4, -9, 9), (2, 7, -100, 100), (3, 10, -10000, 10000)]


def matrix(key, title, desc, inf, outf, cons, cx="O(n·m)"):
    def deco(fn):
        MAT_GEN[key] = fn
        MAT_CONS[key] = cons
        fam(key, title, "程序设计入门", "数组", desc, inf, outf, "matrix", {"f": key}, cx)
        return fn
    return deco


@cstr("matrix")
def cstr_matrix(level, p):
    return MAT_CONS[p["f"]][level]


@engine("matrix")
def gen_matrix(level, rng, p):
    return MAT_GEN[p["f"]](level, rng)


def _grid(level, rng):
    lo_n, hi_n, lo_v, hi_v = MAT_R[level]
    n = rng.randint(lo_n, hi_n)
    m = rng.randint(lo_n, hi_n)
    grid = [[rng.randint(lo_v, hi_v) for _ in range(m)] for _ in range(n)]
    return n, m, grid


def _grid_text(n, m, grid):
    return f"{n} {m}\n" + "\n".join(join_ints(row) for row in grid) + "\n"


MAT_INF = "第一行两个整数 n 和 m；接下来 n 行，每行 m 个整数。"


@matrix("mat_sum", "矩阵元素之和", "输入一个 n 行 m 列的整数矩阵，求所有元素之和。",
        MAT_INF, "输出一个整数，表示所有元素之和。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    return _grid_text(n, m, grid), f"{sum(sum(row) for row in grid)}\n"


@matrix("mat_row_sums", "矩阵各行之和", "输入一个 n 行 m 列的整数矩阵，输出每一行元素之和。",
        MAT_INF, "输出 n 个整数，依次为每一行元素之和，用空格分隔。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    return _grid_text(n, m, grid), join_ints([sum(row) for row in grid]) + "\n"


@matrix("mat_col_sums", "矩阵各列之和", "输入一个 n 行 m 列的整数矩阵，输出每一列元素之和。",
        MAT_INF, "输出 m 个整数，依次为每一列元素之和，用空格分隔。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    sums = [sum(grid[i][j] for i in range(n)) for j in range(m)]
    return _grid_text(n, m, grid), join_ints(sums) + "\n"


@matrix("mat_transpose", "矩阵转置", "输入一个 n 行 m 列的整数矩阵，输出它的转置矩阵（m 行 n 列）。",
        MAT_INF, "输出 m 行，每行 n 个整数，表示转置后的矩阵。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    rows = [join_ints([grid[i][j] for i in range(n)]) for j in range(m)]
    return _grid_text(n, m, grid), "\n".join(rows) + "\n"


@matrix("mat_diag_sum", "矩阵主对角线之和", "输入一个 n 行 n 列的整数矩阵，求主对角线（从左上到右下）元素之和。",
        "第一行一个整数 n；接下来 n 行，每行 n 个整数。", "输出一个整数，表示主对角线元素之和。",
        ["2 ≤ n ≤ 5，-9 ≤ 元素 ≤ 9", "2 ≤ n ≤ 8，-100 ≤ 元素 ≤ 100", "3 ≤ n ≤ 12，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    lo_n, hi_n, lo_v, hi_v = MAT_R[level]
    n = rng.randint(lo_n, hi_n)
    grid = [[rng.randint(lo_v, hi_v) for _ in range(n)] for _ in range(n)]
    return _grid_text(n, n, grid), f"{sum(grid[i][i] for i in range(n))}\n"


@matrix("mat_max", "矩阵最大值", "输入一个 n 行 m 列的整数矩阵，输出其中最大的元素。",
        MAT_INF, "输出一个整数，表示矩阵中的最大值。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    return _grid_text(n, m, grid), f"{max(max(row) for row in grid)}\n"


@matrix("mat_zero_count", "矩阵中 0 的个数", "输入一个 n 行 m 列的整数矩阵，统计其中等于 0 的元素个数。",
        MAT_INF, "输出一个整数，表示 0 的个数。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    lo_n, hi_n, lo_v, hi_v = MAT_R[level]
    n = rng.randint(lo_n, hi_n)
    m = rng.randint(lo_n, hi_n)
    grid = [[rng.choice([0, 0, rng.randint(lo_v, hi_v)]) for _ in range(m)] for _ in range(n)]
    count = sum(1 for row in grid for v in row if v == 0)
    return _grid_text(n, m, grid), f"{count}\n"


@matrix("mat_border_sum", "矩阵边框元素之和", "输入一个 n 行 m 列的整数矩阵，求最外圈（第一行、最后一行、"
        "第一列、最后一列）元素之和。",
        MAT_INF, "输出一个整数，表示边框元素之和。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    total = 0
    for i in range(n):
        for j in range(m):
            if i == 0 or i == n - 1 or j == 0 or j == m - 1:
                total += grid[i][j]
    return _grid_text(n, m, grid), f"{total}\n"


# =====================================================================
# 13. 排序基础（sort）
# =====================================================================
SORT_GEN = {}
SORT_CONS = {}


def sorter(key, title, desc, inf, outf, cons, cx="O(n log n)"):
    def deco(fn):
        SORT_GEN[key] = fn
        SORT_CONS[key] = cons
        fam(key, title, "基础算法", "排序", desc, inf, outf, "sort", {"f": key}, cx)
        return fn
    return deco


@cstr("sort")
def cstr_sort(level, p):
    return SORT_CONS[p["f"]][level]


@engine("sort")
def gen_sort(level, rng, p):
    return SORT_GEN[p["f"]](level, rng)


@sorter("sort_kth_smallest", "第 k 小的元素", "输入 n 个整数和一个整数 k，输出从小到大排序后的第 k 个元素。",
         "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示第 k 小的元素。",
         ["1 ≤ k ≤ n ≤ 10", "1 ≤ k ≤ n ≤ 100", "1 ≤ k ≤ n ≤ 1000"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    k = rng.randint(1, n)
    values = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n} {k}\n{join_ints(values)}\n", f"{sorted(values)[k - 1]}\n"


@sorter("sort_kth_largest", "第 k 大的元素", "输入 n 个整数和一个整数 k，输出从大到小排序后的第 k 个元素。",
         "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示第 k 大的元素。",
         ["1 ≤ k ≤ n ≤ 10", "1 ≤ k ≤ n ≤ 100", "1 ≤ k ≤ n ≤ 1000"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    k = rng.randint(1, n)
    values = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n} {k}\n{join_ints(values)}\n", f"{sorted(values, reverse=True)[k - 1]}\n"


@sorter("sort_merge", "合并两个有序数组", "输入两个已经从小到大排好序的整数数组，把它们合并成一个有序数组后输出。",
         "第一行两个整数 n 和 m；第二行 n 个整数（升序）；第三行 m 个整数（升序）。",
         "输出 n + m 个整数，为合并后的升序数组，用空格分隔。",
         ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 50", "1 ≤ n, m ≤ 500"])
def _(level, rng):
    n = rng.randint(1, [5, 50, 500][level])
    m = rng.randint(1, [5, 50, 500][level])
    left = sorted(rng.randint(-1000, 1000) for _ in range(n))
    right = sorted(rng.randint(-1000, 1000) for _ in range(m))
    merged = sorted(list(left) + list(right))
    return f"{n} {m}\n{join_ints(left)}\n{join_ints(right)}\n", join_ints(merged) + "\n"


# =====================================================================
# 14. 枚举（enum）
# =====================================================================
ENUM_GEN = {}
ENUM_CONS = {}


def enum(key, title, desc, inf, outf, cons, cx="O(n)"):
    def deco(fn):
        ENUM_GEN[key] = fn
        ENUM_CONS[key] = cons
        fam(key, title, "基础算法", "枚举", desc, inf, outf, "enum", {"f": key}, cx)
        return fn
    return deco


@cstr("enum")
def cstr_enum(level, p):
    return ENUM_CONS[p["f"]][level]


@engine("enum")
def gen_enum(level, rng, p):
    return ENUM_GEN[p["f"]](level, rng)


@enum("enum_pair_sum", "两数之和等于 k 的数对", "输入 n 个整数和一个整数 k，统计有多少对 (i, j) 满足 i < j 且 ai + aj = k。",
      "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示满足条件的数对个数。",
      ["2 ≤ n ≤ 10，-20 ≤ ai ≤ 20", "2 ≤ n ≤ 100，-100 ≤ ai ≤ 100", "2 ≤ n ≤ 1000，-1000 ≤ ai ≤ 1000"],
      cx="O(n^2)")
def _(level, rng):
    n = rng.randint(2, [10, 100, 1000][level])
    hi = [20, 100, 1000][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    k = rng.randint(-hi, hi)
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            if values[i] + values[j] == k:
                count += 1
    return f"{n} {k}\n{join_ints(values)}\n", f"{count}\n"


@enum("enum_divisors_range", "区间内 k 的倍数个数", "输入三个正整数 l、r 和 k，统计 l 到 r 之间（含两端）有多少个数是 k 的倍数。",
      "一行三个正整数 l、r、k。", "输出一个整数，表示 k 的倍数个数。",
      ["1 ≤ l ≤ r ≤ 100，1 ≤ k ≤ 100", "1 ≤ l ≤ r ≤ 10^5，1 ≤ k ≤ 10^5", "1 ≤ l ≤ r ≤ 10^9，1 ≤ k ≤ 10^6"])
def _(level, rng):
    hi = [100, 10 ** 5, 10 ** 9][level]
    l = rng.randint(1, hi)
    r = rng.randint(l, hi)
    k = rng.randint(1, [100, 10 ** 5, 10 ** 6][level])
    return f"{l} {r} {k}\n", f"{r // k - (l - 1) // k}\n"


@enum("enum_primes_range", "区间内的素数个数", "输入两个正整数 l 和 r，统计 l 到 r 之间（含两端）素数的个数。",
      "一行两个正整数 l 和 r。", "输出一个整数，表示素数的个数。",
      ["1 ≤ l ≤ r ≤ 100", "1 ≤ l ≤ r ≤ 10^4", "1 ≤ l ≤ r ≤ 10^5"])
def _(level, rng):
    hi = [100, 10 ** 4, 10 ** 5][level]
    l = rng.randint(1, hi)
    r = rng.randint(l, hi)
    count = 0
    for v in range(l, r + 1):
        if v < 2:
            continue
        ok = True
        i = 2
        while i * i <= v:
            if v % i == 0:
                ok = False
                break
            i += 1
        if ok:
            count += 1
    return f"{l} {r}\n", f"{count}\n"


@enum("enum_squares_range", "区间内的完全平方数个数", "输入两个非负整数 l 和 r，统计 l 到 r 之间（含两端）"
      "完全平方数的个数。",
      "一行两个整数 l 和 r。", "输出一个整数，表示完全平方数的个数。",
      ["0 ≤ l ≤ r ≤ 100", "0 ≤ l ≤ r ≤ 10^6", "0 ≤ l ≤ r ≤ 10^12"])
def _(level, rng):
    hi = [100, 10 ** 6, 10 ** 12][level]
    l = rng.randint(0, hi)
    r = rng.randint(l, hi)
    count = math.isqrt(r) - (math.isqrt(l - 1) if l >= 1 else -1)
    return f"{l} {r}\n", f"{count}\n"


@enum("enum_contains7", "含 7 的数的个数", "输入一个正整数 n，统计 1 到 n 之间十进制表示中含有数字 7 的整数个数。",
      "一行一个正整数 n。", "输出一个整数，表示满足条件的整数个数。",
      ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^4", "1 ≤ n ≤ 10^5"], cx="O(n log n)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 4, 10 ** 5][level])
    count = sum(1 for v in range(1, n + 1) if "7" in str(v))
    return f"{n}\n", f"{count}\n"


@enum("enum_mult_3or5", "3 或 5 的倍数个数", "输入一个正整数 n，统计 1 到 n 之间能被 3 整除或能被 5 整除的整数个数。",
      "一行一个正整数 n。", "输出一个整数，表示满足条件的整数个数。",
      ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    count = n // 3 + n // 5 - n // 15
    return f"{n}\n", f"{count}\n"


# =====================================================================
# 15. 前缀和与差分（prefix）
# =====================================================================
PREFIX_GEN = {}
PREFIX_CONS = {}


def prefix(key, title, desc, inf, outf, cons, cx="O(n + q)"):
    def deco(fn):
        PREFIX_GEN[key] = fn
        PREFIX_CONS[key] = cons
        fam(key, title, "基础算法", "前缀和与差分", desc, inf, outf, "prefix", {"f": key}, cx)
        return fn
    return deco


@cstr("prefix")
def cstr_prefix(level, p):
    return PREFIX_CONS[p["f"]][level]


@engine("prefix")
def gen_prefix(level, rng, p):
    return PREFIX_GEN[p["f"]](level, rng)


@prefix("prefix_range_sum", "区间求和查询", "给定 n 个整数和 q 次询问，每次询问给出 l 和 r，输出第 l 个到第 r 个元素之和"
      "（下标从 1 开始）。",
      "第一行两个整数 n 和 q；第二行 n 个整数；接下来 q 行，每行两个整数 l 和 r。",
      "输出 q 行，每行一个整数，表示对应询问的区间和。",
      ["1 ≤ n, q ≤ 10，-10 ≤ ai ≤ 10", "1 ≤ n, q ≤ 100，-1000 ≤ ai ≤ 1000",
       "1 ≤ n, q ≤ 1000，-10^4 ≤ ai ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    q = rng.randint(1, [10, 100, 1000][level])
    hi = [10, 1000, 10 ** 4][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    queries = []
    answers = []
    for _ in range(q):
        l = rng.randint(1, n)
        r = rng.randint(l, n)
        queries.append(f"{l} {r}")
        answers.append(str(sum(values[l - 1:r])))
    text = f"{n} {q}\n{join_ints(values)}\n" + "\n".join(queries) + "\n"
    return text, "\n".join(answers) + "\n"


@prefix("prefix_array", "输出前缀和数组", "给定 n 个整数，输出它的前缀和数组，即第 i 个数为前 i 个元素之和。",
        "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，为前缀和，用空格分隔。",
        ["1 ≤ n ≤ 10，-10 ≤ ai ≤ 10", "1 ≤ n ≤ 100，-1000 ≤ ai ≤ 1000", "1 ≤ n ≤ 1000，-10^4 ≤ ai ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [10, 1000, 10 ** 4][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    total = 0
    out = []
    for v in values:
        total += v
        out.append(total)
    return f"{n}\n{join_ints(values)}\n", join_ints(out) + "\n"


@prefix("prefix_diff_array", "输出差分数组", "给定 n 个整数，输出它的差分数组：第一个数为 a1，"
        "之后每个数为 ai − a(i−1)。",
        "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，为差分数组，用空格分隔。",
        ["1 ≤ n ≤ 10，-10 ≤ ai ≤ 10", "1 ≤ n ≤ 100，-1000 ≤ ai ≤ 1000", "1 ≤ n ≤ 1000，-10^4 ≤ ai ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [10, 1000, 10 ** 4][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    out = [values[0]] + [values[i] - values[i - 1] for i in range(1, n)]
    return f"{n}\n{join_ints(values)}\n", join_ints(out) + "\n"


# =====================================================================
# 16. 模拟（sim）
# =====================================================================
SIM_GEN = {}
SIM_CONS = {}


def sim(key, title, desc, inf, outf, cons, cx="O(n)"):
    def deco(fn):
        SIM_GEN[key] = fn
        SIM_CONS[key] = cons
        fam(key, title, "基础算法", "模拟", desc, inf, outf, "sim", {"f": key}, cx)
        return fn
    return deco


@cstr("sim")
def cstr_sim(level, p):
    return SIM_CONS[p["f"]][level]


@engine("sim")
def gen_sim(level, rng, p):
    return SIM_GEN[p["f"]](level, rng)


@sim("sim_add_until", "累加到超过 n", "从 1 开始依次累加 1、2、3、…，求累加到第几个数时总和第一次超过 n。",
     "一行一个正整数 n。", "输出一个整数 k，表示 1 + 2 + … + k > n 的最小 k。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    total = 0
    k = 0
    while total <= n:
        k += 1
        total += k
    return f"{n}\n", f"{k}\n"


@sim("sim_fold_double", "翻倍到不超过 n", "一张纸的厚度为 1，每对折一次厚度翻倍。求对折多少次后厚度不小于 n。",
     "一行一个正整数 n。", "输出一个整数，表示对折次数。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^18"])
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 18][level])
    thickness = 1
    count = 0
    while thickness < n:
        thickness *= 2
        count += 1
    return f"{n}\n", f"{count}\n"


@sim("sim_divide2", "反复除以 2", "对一个正整数 n 反复执行「除以 2 并向下取整」，求需要多少次操作才能变成 0。",
     "一行一个正整数 n。", "输出一个整数，表示操作次数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^18"])
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 6, 10 ** 18][level])
    count = 0
    value = n
    while value > 0:
        value //= 2
        count += 1
    return f"{n}\n", f"{count}\n"


# =====================================================================
# 17. 哈希表与计数（hash）
# =====================================================================
HASH_GEN = {}
HASH_CONS = {}


def hasher(key, title, desc, inf, outf, cons, cx="O(n)"):
    def deco(fn):
        HASH_GEN[key] = fn
        HASH_CONS[key] = cons
        fam(key, title, "数据结构", "哈希表", desc, inf, outf, "hash", {"f": key}, cx)
        return fn
    return deco


@cstr("hash")
def cstr_hash(level, p):
    return HASH_CONS[p["f"]][level]


@engine("hash")
def gen_hash(level, rng, p):
    return HASH_GEN[p["f"]](level, rng)


@hasher("hash_most_frequent", "出现次数最多的数", "给定 n 个整数，输出出现次数最多的数。如果有多个数出现次数相同且最多，"
        "输出其中较小的那个。",
        "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示出现次数最多的数。",
        ["1 ≤ n ≤ 10，0 ≤ ai ≤ 5", "1 ≤ n ≤ 100，0 ≤ ai ≤ 20", "1 ≤ n ≤ 1000，0 ≤ ai ≤ 100"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [5, 20, 100][level]
    values = [rng.randint(0, hi) for _ in range(n)]
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    best = None
    for v in sorted(counts):
        if best is None or counts[v] > counts[best]:
            best = v
    return f"{n}\n{join_ints(values)}\n", f"{best}\n"


@hasher("hash_distinct_sorted", "去重并排序", "给定 n 个整数，去掉重复的元素并把剩下的元素从小到大排序后输出。",
        "第一行一个整数 n；第二行 n 个整数。", "输出若干个整数，为去重并排序后的结果，用空格分隔。",
        ["1 ≤ n ≤ 10，0 ≤ ai ≤ 5", "1 ≤ n ≤ 100，0 ≤ ai ≤ 20", "1 ≤ n ≤ 1000，0 ≤ ai ≤ 100"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [5, 20, 100][level]
    values = [rng.randint(0, hi) for _ in range(n)]
    return f"{n}\n{join_ints(values)}\n", join_ints(sorted(set(values))) + "\n"


@hasher("hash_first_unique", "第一个只出现一次的数", "给定 n 个整数，输出第一个只出现一次的数（按输入顺序）。"
        "如果不存在这样的数，输出 −1。",
        "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示第一个只出现一次的数，不存在输出 -1。",
        ["1 ≤ n ≤ 10，0 ≤ ai ≤ 5", "1 ≤ n ≤ 100，0 ≤ ai ≤ 20", "1 ≤ n ≤ 1000，0 ≤ ai ≤ 100"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [5, 20, 100][level]
    values = [rng.randint(0, hi) for _ in range(n)]
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    answer = -1
    for v in values:
        if counts[v] == 1:
            answer = v
            break
    return f"{n}\n{join_ints(values)}\n", f"{answer}\n"


# =====================================================================
# 18. 补充题型（扩充题量）
# =====================================================================
BIN_SPEC["sumdiff"] = ([(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)], [(0, 99), (-999, 999), (-10 ** 9, 10 ** 9)])
BIN_SPEC["proddiff"] = ([(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)], [(0, 99), (-999, 999), (-10 ** 6, 10 ** 6)])
BIN_SPEC["minsq"] = ([(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)], [(0, 99), (-999, 999), (-10 ** 5, 10 ** 5)])
BIN_SPEC["avgprod"] = ([(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)], [(0, 100), (-9999, 9999), (-10 ** 6, 10 ** 6)])
BIN_OUT["sumdiff"] = lambda a, b: f"{a + b} {a - b}"
BIN_OUT["proddiff"] = lambda a, b: f"{a * b} {a - b}"
BIN_OUT["minsq"] = lambda a, b: f"{min(a, b) ** 2}"
BIN_OUT["avgprod"] = lambda a, b: f"{(a + b) / 2:.2f} {a * b}"

fam("sumdiff2", "两数之和与差", "程序设计入门", "变量与运算",
    "输入两个整数 a 和 b，先输出它们的和，再输出它们的差（a − b）。",
    "一行两个整数 a 和 b。", "输出两个整数，依次为 a + b 和 a − b，用空格分隔。",
    "binop", {"op": "sumdiff"})
fam("proddiff2", "两数之积与差", "程序设计入门", "变量与运算",
    "输入两个整数 a 和 b，先输出它们的积，再输出它们的差（a − b）。",
    "一行两个整数 a 和 b。", "输出两个整数，依次为 a × b 和 a − b，用空格分隔。",
    "binop", {"op": "proddiff"})
fam("minsq2", "较小数的平方", "程序设计入门", "变量与运算",
    "输入两个整数 a 和 b，输出其中较小数的平方。",
    "一行两个整数 a 和 b。", "输出一个整数，表示较小数的平方。",
    "binop", {"op": "minsq"})
fam("avgprod2", "两数的平均值与积", "程序设计入门", "变量与运算",
    "输入两个整数 a 和 b，先输出平均值（保留两位小数），再输出乘积。",
    "一行两个整数 a 和 b。", "输出一个实数和一个整数，依次为平均值与乘积，用空格分隔。",
    "binop", {"op": "avgprod"})

ARITH3.append(("sub_mul_bc3", "差与和相乘", "(a − b) × (b + c)",
               lambda a, b, c: (a - b) * (b + c), True, False))
ARITH3.append(("sum_mul_sum3", "和与三数和相乘", "(a + b) × (a + b + c)",
               lambda a, b, c: (a + b) * (a + b + c), False, False))
ARITH3.append(("sq_diff_c3", "平方差加 c", "a² − b² + c",
               lambda a, b, c: a * a - b * b + c, False, False))
ARITH3.append(("mul_mod3", "先乘后取余", "(a × b) 除以 c 的余数",
               lambda a, b, c: (a * b) % c, False, True))

for _item in ARITH3[-4:]:
    _key, _title, _expr, _, _, _has_div = _item
    _note = "其中 ÷ 表示整除，只保留商的整数部分。" if _has_div else ""
    fam(_key, _title, "程序设计入门", "变量与运算",
        f"输入三个整数 a、b、c，计算表达式 {_expr} 的值。{_note}",
        "一行三个整数 a、b、c。",
        f"输出一个整数，表示 {_expr} 的值。", "arith3", {"f": _key})

# ---- 数组补充（arrx） ----
ARRX_STATS = [
    ("sum_squares", "平方和", "求所有元素的平方之和", "输出一个整数，表示所有元素平方之和。", None),
    ("min_abs", "绝对值最小的元素", "求绝对值最小的元素", "输出一个整数，表示绝对值最小的元素（若并列，输出最先出现的那个）。", None),
    ("last_max_index", "最大值最后出现的位置", "找出最大值最后一次出现的位置",
     "输出一个整数，表示最大值最后一次出现的下标（下标从 1 开始）。", None),
    ("count_above_avg", "大于平均值的元素个数", "统计严格大于平均值的元素个数",
     "输出一个整数，表示严格大于平均值的元素个数。", None),
    ("sort_unique", "去重后升序输出", "把元素去重后从小到大排序",
     "输出若干个整数，为去重并升序排序后的结果，用空格分隔。", None),
    ("count_multiple5", "统计 5 的倍数", "统计能被 5 整除的元素的个数",
     "输出一个整数，表示能被 5 整除的元素个数。", None),
    ("sum_even_index", "偶数下标元素之和", "求下标为偶数（第 1、3、5…个）元素之和",
     "输出一个整数，表示所有偶数下标位置元素之和。", None),
    ("max_adj_product", "相邻乘积最大值", "求相邻两个元素乘积的最大值",
     "输出一个整数，表示 max(ai × a(i+1))。", None),
]
ARRX_LINES = ["sum_squares", "min_abs", "count_above_avg", "sort_unique", "last_max_index", "max_adj_product"]


def arrx_solve(key, values):
    n = len(values)
    if key == "sum_squares":
        return str(sum(v * v for v in values))
    if key == "min_abs":
        best = values[0]
        for v in values[1:]:
            if abs(v) < abs(best):
                best = v
        return str(best)
    if key == "last_max_index":
        best = max(values)
        return str(n - values[::-1].index(best))
    if key == "count_above_avg":
        total = sum(values)
        return str(sum(1 for v in values if v * n > total))
    if key == "sort_unique":
        return join_ints(sorted(set(values)))
    if key == "count_multiple5":
        return str(sum(1 for v in values if v % 5 == 0))
    if key == "sum_even_index":
        return str(sum(values[0::2]))
    if key == "max_adj_product":
        return str(max(values[i] * values[i + 1] for i in range(n - 1)))
    raise KeyError(key)


def arrx_solve2(key, values):
    n = len(values)
    if key == "sum_squares":
        return str(sum(map(lambda v: v ** 2, values)))
    if key == "min_abs":
        ordered = sorted(enumerate(values), key=lambda item: (abs(item[1]), item[0]))
        return str(ordered[0][1])
    if key == "last_max_index":
        best = sorted(values)[-1]
        pos = 0
        for i, v in enumerate(values):
            if v == best:
                pos = i + 1
        return str(pos)
    if key == "count_above_avg":
        avg = sum(values) / n
        return str(len([v for v in values if v > avg]))
    if key == "sort_unique":
        return join_ints(sorted(set(values)))
    if key == "count_multiple5":
        return str(len([v for v in values if v % 5 == 0]))
    if key == "sum_even_index":
        return str(sum(values[::2]))
    if key == "max_adj_product":
        best = None
        for i in range(1, n):
            product = values[i] * values[i - 1]
            if best is None or product > best:
                best = product
        return str(best)
    raise KeyError(key)


@engine("arrx")
def gen_arrx(level, rng, p):
    key = p["stat"]
    style = p["style"]
    lo_n, hi_n = N_RANGES[level]
    if key == "sort_unique":
        v_lo, v_hi = [(0, 4), (0, 9), (0, 15)][level]
    else:
        v_lo, v_hi = VAL_RANGES[level]
    n = rng.randint(lo_n, hi_n)
    values = [rng.randint(v_lo, v_hi) for _ in range(n)]
    if key == "count_multiple5":
        values[0] = rng.choice([5, 10, -5, 15])
    first = str(n)
    if style == "line":
        text = f"{first}\n{join_ints(values)}\n"
    else:
        text = first + "\n" + "\n".join(str(v) for v in values) + "\n"
    return text, arrx_solve(key, values) + "\n"


@cstr("arrx")
def cstr_arrx(level, p):
    lo_n, hi_n = N_RANGES[level]
    if p["stat"] == "sort_unique":
        v_lo, v_hi = [(0, 4), (0, 9), (0, 15)][level]
    else:
        v_lo, v_hi = VAL_RANGES[level]
    return f"{nt(lo_n)} ≤ n ≤ {nt(hi_n)}，{nt(v_lo)} ≤ ai ≤ {nt(v_hi)}"


ARRX_BY_KEY = {x[0]: x for x in ARRX_STATS}
for _key, _title, _action, _outf, _needs in ARRX_STATS:
    fam(f"arrx_{_key}", _title, "程序设计入门", "数组",
        f"给定 n 个整数，{_action}。",
        _array_input_format(None, "line"), _outf, "arrx", {"stat": _key, "style": "line"},
        "O(n log n)" if _key == "sort_unique" else "O(n)")
for _key in ARRX_LINES:
    _item = ARRX_BY_KEY[_key]
    fam(f"arrx_{_key}_lines", f"{_item[1]}（分行输入）", "程序设计入门", "数组",
        f"给定 n 个整数（每个整数单独占一行），{_item[2]}。",
        _array_input_format(None, "lines"), _item[3], "arrx", {"stat": _key, "style": "lines"},
        "O(n log n)" if _key == "sort_unique" else "O(n)")


# ---- 级数补充 ----
@series("digit_square_sum", "各位数字的平方和", "输入一个非负整数 n，求它各位数字的平方和。",
        "一行一个整数 n。", "输出一个整数，表示各位数字的平方和。",
        ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(0, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{sum(int(ch) ** 2 for ch in str(n))}\n"


@series("count_even_digits", "偶数数位个数", "输入一个正整数 n，统计它各位数字中是偶数的个数。",
        "一行一个正整数 n。", "输出一个整数，表示偶数数位的个数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{sum(1 for ch in str(n) if int(ch) % 2 == 0)}\n"


@series("count_odd_digits", "奇数数位个数", "输入一个正整数 n，统计它各位数字中是奇数的个数。",
        "一行一个正整数 n。", "输出一个整数，表示奇数数位的个数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{sum(1 for ch in str(n) if int(ch) % 2 == 1)}\n"


@series("sum_even_digits", "偶数数位之和", "输入一个正整数 n，求它各位数字中所有偶数数字之和。",
        "一行一个正整数 n。", "输出一个整数，表示所有偶数数字之和。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    return f"{n}\n", f"{sum(int(ch) for ch in str(n) if int(ch) % 2 == 0)}\n"


@series("gcd_of_digits", "各位数字的最大公因数", "输入一个正整数 n，求它各位数字的最大公因数（0 与任何数的最大公因数为该数本身）。",
        "一行一个正整数 n。", "输出一个整数，表示各位数字的最大公因数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^9", "1 ≤ n ≤ 10^12"], cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 9, 10 ** 12][level])
    digits = [int(ch) for ch in str(n)]
    result = digits[0]
    for d in digits[1:]:
        result = gcd2(result, d)
    return f"{n}\n", f"{result}\n"


@series("count_factor2", "质因数 2 的个数", "输入一个正整数 n，统计它的质因数分解中 2 出现了多少次。",
        "一行一个正整数 n。", "输出一个整数，表示质因数 2 的个数。",
        ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^12"], cat="数学", sub="数论", cx="O(log n)")
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 12][level])
    count = 0
    value = n
    while value % 2 == 0:
        value //= 2
        count += 1
    return f"{n}\n", f"{count}\n"


# ---- 条件分支补充 ----
@cond("max_min2", "两数的最大值与最小值", "输入两个整数，先输出较大的数，再输出较小的数。",
      "一行两个整数 a 和 b。", "输出两个整数，依次为最大值和最小值，用空格分隔。",
      ["-99 ≤ a, b ≤ 99", "-9999 ≤ a, b ≤ 9999", "-10^9 ≤ a, b ≤ 10^9"])
def _(level, rng):
    a, b = rng.randint(*C3[level]), rng.randint(*C3[level])
    return f"{a} {b}\n", f"{max(a, b)} {min(a, b)}\n"


@cond("season", "季节判断", "输入一个 1 到 12 的整数表示月份，输出它所属的季节：3 到 5 月为「春季」，"
      "6 到 8 月为「夏季」，9 到 11 月为「秋季」，12 月和 1、2 月为「冬季」。",
      "一行一个整数 month。", "输出一个字符串，表示季节。",
      ["1 ≤ month ≤ 12", "1 ≤ month ≤ 12", "1 ≤ month ≤ 12"])
def _(level, rng):
    month = rng.randint(1, 12)
    if month in (3, 4, 5):
        text = "春季"
    elif month in (6, 7, 8):
        text = "夏季"
    elif month in (9, 10, 11):
        text = "秋季"
    else:
        text = "冬季"
    return f"{month}\n", f"{text}\n"


@cond("days_in_month", "某年某月的天数", "输入年份和月份，输出该月的天数。闰年的 2 月有 29 天，平年有 28 天。",
      "一行两个整数 year 和 month。", "输出一个整数，表示该月的天数。",
      ["1900 ≤ year ≤ 2100，1 ≤ month ≤ 12", "1 ≤ year ≤ 9999，1 ≤ month ≤ 12",
       "1000 ≤ year ≤ 99999，1 ≤ month ≤ 12"])
def _(level, rng):
    year = rng.randint(*[(1900, 2100), (1, 9999), (1000, 99999)][level])
    month = rng.randint(1, 12)
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    days = [31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return f"{year} {month}\n", f"{days}\n"


@cond("classify_char", "字符类型判断", "输入一个字符（不含空格），判断它是字母、数字还是其他字符。",
      "一行一个字符。", "如果是英文字母输出「字母」，如果是数字输出「数字」，否则输出「其他」。",
      ["1 ≤ |s| = 1", "1 ≤ |s| = 1", "1 ≤ |s| = 1"])
def _(level, rng):
    ch = rng.choice("abcXYZ0189@#$_")
    if ch.isalpha():
        text = "字母"
    elif ch.isdigit():
        text = "数字"
    else:
        text = "其他"
    return f"{ch}\n", f"{text}\n"


# ---- 格式化补充 ----
@fmt("tri_perimeter", "三角形周长", "输入三角形三条边的长度（正整数），输出周长。",
     "一行三个正整数 a、b、c。", "输出一个整数，表示周长。",
     ["1 ≤ a, b, c ≤ 100", "1 ≤ a, b, c ≤ 10^6", "1 ≤ a, b, c ≤ 10^9"])
def _(level, rng):
    hi = [100, 10 ** 6, 10 ** 9][level]
    values = [rng.randint(1, hi) for _ in range(3)]
    return join_ints(values) + "\n", f"{sum(values)}\n"


@fmt("celsius_to_kelvin", "摄氏度转开尔文", "输入一个摄氏温度 c（整数），按 K = c + 273 换算成开尔文温度。",
     "一行一个整数 c。", "输出一个整数，表示开尔文温度。",
     ["-100 ≤ c ≤ 100", "-1000 ≤ c ≤ 1000", "-10000 ≤ c ≤ 10000"])
def _(level, rng):
    c = rng.randint(*[(-100, 100), (-1000, 1000), (-10000, 10000)][level])
    return f"{c}\n", f"{c + 273}\n"


@fmt("page_count", "需要的页数", "输入文章总字数 n 和每页字数 m，求至少需要多少页（向上取整）。",
     "一行两个正整数 n 和 m。", "输出一个整数，表示需要的页数。",
     ["1 ≤ n ≤ 1000，1 ≤ m ≤ 100", "1 ≤ n ≤ 10^6，1 ≤ m ≤ 1000", "1 ≤ n ≤ 10^9，1 ≤ m ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 9][level])
    m = rng.randint(1, [100, 1000, 10 ** 4][level])
    return f"{n} {m}\n", f"{(n + m - 1) // m}\n"


@fmt("hours_to_days", "小时转天和小时", "输入一个非负整数表示小时数，换算成多少天多少小时。",
     "一行一个整数 h。", "输出两个整数，依次为天数和剩余小时数，用空格分隔。",
     ["0 ≤ h ≤ 1000", "0 ≤ h ≤ 10^6", "0 ≤ h ≤ 10^9"])
def _(level, rng):
    h = rng.randint(0, [1000, 10 ** 6, 10 ** 9][level])
    return f"{h}\n", f"{h // 24} {h % 24}\n"


# ---- 字符串补充 ----
@strb("str_count_spaces", "空格个数", "输入一行由小写字母单词组成的句子，单词之间用一个空格分隔，统计空格的个数。",
      "一行一个句子。", "输出一个整数，表示空格的个数。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    return f"{text}\n", f"{text.count(' ')}\n"


@strb("str_is_all_digits", "全数字判断", "输入一个字符串 s，判断它是否全部由数字字符组成。",
      "一行一个字符串 s。", "如果 s 全部由数字组成输出「是」，否则输出「不是」。",
      ["1 ≤ |s| ≤ 8", "1 ≤ |s| ≤ 40", "1 ≤ |s| ≤ 200"])
def _(level, rng):
    if rng.random() < 0.5:
        s = "".join(rng.choice("0123456789") for _ in range(rng.randint(*WLEN[level])))
    else:
        s = "".join(rng.choice("0123456789abc") for _ in range(rng.randint(*WLEN[level])))
    return f"{s}\n", ("是\n" if s.isdigit() else "不是\n")


@strb("str_first_and_last", "首尾字符", "输入一个长度不小于 2 的字符串 s，先输出它的第一个字符，再输出最后一个字符。",
      "一行一个字符串 s。", "输出两个字符，依次为首字符和末字符，用空格分隔。",
      ["2 ≤ |s| ≤ 8", "2 ≤ |s| ≤ 40", "2 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, max(2, WLEN[level][0]), WLEN[level][1])
    return f"{s}\n", f"{s[0]} {s[-1]}\n"


@strb("str_middle_char", "中间字符", "输入一个长度为奇数的字符串 s，输出它正中间的那个字符。",
      "一行一个字符串 s（长度为奇数）。", "输出一个字符，表示 s 的中间字符。",
      ["1 ≤ |s| ≤ 9，且为奇数", "1 ≤ |s| ≤ 41，且为奇数", "1 ≤ |s| ≤ 201，且为奇数"])
def _(level, rng):
    lo, hi = WLEN[level]
    length = rng.randrange(lo if lo % 2 == 1 else lo + 1, hi + 1, 2)
    s = word(rng, length, length)
    return f"{s}\n", s[length // 2] + "\n"


@strb("str_startswith_count", "以某字母开头的单词数", "输入一行由小写字母单词组成的句子（单词之间用单个空格分隔）和一个字符 ch，"
      "统计以 ch 开头的单词个数。",
      "第一行一个句子；第二行一个字符 ch。", "输出一个整数，表示以 ch 开头的单词个数。",
      ["1 ≤ 单词数 ≤ 8", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 50"])
def _(level, rng):
    lo, hi = [(1, 8), (1, 20), (1, 50)][level]
    text = sentence(rng, 2, 6, lo, hi)
    ch = rng.choice("abcdefghij")
    return f"{text}\n{ch}\n", f"{sum(1 for w in text.split() if w.startswith(ch))}\n"


@strb("str_swap_ends", "交换首尾字符", "输入一个长度不小于 2 的字符串 s，把首字符和末字符交换后输出。",
      "一行一个字符串 s。", "输出一个字符串，表示交换首尾字符后的结果。",
      ["2 ≤ |s| ≤ 8", "2 ≤ |s| ≤ 40", "2 ≤ |s| ≤ 200"])
def _(level, rng):
    s = word(rng, max(2, WLEN[level][0]), WLEN[level][1])
    return f"{s}\n", s[-1] + s[1:-1] + s[0] + "\n"


# ---- 打印图形补充 ----
@graphic("g_num_inv_tri", "打印倒序数字三角形", "输入一个正整数 n，输出 n 行：第 i 行输出 i 到 1，数字之间用一个空格分隔。",
         "一行一个整数 n。", "输出 n 行数字。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" ".join(str(k) for k in range(i, 0, -1)) for i in range(1, n + 1)])


@graphic("g_tri_num_repeat", "打印重复数字三角形", "输入一个正整数 n，输出 n 行：第 i 行由 i 个数字 i 组成，数字之间用一个空格分隔。",
         "一行一个整数 n。", "输出 n 行数字。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk([" ".join([str(i)] * i) for i in range(1, n + 1)])


@graphic("g_alpha_tri", "打印字母三角形", "输入一个正整数 n，输出 n 行：第 i 行由 i 个大写字母 A 组成，字母之间没有分隔。",
         "一行一个整数 n。", "输出 n 行字母。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    return f"{n}\n", _blk(["A" * i for i in range(1, n + 1)])


@graphic("g_hollow_iso", "打印空心等腰三角形", "输入一个不小于 3 的正整数 n，输出 n 行空心等腰三角形："
         "第 i 行先输出 n − i 个空格；如果是最后一行则输出 2 × n − 1 个星号，"
         "否则输出一个星号、2 × i − 3 个空格和一个星号（i 等于 1 时只有一个星号）。",
         "一行一个整数 n。", "输出 n 行图形。",
         ["3 ≤ n ≤ 5", "5 ≤ n ≤ 8", "8 ≤ n ≤ 12"])
def _(level, rng):
    n = rng.randint(*GRAF_N[level])
    rows = []
    for i in range(1, n + 1):
        lead = " " * (n - i)
        if i == n:
            rows.append(lead + "*" * (2 * n - 1))
        elif i == 1:
            rows.append(lead + "*")
        else:
            rows.append(lead + "*" + " " * (2 * i - 3) + "*")
    return f"{n}\n", _blk(rows)


# ---- 位运算补充 ----
@bits("bit_highest", "最高位的 1", "输入一个正整数 n，输出只保留它二进制最高位 1 所得到的数。",
      "一行一个整数 n。", "输出一个整数，表示最高位的 1 对应的值。",
      ["1 ≤ n ≤ 1023", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(1, [1023, 10 ** 6, 10 ** 9][level])
    return f"{n}\n", f"{1 << (n.bit_length() - 1)}\n"


@bits("bit_length", "二进制位数", "输入一个非负整数 n，输出它二进制表示的位数。规定 0 的二进制长度为 1。",
      "一行一个整数 n。", "输出一个整数，表示二进制位数。",
      ["0 ≤ n ≤ 1023", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(*BITS_N[level])
    return f"{n}\n", f"{max(1, n.bit_length())}\n"


@bits("bit_xor_1_n", "1 到 n 的异或和", "输入一个正整数 n，求 1 异或 2 异或 … 异或 n 的结果。",
      "一行一个正整数 n。", "输出一个整数，表示异或和。",
      ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"], cx="O(1)")
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 6, 10 ** 9][level])
    value = [n, 1, n + 1, 0][n % 4]
    return f"{n}\n", f"{value}\n"


# ---- 几何补充 ----
@geo("geo_sum_coords", "两点的坐标和", "输入两个点的坐标 (x1, y1) 和 (x2, y2)，输出它们的横坐标之和与纵坐标之和。",
      "一行四个整数 x1、y1、x2、y2。", "输出两个整数，依次为 x1 + x2 和 y1 + y2，用空格分隔。",
      ["-100 ≤ 坐标 ≤ 100", "-10^4 ≤ 坐标 ≤ 10^4", "-10^9 ≤ 坐标 ≤ 10^9"])
def _(level, rng):
    x1, y1, x2, y2 = (rng.randint(*GEO_R[level]) for _ in range(4))
    return f"{x1} {y1} {x2} {y2}\n", f"{x1 + x2} {y1 + y2}\n"


@geo("geo_scale", "坐标放大", "输入一个点的坐标 (x, y) 和一个正整数 k，输出把坐标放大 k 倍后的结果。",
      "一行三个整数 x、y、k。", "输出两个整数，依次为 x × k 和 y × k，用空格分隔。",
      ["-100 ≤ x, y ≤ 100，1 ≤ k ≤ 10", "-10^4 ≤ x, y ≤ 10^4，1 ≤ k ≤ 100",
       "-10^9 ≤ x, y ≤ 10^9，1 ≤ k ≤ 100"])
def _(level, rng):
    x, y = rng.randint(*GEO_R[level]), rng.randint(*GEO_R[level])
    k = rng.randint(1, [10, 100, 100][level])
    return f"{x} {y} {k}\n", f"{x * k} {y * k}\n"


@geo("geo_abs_point", "坐标的绝对值", "输入一个点的坐标 (x, y)，输出它的两个坐标的绝对值。",
      "一行两个整数 x 和 y。", "输出两个整数，依次为 |x| 和 |y|，用空格分隔。",
      ["-100 ≤ x, y ≤ 100", "-10^4 ≤ x, y ≤ 10^4", "-10^9 ≤ x, y ≤ 10^9"])
def _(level, rng):
    x, y = rng.randint(*GEO_R[level]), rng.randint(*GEO_R[level])
    return f"{x} {y}\n", f"{abs(x)} {abs(y)}\n"


# ---- 进制补充 ----
@base("base_bin_to_oct", "二进制转八进制", "输入一个二进制字符串，输出它对应的八进制字符串（不含前导零）。",
      "一行一个二进制字符串。", "输出一个八进制字符串。",
      ["1 ≤ 长度 ≤ 10", "1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 31"])
def _(level, rng):
    length = rng.randint(1, [10, 20, 31][level])
    s = "".join(rng.choice("01") for _ in range(length))
    return f"{s}\n", f"{oct(int(s, 2))[2:]}\n"


@base("base_oct_to_bin", "八进制转二进制", "输入一个八进制字符串，输出它对应的二进制字符串（不含前导零）。",
      "一行一个八进制字符串。", "输出一个二进制字符串。",
      ["1 ≤ 长度 ≤ 4", "1 ≤ 长度 ≤ 8", "1 ≤ 长度 ≤ 10"])
def _(level, rng):
    length = rng.randint(1, [4, 8, 10][level])
    s = rng.choice("1234567") + "".join(rng.choice("01234567") for _ in range(length - 1))
    return f"{s}\n", f"{bin(int(s, 8))[2:]}\n"


@base("base_hex_to_bin", "十六进制转二进制", "输入一个十六进制字符串，输出它对应的二进制字符串（不含前导零）。",
      "一行一个十六进制字符串。", "输出一个二进制字符串。",
      ["1 ≤ 长度 ≤ 2", "1 ≤ 长度 ≤ 4", "1 ≤ 长度 ≤ 8"])
def _(level, rng):
    length = rng.randint(1, [2, 4, 8][level])
    s = rng.choice("123456789abcdef") + "".join(rng.choice("0123456789abcdef") for _ in range(length - 1))
    return f"{s}\n", f"{bin(int(s, 16))[2:]}\n"


# ---- 矩阵补充 ----
@matrix("mat_row_max", "矩阵各行最大值", "输入一个 n 行 m 列的整数矩阵，输出每一行的最大值。",
        MAT_INF, "输出 n 个整数，依次为每一行的最大值，用空格分隔。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    return _grid_text(n, m, grid), join_ints([max(row) for row in grid]) + "\n"


@matrix("mat_col_max", "矩阵各列最大值", "输入一个 n 行 m 列的整数矩阵，输出每一列的最大值。",
        MAT_INF, "输出 m 个整数，依次为每一列的最大值，用空格分隔。",
        ["2 ≤ n, m ≤ 4，-9 ≤ 元素 ≤ 9", "2 ≤ n, m ≤ 7，-100 ≤ 元素 ≤ 100",
         "3 ≤ n, m ≤ 10，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    n, m, grid = _grid(level, rng)
    return _grid_text(n, m, grid), join_ints([max(grid[i][j] for i in range(n)) for j in range(m)]) + "\n"


@matrix("mat_anti_diag", "矩阵副对角线之和", "输入一个 n 行 n 列的整数矩阵，求副对角线（从右上到左下）元素之和。",
        "第一行一个整数 n；接下来 n 行，每行 n 个整数。", "输出一个整数，表示副对角线元素之和。",
        ["2 ≤ n ≤ 5，-9 ≤ 元素 ≤ 9", "2 ≤ n ≤ 8，-100 ≤ 元素 ≤ 100", "3 ≤ n ≤ 12，-10^4 ≤ 元素 ≤ 10^4"])
def _(level, rng):
    lo_n, hi_n, lo_v, hi_v = MAT_R[level]
    n = rng.randint(lo_n, hi_n)
    grid = [[rng.randint(lo_v, hi_v) for _ in range(n)] for _ in range(n)]
    return _grid_text(n, n, grid), f"{sum(grid[i][n - 1 - i] for i in range(n))}\n"


# ---- 枚举补充 ----
@enum("enum_even_range", "区间内偶数个数", "输入两个非负整数 l 和 r，统计 l 到 r 之间（含两端）偶数的个数。",
      "一行两个整数 l 和 r。", "输出一个整数，表示偶数的个数。",
      ["0 ≤ l ≤ r ≤ 100", "0 ≤ l ≤ r ≤ 10^6", "0 ≤ l ≤ r ≤ 10^9"], cx="O(1)")
def _(level, rng):
    hi = [100, 10 ** 6, 10 ** 9][level]
    l = rng.randint(0, hi)
    r = rng.randint(l, hi)
    return f"{l} {r}\n", f"{r // 2 - (l - 1) // 2}\n"


@enum("enum_pair_diff", "两数之差等于 k 的数对", "输入 n 个整数和一个整数 k，统计有多少对 (i, j) 满足 i < j 且 |ai − aj| = k。",
      "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示满足条件的数对个数。",
      ["2 ≤ n ≤ 10，-20 ≤ ai ≤ 20，0 ≤ k ≤ 20", "2 ≤ n ≤ 100，-100 ≤ ai ≤ 100，0 ≤ k ≤ 100",
       "2 ≤ n ≤ 1000，-1000 ≤ ai ≤ 1000，0 ≤ k ≤ 1000"], cx="O(n^2)")
def _(level, rng):
    n = rng.randint(2, [10, 100, 1000][level])
    hi = [20, 100, 1000][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    k = rng.randint(0, hi)
    count = sum(1 for i in range(n) for j in range(i + 1, n) if abs(values[i] - values[j]) == k)
    return f"{n} {k}\n{join_ints(values)}\n", f"{count}\n"


# ---- 前缀和补充 ----
@prefix("prefix_max", "前缀最大值数组", "给定 n 个整数，输出它的前缀最大值数组：第 i 个数为前 i 个元素中的最大值。",
        "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，为前缀最大值，用空格分隔。",
        ["1 ≤ n ≤ 10，-10 ≤ ai ≤ 10", "1 ≤ n ≤ 100，-1000 ≤ ai ≤ 1000", "1 ≤ n ≤ 1000，-10^4 ≤ ai ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [10, 1000, 10 ** 4][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    best = values[0]
    out = []
    for v in values:
        if v > best:
            best = v
        out.append(best)
    return f"{n}\n{join_ints(values)}\n", join_ints(out) + "\n"


@prefix("prefix_positive_count", "前缀和为正的个数", "给定 n 个整数，统计有多少个前缀和（前 i 个元素之和，1 ≤ i ≤ n）是正数。",
        "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示前缀和为正的个数。",
        ["1 ≤ n ≤ 10，-10 ≤ ai ≤ 10", "1 ≤ n ≤ 100，-1000 ≤ ai ≤ 1000", "1 ≤ n ≤ 1000，-10^4 ≤ ai ≤ 10^4"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [10, 1000, 10 ** 4][level]
    values = [rng.randint(-hi, hi) for _ in range(n)]
    total = 0
    count = 0
    for v in values:
        total += v
        if total > 0:
            count += 1
    return f"{n}\n{join_ints(values)}\n", f"{count}\n"


# ---- 模拟补充 ----
@sim("sim_deposit", "每天多存一元", "从第 1 天开始存钱，第 1 天存 1 元，之后每天比前一天多存 1 元。"
     "求存钱总额第一次不小于 n 时经过的天数。",
     "一行一个正整数 n。", "输出一个整数，表示天数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"])
def _(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    total = 0
    day = 0
    while total < n:
        day += 1
        total += day
    return f"{n}\n", f"{day}\n"


@sim("sim_square_until", "累加平方到不小于 n", "从 1 开始依次累加 1²、2²、3²、…，求累加到第几项时总和第一次不小于 n。",
     "一行一个正整数 n。", "输出一个整数 k，表示 1² + 2² + … + k² ≥ n 的最小 k。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^18"])
def _(level, rng):
    n = rng.randint(1, [1000, 10 ** 6, 10 ** 18][level])
    total = 0
    k = 0
    while total < n:
        k += 1
        total += k * k
    return f"{n}\n", f"{k}\n"


# ---- 哈希补充 ----
@hasher("hash_mode_count", "出现次数最多的次数", "给定 n 个整数，输出出现次数最多的那个数出现的次数。",
        "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最多的出现次数。",
        ["1 ≤ n ≤ 10，0 ≤ ai ≤ 5", "1 ≤ n ≤ 100，0 ≤ ai ≤ 20", "1 ≤ n ≤ 1000，0 ≤ ai ≤ 100"])
def _(level, rng):
    n = rng.randint(1, [10, 100, 1000][level])
    hi = [5, 20, 100][level]
    values = [rng.randint(0, hi) for _ in range(n)]
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    return f"{n}\n{join_ints(values)}\n", f"{max(counts.values())}\n"


@hasher("hash_second_most", "出现次数第二多的数", "给定 n 个整数（至少包含两个不同的数），输出出现次数第二多的数。"
        "排序规则：先按出现次数从多到少，次数相同时按数值从小到大。输出排序后的第 2 个数。",
        "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示出现次数第二多的数。",
        ["4 ≤ n ≤ 10，0 ≤ ai ≤ 5", "10 ≤ n ≤ 100，0 ≤ ai ≤ 10", "20 ≤ n ≤ 1000，0 ≤ ai ≤ 50"])
def _(level, rng):
    n = rng.randint(*[(4, 10), (10, 100), (20, 1000)][level])
    hi = [5, 10, 50][level]
    values = [rng.randint(0, hi) for _ in range(n)]
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    if len(counts) < 2:
        values[-1] = (values[-1] + 1) % (hi + 1)
        counts = {}
        for v in values:
            counts[v] = counts.get(v, 0) + 1
        if len(counts) < 2:
            values[-1] = (values[-1] + 2) % (hi + 1)
            counts = {}
            for v in values:
                counts[v] = counts.get(v, 0) + 1
    ordered = sorted(counts, key=lambda v: (-counts[v], v))
    return f"{n}\n{join_ints(values)}\n", f"{ordered[1]}\n"


# =====================================================================
# 写出题目
# =====================================================================
def build_tests(gen, level, key, params):
    rng = random.Random(zlib.crc32(f"syntax-{key}-{level}".encode("utf-8")))
    tests = []
    seen = set()
    for _ in range(TEST_COUNT * 40):
        if len(tests) >= TEST_COUNT:
            break
        text, answer = gen(level, rng, params)
        if text in seen:
            continue
        seen.add(text)
        tests.append((text, answer))
    index = 0
    while len(tests) < TEST_COUNT and tests:
        tests.append(tests[index % len(tests)])
        index += 1
    if not tests:
        raise RuntimeError(f"{key} 第 {level} 级没有生成任何测试数据")
    return tests


def write_problem(output, slug, meta, statement, tests):
    directory = output / slug
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "meta.json").write_bytes(
        (json.dumps(meta, ensure_ascii=False, indent=2) + "\n").encode("utf-8"))
    (directory / "statement.md").write_bytes(statement.encode("utf-8"))
    tests_dir = directory / "tests"
    tests_dir.mkdir(exist_ok=True)
    for old in tests_dir.iterdir():
        if old.is_file():
            old.unlink()
    for index, (test_input, test_output) in enumerate(tests, start=1):
        (tests_dir / f"{index:03d}.in").write_bytes(test_input.encode("utf-8"))
        (tests_dir / f"{index:03d}.out").write_bytes(test_output.encode("utf-8"))


def main():
    parser = argparse.ArgumentParser(description="生成语法向基础题")
    parser.add_argument("--output", default="data/problems-syntax-1020")
    parser.add_argument("--start", type=int, default=300964)
    parser.add_argument("--keys", default="", help="只生成指定题型，逗号分隔的 key")
    args = parser.parse_args()

    keys = [f["key"] for f in FAMILIES]
    if len(keys) != len(set(keys)):
        duplicated = sorted({k for k in keys if keys.count(k) > 1})
        raise RuntimeError(f"题型 key 重复：{duplicated}")
    titles = [f["title"] for f in FAMILIES]
    if len(titles) != len(set(titles)):
        duplicated = sorted({t for t in titles if titles.count(t) > 1})
        raise RuntimeError(f"题型标题重复：{duplicated}")

    families = FAMILIES
    if args.keys.strip():
        wanted = {k.strip() for k in args.keys.split(",") if k.strip()}
        families = [f for f in FAMILIES if f["key"] in wanted]
        missing = wanted - {f["key"] for f in families}
        if missing:
            raise RuntimeError(f"未知题型：{', '.join(sorted(missing))}")

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    manifest = {}
    count = 0
    for family in families:
        gen = ENGINES[family["engine"]]
        make_cstr = CSTR[family["engine"]]
        for level in range(3):
            tests = build_tests(gen, level, family["key"], family["params"])
            problem_no = args.start + count
            for text, answer in tests:
                if not text.endswith("\n") or not answer.endswith("\n"):
                    raise RuntimeError(f"{family['key']} 第 {level} 级测试数据缺少行尾换行")
                if "\r" in text or "\r" in answer:
                    raise RuntimeError(f"{family['key']} 第 {level} 级测试数据出现 CR")
            samples = [{"input": text, "output": answer, "explanation": ""} for text, answer in tests[:3]]
            meta = {
                "problemNo": problem_no,
                "title": f"{family['title']}（{LEVEL_NAMES[level]}）",
                "difficulty": LEVEL_DIFFICULTY[level],
                "category": family["cat"],
                "subcategory": family["sub"],
                "inputFormat": family["inf"],
                "outputFormat": family["outf"],
                "constraints": make_cstr(level, family["params"]),
                "expectedComplexity": family["cx"],
                "status": "PUBLISHED",
                "timeLimitMs": 1000,
                "memoryLimitMb": 256,
                "source": "自制语法基础题库",
                "license": "CC BY-SA 4.0",
                "sourceUrl": None,
                "tags": [family["cat"], family["sub"], "基础题"],
                "samples": samples,
                "templates": TEMPLATES,
                "testCount": len(tests),
            }
            statement = family["desc"] + "\n"
            write_problem(output, f"syntax-{problem_no}", meta, statement, tests)
            manifest[str(problem_no)] = {
                "key": family["key"],
                "engine": family["engine"],
                "params": family["params"],
                "level": level,
                "title": meta["title"],
            }
            count += 1
        print(f"{family['key']} {family['title']}：3 道完成", flush=True)

    (output / "_manifest.json").write_bytes(
        (json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(f"完成：共生成 {count} 道题（{len(families)} 个题型），输出目录 {output.resolve()}")


if __name__ == "__main__":
    main()
