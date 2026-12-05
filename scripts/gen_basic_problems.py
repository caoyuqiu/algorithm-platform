#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
生成自建基础题题库（默认 62 个题型 × 3 个难度梯度 = 186 道）。

每道题输出：
  data/problems-basic-186/basic-300001/
    meta.json          题目元数据（含分类、样例、模板）
    statement.md       纯中文题面
    tests/001.in|out   12 组测试数据（前 3 组同时作为公开样例）

用法：
  python scripts/gen_basic_problems.py
  python scripts/gen_basic_problems.py --output data/problems-basic-186 --start 300001
"""

import argparse
import bisect
import calendar
import itertools
import json
import math
import random
import zlib
from collections import Counter
from datetime import date, timedelta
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


def ints(rng, low, high, count):
    return [rng.randint(low, high) for _ in range(count)]


def arr_text(values):
    return " ".join(str(v) for v in values)


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


# ---------------------------------------------------------------
# 程序设计入门
# ---------------------------------------------------------------
def gen_add(level, rng):
    low, high = [(0, 100), (-1000, 1000), (-10 ** 9, 10 ** 9)][level]
    a, b = ints(rng, low, high, 2)
    return f"{a} {b}\n", f"{a + b}\n"


def gen_sub(level, rng):
    low, high = [(0, 100), (-1000, 1000), (-10 ** 9, 10 ** 9)][level]
    a, b = ints(rng, low, high, 2)
    return f"{a} {b}\n", f"{a - b}\n"


def gen_mul(level, rng):
    low, high = [(0, 100), (-1000, 1000), (-10 ** 6, 10 ** 6)][level]
    a, b = ints(rng, low, high, 2)
    return f"{a} {b}\n", f"{a * b}\n"


def gen_avg(level, rng):
    low, high = [(0, 100), (0, 10000), (-10 ** 6, 10 ** 6)][level]
    a, b = ints(rng, low, high, 2)
    return f"{a} {b}\n", f"{(a + b) / 2:.2f}\n"


def gen_divmod(level, rng):
    high = [100, 10 ** 6, 10 ** 9][level]
    a = rng.randint(0, high)
    b = rng.randint(1, high)
    return f"{a} {b}\n", f"{a // b} {a % b}\n"


def gen_rect(level, rng):
    high = [100, 10 ** 5, 10 ** 9][level]
    a = rng.randint(1, high)
    b = rng.randint(1, high)
    return f"{a} {b}\n", f"{a * b} {2 * (a + b)}\n"


def gen_temp(level, rng):
    high = [100, 1000, 10000][level]
    c = rng.randrange(0, high, 5)
    return f"{c}\n", f"{c * 9 // 5 + 32}\n"


def gen_seconds(level, rng):
    high = [86400, 10 ** 6, 10 ** 8][level]
    t = rng.randint(0, high)
    return f"{t}\n", f"{t // 3600} {(t % 3600) // 60} {t % 60}\n"


def gen_swap(level, rng):
    high = [100, 10 ** 6, 10 ** 9][level]
    a, b = ints(rng, -high, high, 2)
    return f"{a} {b}\n", f"{b} {a}\n"


def gen_chicken(level, rng):
    high = [20, 200, 2000][level]
    chickens = rng.randint(0, high)
    rabbits = rng.randint(0, high)
    heads = chickens + rabbits
    legs = chickens * 2 + rabbits * 4
    return f"{heads} {legs}\n", f"{chickens} {rabbits}\n"


def gen_parity(level, rng):
    high = [1000, 10 ** 6, 10 ** 9][level]
    n = rng.randint(0, high)
    return f"{n}\n", "偶数\n" if n % 2 == 0 else "奇数\n"


def gen_max3(level, rng):
    high = [100, 10 ** 5, 10 ** 9][level]
    a, b, c = ints(rng, -high, high, 3)
    return f"{a} {b} {c}\n", f"{max(a, b, c)}\n"


def gen_grade(level, rng):
    score = rng.randint(0, 100)
    if score >= 90:
        grade = "优秀"
    elif score >= 80:
        grade = "良好"
    elif score >= 60:
        grade = "及格"
    else:
        grade = "不及格"
    return f"{score}\n", f"{grade}\n"


def gen_leap(level, rng):
    low, high = [(1900, 2100), (1, 9999), (1000, 99999)][level]
    year = rng.randint(low, high)
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    return f"{year}\n", "闰年\n" if leap else "平年\n"


def gen_triangle(level, rng):
    high = [20, 1000, 10 ** 6][level]
    while True:
        a, b, c = ints(rng, 1, high, 3)
        if a + b > c and a + c > b and b + c > a:
            return f"{a} {b} {c}\n", f"{a + b + c}\n"


def gen_abs(level, rng):
    high = [100, 10 ** 6, 10 ** 9][level]
    n = rng.randint(-high, high)
    return f"{n}\n", f"{abs(n)}\n"


def gen_sum_n(level, rng):
    high = [100, 10 ** 5, 10 ** 9][level]
    n = rng.randint(0, high)
    return f"{n}\n", f"{n * (n + 1) // 2}\n"


def gen_fact(level, rng):
    high = [10, 15, 20][level]
    n = rng.randint(0, high)
    result = 1
    for i in range(1, n + 1):
        result *= i
    return f"{n}\n", f"{result}\n"


def gen_digit_sum(level, rng):
    high = [1000, 10 ** 9, 10 ** 15][level]
    n = rng.randint(0, high)
    return f"{n}\n", f"{sum(int(ch) for ch in str(n))}\n"


def gen_reverse_num(level, rng):
    high = [1000, 10 ** 6, 10 ** 12][level]
    n = rng.randint(1, high)
    return f"{n}\n", f"{int(str(n)[::-1])}\n"


def gen_table_row(level, rng):
    n = rng.randint(1, 9)
    return f"{n}\n", arr_text([n * i for i in range(1, 10)]) + "\n"


def gen_even_count(level, rng):
    high = [100, 10 ** 6, 10 ** 9][level]
    left = rng.randint(0, high)
    right = rng.randint(left, high)
    count = right // 2 - (left - 1) // 2
    return f"{left} {right}\n", f"{count}\n"


def gen_arr_sum(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, -1000, 1000, n)
    return f"{n}\n{arr_text(values)}\n", f"{sum(values)}\n"


def gen_arr_minmax(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, -10 ** 6, 10 ** 6, n)
    return f"{n}\n{arr_text(values)}\n", f"{max(values)} {min(values)}\n"


def gen_arr_reverse(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, 0, 10 ** 6, n)
    return f"{n}\n{arr_text(values)}\n", arr_text(values[::-1]) + "\n"


def gen_above_avg(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, 0, 1000, n)
    total = sum(values)
    count = sum(1 for v in values if v * n > total)
    return f"{n}\n{arr_text(values)}\n", f"{count}\n"


def gen_arr_sort(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, -10 ** 6, 10 ** 6, n)
    return f"{n}\n{arr_text(values)}\n", arr_text(sorted(values)) + "\n"


def gen_arr_unique(level, rng):
    n = [10, 50, 200][level]
    values = ints(rng, 0, [10, 50, 200][level], n)
    seen = []
    for v in values:
        if v not in seen:
            seen.append(v)
    return f"{n}\n{arr_text(values)}\n", arr_text(seen) + "\n"


def gen_str_len(level, rng):
    n = [8, 40, 200][level]
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return f"{text}\n", f"{len(text)}\n"


def gen_str_reverse(level, rng):
    n = [8, 40, 200][level]
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return f"{text}\n", text[::-1] + "\n"


def gen_vowel_count(level, rng):
    n = [10, 50, 200][level]
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return f"{text}\n", f"{sum(1 for ch in text if ch in 'aeiou')}\n"


def gen_palindrome(level, rng):
    n = [1, 20, 100][level]
    text = "".join(rng.choice("abcde") for _ in range(n))
    if rng.random() < 0.5:
        text = text + text[::-1] if rng.random() < 0.5 else text + text[-2::-1]
    return f"{text}\n", "是\n" if text == text[::-1] else "否\n"


def gen_upper(level, rng):
    n = [8, 40, 200][level]
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(n))
    return f"{text}\n", text.upper() + "\n"


def gen_word_count(level, rng):
    n = [3, 20, 100][level]
    words = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(2, 7)))
             for _ in range(n)]
    return " ".join(words) + "\n", f"{n}\n"


def gen_fib(level, rng):
    high = [15, 30, 45][level]
    n = rng.randint(1, high)
    a, b = 1, 1
    for _ in range(n - 1):
        a, b = b, a + b
    return f"{n}\n", f"{a}\n"


def gen_gcd(level, rng):
    high = [100, 10 ** 5, 10 ** 9][level]
    a, b = ints(rng, 1, high, 2)
    return f"{a} {b}\n", f"{gcd(a, b)}\n"


def gen_hanoi(level, rng):
    high = [10, 20, 30][level]
    n = rng.randint(1, high)
    return f"{n}\n", f"{(1 << n) - 1}\n"


def gen_rect_stars(level, rng):
    n = [3, 5, 8][level]
    m = [4, 6, 9][level]
    return f"{n} {m}\n", "\n".join("*" * m for _ in range(n)) + "\n"


def gen_triangle_stars(level, rng):
    n = [3, 5, 8][level]
    return f"{n}\n", "\n".join("*" * i for i in range(1, n + 1)) + "\n"


# ---------------------------------------------------------------
# 基础算法
# ---------------------------------------------------------------
def gen_narcissistic(level, rng):
    n = rng.randint(100, 999)
    total = sum(int(ch) ** 3 for ch in str(n))
    return f"{n}\n", "是\n" if total == n else "不是\n"


def gen_perfect(level, rng):
    high = [1000, 10000, 100000][level]
    n = rng.randint(2, high)
    total = sum(i for i in range(1, n) if n % i == 0)
    return f"{n}\n", "是\n" if total == n else "不是\n"


def gen_prime(level, rng):
    high = [1000, 10 ** 5, 10 ** 7][level]
    n = rng.randint(2, high)
    is_prime = all(n % i for i in range(2, int(n ** 0.5) + 1))
    return f"{n}\n", "是\n" if is_prime else "不是\n"


def gen_divisors(level, rng):
    high = [1000, 10 ** 6, 10 ** 7][level]
    n = rng.randint(1, high)
    count = sum(1 for i in range(1, int(n ** 0.5) + 1) if n % i == 0)
    count = count * 2 - (1 if int(n ** 0.5) ** 2 == n else 0)
    return f"{n}\n", f"{count}\n"


def gen_seven(level, rng):
    high = [100, 10000, 10 ** 6][level]
    n = rng.randint(1, high)
    count = sum(1 for i in range(1, n + 1) if i % 7 == 0 or "7" in str(i))
    return f"{n}\n", f"{count}\n"


def gen_day_of_year(level, rng):
    year = rng.randint(1900, [2100, 3000, 9999][level])
    month = rng.randint(1, 12)
    day = rng.randint(1, calendar.monthrange(year, month)[1])
    total = sum(calendar.monthrange(year, m)[1] for m in range(1, month)) + day
    return f"{year} {month} {day}\n", f"{total}\n"


def gen_kth(level, rng):
    n = [10, 100, 1000][level]
    k = rng.randint(1, n)
    values = ints(rng, -10 ** 6, 10 ** 6, n)
    return f"{n} {k}\n{arr_text(values)}\n", f"{sorted(values)[k - 1]}\n"


def gen_binary_search(level, rng):
    n = [10, 100, 1000][level]
    values = sorted(rng.sample(range(0, n * 10), n))
    if rng.random() < 0.8:
        target = rng.choice(values)
    else:
        target = rng.randint(0, n * 10)
        while target in values:
            target = rng.randint(0, n * 10)
    index = values.index(target) if target in values else -1
    return f"{n} {target}\n{arr_text(values)}\n", f"{index}\n"


def gen_change(level, rng):
    high = [100, 10000, 10 ** 7][level]
    amount = rng.randint(0, high)
    coins = [100, 50, 20, 10, 5, 1]
    left = amount
    count = 0
    for coin in coins:
        count += left // coin
        left %= coin
    return f"{amount}\n", f"{count}\n"


def gen_stairs(level, rng):
    high = [20, 30, 40][level]
    n = rng.randint(1, high)
    a, b = 1, 1
    for _ in range(n):
        a, b = b, a + b
    return f"{n}\n", f"{a}\n"


def gen_range_sum(level, rng):
    n = [50, 200, 500][level]
    q = [10, 30, 50][level]
    values = ints(rng, -1000, 1000, n)
    queries = []
    answers = []
    for _ in range(q):
        left = rng.randint(1, n)
        right = rng.randint(left, n)
        queries.append(f"{left} {right}")
        answers.append(str(sum(values[left - 1:right])))
    text = f"{n} {q}\n{arr_text(values)}\n" + "\n".join(queries) + "\n"
    return text, "\n".join(answers) + "\n"


# ---------------------------------------------------------------
# 数据结构
# ---------------------------------------------------------------
def gen_brackets(level, rng):
    pairs = [3, 10, 30][level]
    opens = "([{"
    closes = ")]}"
    stack = []
    text = []
    for _ in range(pairs):
        if stack and rng.random() < 0.5:
            text.append(closes[opens.index(stack.pop())])
        else:
            ch = rng.choice(opens)
            stack.append(ch)
            text.append(ch)
    while stack:
        text.append(closes[opens.index(stack.pop())])
    if rng.random() < 0.5:
        text = "".join(text)
    else:
        text = "".join(text)
        if text and rng.random() < 0.5:
            pos = rng.randrange(len(text))
            text = text[:pos] + rng.choice("()[]{}") + text[pos + 1:]
    source = "".join(text)
    ok = True
    stack = []
    mapping = {")": "(", "]": "[", "}": "{"}
    for ch in source:
        if ch in "([{":
            stack.append(ch)
        elif ch in mapping:
            if not stack or stack.pop() != mapping[ch]:
                ok = False
                break
    if stack:
        ok = False
    return f"{source}\n", "是\n" if ok else "否\n"


def gen_two_sum_index(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, -1000, 1000, n)
    i = rng.randrange(n)
    j = rng.randrange(n)
    while j == i:
        j = rng.randrange(n)
    target = values[i] + values[j]
    if i > j:
        i, j = j, i
    return f"{n} {target}\n{arr_text(values)}\n", f"{i} {j}\n"


def gen_linked_reverse(level, rng):
    n = [5, 30, 200][level]
    values = ints(rng, 0, 1000, n)
    return f"{n}\n{arr_text(values)}\n", arr_text(values[::-1]) + "\n"


def gen_preorder(level, rng):
    n = [7, 15, 31][level]
    values = ints(rng, 1, 100, n)
    nodes = [None] * (n + 1)

    def build(index):
        if index > n:
            return None
        left = build(index * 2)
        right = build(index * 2 + 1)
        return (values[index - 1], left, right)

    root = build(1)

    def preorder(node):
        if node is None:
            return []
        value, left, right = node
        return [value] + preorder(left) + preorder(right)

    expected = preorder(root)
    text = f"{n}\n{arr_text(values)}\n"
    return text, arr_text(expected) + "\n"


# ---------------------------------------------------------------
# 搜索算法 / 动态规划 / 数学 / 字符串算法
# ---------------------------------------------------------------
def gen_permutation(level, rng):
    n = [3, 4, 6][level]
    values = list(range(1, n + 1))
    result = [" ".join(str(v) for v in perm) for perm in itertools.permutations(values)]
    return f"{n}\n", "\n".join(result) + "\n"


def gen_maze(level, rng):
    n = [5, 8, 12][level]
    m = [5, 8, 12][level]
    grid = [[1] * m for _ in range(n)]
    row = col = 0
    grid[0][0] = 0
    while row != n - 1 or col != m - 1:
        if row == n - 1:
            col += 1
        elif col == m - 1:
            row += 1
        elif rng.random() < 0.5:
            row += 1
        else:
            col += 1
        grid[row][col] = 0
    for i in range(n):
        for j in range(m):
            if (i, j) != (0, 0) and (i, j) != (n - 1, m - 1) and grid[i][j] == 1 and rng.random() < 0.4:
                grid[i][j] = 0
    for _ in range(n * m // 4):
        i = rng.randrange(n)
        j = rng.randrange(m)
        if (i, j) not in ((0, 0), (n - 1, m - 1)):
            grid[i][j] = 1
    grid[0][0] = 0
    grid[n - 1][m - 1] = 0

    from collections import deque
    distance = [[-1] * m for _ in range(n)]
    distance[0][0] = 0
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 0 and distance[nx][ny] == -1:
                distance[nx][ny] = distance[x][y] + 1
                queue.append((nx, ny))
    answer = distance[n - 1][m - 1]
    text = f"{n} {m}\n" + "\n".join("".join(str(v) for v in line) for line in grid) + "\n"
    return text, f"{answer}\n"


def gen_max_subarray(level, rng):
    n = [10, 100, 1000][level]
    values = ints(rng, -100, 100, n)
    best = current = values[0]
    for v in values[1:]:
        current = max(v, current + v)
        best = max(best, current)
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_knapsack(level, rng):
    n = [5, 10, 20][level]
    capacity = [10, 50, 100][level]
    items = [(rng.randint(1, capacity), rng.randint(1, 100)) for _ in range(n)]
    dp = [0] * (capacity + 1)
    for weight, value in items:
        for cap in range(capacity, weight - 1, -1):
            dp[cap] = max(dp[cap], dp[cap - weight] + value)
    text = f"{n} {capacity}\n" + "\n".join(f"{w} {v}" for w, v in items) + "\n"
    return text, f"{dp[capacity]}\n"


def gen_combination(level, rng):
    n = [10, 30, 50][level]
    k = rng.randint(0, n)
    result = 1
    for i in range(k):
        result = result * (n - i) // (i + 1)
    return f"{n} {k}\n", f"{result}\n"


def gen_bin(level, rng):
    high = [255, 10 ** 6, 10 ** 12][level]
    n = rng.randint(0, high)
    return f"{n}\n", f"{bin(n)[2:]}\n"


def gen_popcount(level, rng):
    high = [255, 10 ** 9, 10 ** 15][level]
    n = rng.randint(0, high)
    return f"{n}\n", f"{bin(n).count('1')}\n"


def gen_substring_count(level, rng):
    n = [20, 100, 500][level]
    text = "".join(rng.choice("ab") for _ in range(n))
    m = [1, 2, 3][level]
    pattern = "".join(rng.choice("ab") for _ in range(m))
    count = sum(1 for i in range(n - m + 1) if text[i:i + m] == pattern)
    return f"{text}\n{pattern}\n", f"{count}\n"


# ---------------------------------------------------------------
# 二分查找
# ---------------------------------------------------------------
def gen_lower_bound(level, rng):
    n = [10, 100, 1000][level]
    values = sorted(rng.randint(0, max(1, n // 2)) for _ in range(n))
    target = rng.randint(-1, n // 2 + 1)
    index = bisect.bisect_left(values, target)
    return f"{n} {target}\n{arr_text(values)}\n", f"{index if index < n else -1}\n"


def gen_upper_bound(level, rng):
    n = [10, 100, 1000][level]
    values = sorted(rng.randint(0, max(1, n // 2)) for _ in range(n))
    target = rng.randint(-1, n // 2 + 1)
    index = bisect.bisect_right(values, target)
    return f"{n} {target}\n{arr_text(values)}\n", f"{index if index < n else -1}\n"


def gen_count_target(level, rng):
    n = [20, 200, 1000][level]
    values = sorted(rng.randint(0, max(1, n // 3)) for _ in range(n))
    target = rng.randint(0, max(1, n // 3))
    count = bisect.bisect_right(values, target) - bisect.bisect_left(values, target)
    return f"{n} {target}\n{arr_text(values)}\n", f"{count}\n"


def gen_isqrt(level, rng):
    high = [10 ** 4, 10 ** 9, 10 ** 18][level]
    n = rng.randint(0, high)
    return f"{n}\n", f"{math.isqrt(n)}\n"


def gen_wood_cut(level, rng):
    n = [5, 20, 50][level]
    lengths = [rng.randint(1, [50, 500, 2000][level]) for _ in range(n)]
    max_k = min([10, 30, 60][level], sum(lengths))
    k = rng.randint(1, max_k)
    low, high, answer = 1, max(lengths), 0
    while low <= high:
        mid = (low + high) // 2
        if sum(length // mid for length in lengths) >= k:
            answer = mid
            low = mid + 1
        else:
            high = mid - 1
    return f"{n} {k}\n{arr_text(lengths)}\n", f"{answer}\n"


def gen_ship(level, rng):
    n = [10, 50, 200][level]
    weights = [rng.randint(1, [10, 100, 1000][level]) for _ in range(n)]
    days = rng.randint(1, max(1, n // 3))

    def needed(capacity):
        total = 1
        current = 0
        for weight in weights:
            if current + weight > capacity:
                total += 1
                current = 0
            current += weight
        return total

    low, high = max(weights), sum(weights)
    while low < high:
        mid = (low + high) // 2
        if needed(mid) <= days:
            high = mid
        else:
            low = mid + 1
    return f"{n} {days}\n{arr_text(weights)}\n", f"{low}\n"


def gen_guess(level, rng):
    n = [100, 10 ** 6, 10 ** 9][level]
    return f"{n}\n", f"{(n - 1).bit_length()}\n"


# ---------------------------------------------------------------
# 搜索算法
# ---------------------------------------------------------------
def build_grid(rng, n, m, density):
    return [[1 if rng.random() < density else 0 for _ in range(m)] for _ in range(n)]


def grid_text(grid):
    return "\n".join("".join(str(value) for value in row) for row in grid) + "\n"


def gen_islands(level, rng):
    n = m = [5, 10, 20][level]
    grid = build_grid(rng, n, m, [0.45, 0.4, 0.35][level])
    seen = [[False] * m for _ in range(n)]
    count = 0
    for i in range(n):
        for j in range(m):
            if grid[i][j] == 1 and not seen[i][j]:
                count += 1
                stack = [(i, j)]
                seen[i][j] = True
                while stack:
                    x, y = stack.pop()
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 1 and not seen[nx][ny]:
                            seen[nx][ny] = True
                            stack.append((nx, ny))
    return f"{n} {m}\n{grid_text(grid)}", f"{count}\n"


def gen_max_island(level, rng):
    n = m = [5, 10, 20][level]
    grid = build_grid(rng, n, m, [0.45, 0.4, 0.35][level])
    seen = [[False] * m for _ in range(n)]
    best = 0
    for i in range(n):
        for j in range(m):
            if grid[i][j] == 1 and not seen[i][j]:
                size = 0
                stack = [(i, j)]
                seen[i][j] = True
                while stack:
                    x, y = stack.pop()
                    size += 1
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 1 and not seen[nx][ny]:
                            seen[nx][ny] = True
                            stack.append((nx, ny))
                best = max(best, size)
    return f"{n} {m}\n{grid_text(grid)}", f"{best}\n"


def gen_subset_count(level, rng):
    n = [10, 15, 20][level]
    values = [rng.randint(1, 20) for _ in range(n)]
    target = rng.randint(0, 30)
    dp = [0] * (target + 1)
    dp[0] = 1
    for value in values:
        for total in range(target, value - 1, -1):
            dp[total] += dp[total - value]
    return f"{n} {target}\n{arr_text(values)}\n", f"{dp[target]}\n"


def gen_rotten(level, rng):
    n = m = [5, 8, 12][level]
    grid = build_grid(rng, n, m, [0.75, 0.7, 0.65][level])
    cells = [(i, j) for i in range(n) for j in range(m) if grid[i][j] == 1]
    if not cells:
        cells = [(0, 0)]
        grid[0][0] = 1
    rotten_count = max(1, len(cells) // 5)
    rotten = rng.sample(cells, min(rotten_count, len(cells)))
    for i, j in rotten:
        grid[i][j] = 2

    from collections import deque
    queue = deque(rotten)
    distance = [[-1] * m for _ in range(n)]
    for i, j in rotten:
        distance[i][j] = 0
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 1 and distance[nx][ny] == -1:
                distance[nx][ny] = distance[x][y] + 1
                queue.append((nx, ny))
    answer = 0
    for i in range(n):
        for j in range(m):
            if grid[i][j] == 1:
                if distance[i][j] == -1:
                    answer = -1
                    break
                answer = max(answer, distance[i][j])
        if answer == -1:
            break
    return f"{n} {m}\n{grid_text(grid)}", f"{answer}\n"


def gen_knight(level, rng):
    n = [8, 20, 50][level]
    start = (rng.randrange(n), rng.randrange(n))
    end = (rng.randrange(n), rng.randrange(n))
    from collections import deque
    distance = [[-1] * n for _ in range(n)]
    distance[start[0]][start[1]] = 0
    queue = deque([start])
    moves = ((1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1))
    while queue:
        x, y = queue.popleft()
        if (x, y) == end:
            break
        for dx, dy in moves:
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < n and distance[nx][ny] == -1:
                distance[nx][ny] = distance[x][y] + 1
                queue.append((nx, ny))
    return (f"{n} {start[0]} {start[1]} {end[0]} {end[1]}\n",
            f"{distance[end[0]][end[1]]}\n")


# ---------------------------------------------------------------
# 动态规划
# ---------------------------------------------------------------
def gen_complete_knapsack(level, rng):
    n = [5, 10, 15][level]
    capacity = [10, 50, 100][level]
    items = [(rng.randint(1, capacity), rng.randint(1, 100)) for _ in range(n)]
    dp = [0] * (capacity + 1)
    for cap in range(1, capacity + 1):
        for weight, value in items:
            if cap >= weight:
                dp[cap] = max(dp[cap], dp[cap - weight] + value)
    text = f"{n} {capacity}\n" + "\n".join(f"{w} {v}" for w, v in items) + "\n"
    return text, f"{dp[capacity]}\n"


def gen_coin_change(level, rng):
    coins = [1, 2, 5, 10]
    amount = [20, 100, 1000][level]
    dp = [0] + [10 ** 9] * amount
    for total in range(1, amount + 1):
        for coin in coins:
            if total >= coin:
                dp[total] = min(dp[total], dp[total - coin] + 1)
    return f"{len(coins)} {amount}\n{arr_text(coins)}\n", f"{dp[amount]}\n"


def gen_lcs(level, rng):
    n = [8, 40, 120][level]
    m = [8, 40, 120][level]
    first = "".join(rng.choice("ab") for _ in range(n))
    second = "".join(rng.choice("ab") for _ in range(m))
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if first[i - 1] == second[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return f"{first}\n{second}\n", f"{dp[n][m]}\n"


def gen_edit_distance(level, rng):
    n = [6, 30, 80][level]
    m = [6, 30, 80][level]
    first = "".join(rng.choice("abc") for _ in range(n))
    second = "".join(rng.choice("abc") for _ in range(m))
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        dp[i][0] = i
    for j in range(m + 1):
        dp[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            cost = 0 if first[i - 1] == second[j - 1] else 1
            dp[i][j] = min(dp[i - 1][j] + 1, dp[i][j - 1] + 1, dp[i - 1][j - 1] + cost)
    return f"{first}\n{second}\n", f"{dp[n][m]}\n"


def gen_lis(level, rng):
    n = [10, 100, 1000][level]
    values = [rng.randint(-1000, 1000) for _ in range(n)]
    dp = [1] * n
    best = 0
    for i in range(n):
        for j in range(i):
            if values[j] < values[i]:
                dp[i] = max(dp[i], dp[j] + 1)
        best = max(best, dp[i])
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_number_triangle(level, rng):
    n = [4, 10, 20][level]
    rows = [[rng.randint(0, 99) for _ in range(i + 1)] for i in range(n)]
    dp = rows[-1][:]
    for i in range(n - 2, -1, -1):
        dp = [max(dp[j], dp[j + 1]) + rows[i][j] for j in range(i + 1)]
    text = f"{n}\n" + "\n".join(arr_text(row) for row in rows) + "\n"
    return text, f"{dp[0]}\n"


def gen_rob(level, rng):
    n = [5, 30, 200][level]
    values = [rng.randint(1, 1000) for _ in range(n)]
    if n == 1:
        answer = values[0]
    else:
        prev, current = values[0], max(values[0], values[1])
        for i in range(2, n):
            prev, current = current, max(current, prev + values[i])
        answer = current
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_multi_knapsack(level, rng):
    n = [5, 10, 15][level]
    capacity = [10, 50, 100][level]
    items = [(rng.randint(1, capacity), rng.randint(1, 100), rng.randint(1, 3)) for _ in range(n)]
    dp = [0] * (capacity + 1)
    for weight, value, count in items:
        for _ in range(count):
            for cap in range(capacity, weight - 1, -1):
                dp[cap] = max(dp[cap], dp[cap - weight] + value)
    text = f"{n} {capacity}\n" + "\n".join(f"{w} {v} {c}" for w, v, c in items) + "\n"
    return text, f"{dp[capacity]}\n"


# ---------------------------------------------------------------
# 链表与二叉树
# ---------------------------------------------------------------
def gen_middle_node(level, rng):
    n = [5, 30, 200][level]
    values = [rng.randint(0, 1000) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{values[n // 2]}\n"


def gen_merge_lists(level, rng):
    n = [5, 20, 100][level]
    m = [5, 20, 100][level]
    first = sorted(rng.randint(0, 1000) for _ in range(n))
    second = sorted(rng.randint(0, 1000) for _ in range(m))
    merged = sorted(first + second)
    return f"{n} {m}\n{arr_text(first)}\n{arr_text(second)}\n", arr_text(merged) + "\n"


def gen_remove_node(level, rng):
    n = [6, 30, 200][level]
    values = [rng.randint(0, 20) for _ in range(n)]
    target = rng.randint(0, 20)
    remaining = [value for value in values if value != target]
    if not remaining:
        values[0] = target + 1
        remaining = [value for value in values if value != target]
    return f"{n} {target}\n{arr_text(values)}\n", arr_text(remaining) + "\n"


def gen_kth_from_end(level, rng):
    n = [5, 30, 200][level]
    k = rng.randint(1, n)
    values = [rng.randint(0, 1000) for _ in range(n)]
    return f"{n} {k}\n{arr_text(values)}\n", f"{values[n - k]}\n"


def gen_inorder(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]

    def traverse(index):
        if index > n:
            return []
        return traverse(index * 2) + [values[index - 1]] + traverse(index * 2 + 1)

    return f"{n}\n{arr_text(values)}\n", arr_text(traverse(1)) + "\n"


def gen_leaf_count(level, rng):
    n = [7, 15, 31][level]
    return f"{n}\n", f"{n - n // 2}\n"


def gen_tree_height(level, rng):
    n = [7, 15, 31][level]
    return f"{n}\n", f"{n.bit_length()}\n"


# ---------------------------------------------------------------
# 前缀和与差分
# ---------------------------------------------------------------
def gen_matrix_sum(level, rng):
    n = m = [5, 15, 30][level]
    q = [5, 10, 20][level]
    grid = [[rng.randint(0, 100) for _ in range(m)] for _ in range(n)]
    prefix = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            prefix[i][j] = (grid[i - 1][j - 1] + prefix[i - 1][j]
                            + prefix[i][j - 1] - prefix[i - 1][j - 1])
    queries = []
    answers = []
    for _ in range(q):
        x1 = rng.randint(1, n)
        x2 = rng.randint(x1, n)
        y1 = rng.randint(1, m)
        y2 = rng.randint(y1, m)
        queries.append(f"{x1} {y1} {x2} {y2}")
        answers.append(str(prefix[x2][y2] - prefix[x1 - 1][y2]
                           - prefix[x2][y1 - 1] + prefix[x1 - 1][y1 - 1]))
    text = f"{n} {m} {q}\n" + "\n".join(arr_text(row) for row in grid) + "\n" + "\n".join(queries) + "\n"
    return text, "\n".join(answers) + "\n"


def gen_diff_array(level, rng):
    n = [10, 50, 200][level]
    m = [5, 20, 50][level]
    values = [rng.randint(0, 1000) for _ in range(n)]
    diff = [0] * (n + 1)
    ops = []
    for _ in range(m):
        left = rng.randint(1, n)
        right = rng.randint(left, n)
        delta = rng.randint(-100, 100)
        ops.append(f"{left} {right} {delta}")
        diff[left - 1] += delta
        diff[right] -= delta
    current = 0
    final = []
    for i in range(n):
        current += diff[i]
        final.append(values[i] + current)
    text = f"{n} {m}\n{arr_text(values)}\n" + "\n".join(ops) + "\n"
    return text, arr_text(final) + "\n"


# ---------------------------------------------------------------
# 枚举、栈队列、递推、模拟
# ---------------------------------------------------------------
def gen_chicken100(level, rng):
    money, total = [(100, 100), (200, 200), (300, 300)][level]
    count = 0
    for roosters in range(money // 5 + 1):
        for hens in range(money // 3 + 1):
            chicks = total - roosters - hens
            if chicks >= 0 and chicks % 3 == 0 and 5 * roosters + 3 * hens + chicks // 3 == money:
                count += 1
    return f"{money} {total}\n", f"{count}\n"


def gen_twin_primes(level, rng):
    limit = [1000, 10 ** 5, 10 ** 6][level]
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = [False] * ((limit - i * i) // i + 1)
    count = sum(1 for p in range(2, limit - 1) if sieve[p] and sieve[p + 2])
    return f"{limit}\n", f"{count}\n"


def gen_pythagorean(level, rng):
    limit = [50, 200, 500][level]
    count = 0
    for c in range(1, limit + 1):
        c2 = c * c
        for a in range(1, c):
            b2 = c2 - a * a
            b = math.isqrt(b2)
            if b >= a and b * b == b2 and b < c:
                count += 1
    return f"{limit}\n", f"{count}\n"


def gen_postfix(level, rng):
    def build(depth):
        if depth == 0 or rng.random() < 0.25:
            value = rng.randint(1, 5)
            return [str(value)], value
        left, left_value = build(depth - 1)
        right, right_value = build(depth - 1)
        op = rng.choice("+-*")
        if op == "+":
            value = left_value + right_value
        elif op == "-":
            value = left_value - right_value
        else:
            value = left_value * right_value
        return left + right + [op], value

    tokens, answer = build([2, 3, 4][level])
    return " ".join(tokens) + "\n", f"{answer}\n"


def gen_sliding_max(level, rng):
    n = [20, 50, 100][level]
    k = [3, 5, 8][level]
    values = [rng.randint(-50, 50) for _ in range(n)]
    windows = [max(values[i:i + k]) for i in range(n - k + 1)]
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(windows) + "\n"


def gen_pascal_row(level, rng):
    n = [5, 10, 20][level]
    row = [math.comb(n - 1, k) for k in range(n)]
    return f"{n}\n", arr_text(row) + "\n"


def gen_catalan(level, rng):
    n = [10, 20, 30][level]
    value = math.comb(2 * n, n) // (n + 1)
    return f"{n}\n", f"{value}\n"


def gen_plane(level, rng):
    n = [10, 100, 1000][level]
    return f"{n}\n", f"{n * (n + 1) // 2 + 1}\n"


def gen_spiral(level, rng):
    n = [3, 5, 8][level]
    matrix = [[0] * n for _ in range(n)]
    top, bottom, left, right = 0, n - 1, 0, n - 1
    value = 1
    while top <= bottom and left <= right:
        for j in range(left, right + 1):
            matrix[top][j] = value
            value += 1
        top += 1
        for i in range(top, bottom + 1):
            matrix[i][right] = value
            value += 1
        right -= 1
        if top <= bottom:
            for j in range(right, left - 1, -1):
                matrix[bottom][j] = value
                value += 1
            bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):
                matrix[i][left] = value
                value += 1
            left += 1
    text = f"{n}\n" + "\n".join(arr_text(row) for row in matrix) + "\n"
    return text, text.split("\n", 1)[1]


def gen_josephus(level, rng):
    n = [10, 30, 100][level]
    k = [2, 3, 5][level]
    people = list(range(1, n + 1))
    index = 0
    while len(people) > 1:
        index = (index + k - 1) % len(people)
        people.pop(index)
    return f"{n} {k}\n", f"{people[0]}\n"


# ---------------------------------------------------------------
# 第二批：递归、图形、哈希、栈、链表、二叉树、二分、搜索、DP、数论、位运算、字符串
# ---------------------------------------------------------------
def gen_factorial_rec(level, rng):
    n = [5, 10, 15][level]
    value = 1
    for i in range(1, n + 1):
        value *= i
    return f"{n}\n", f"{value}\n"


def gen_fast_power(level, rng):
    a = rng.randint(2, 9)
    b = [10, 30, 60][level]
    return f"{a} {b}\n", f"{a ** b}\n"


def gen_recursive_sum(level, rng):
    n = [10, 100, 10000][level]
    return f"{n}\n", f"{n * (n + 1) // 2}\n"


def gen_isosceles(level, rng):
    n = [3, 5, 8][level]
    lines = [" " * (n - i - 1) + "*" * (2 * i + 1) for i in range(n)]
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_diamond(level, rng):
    n = [3, 5, 7][level]
    half = n // 2
    lines = []
    for i in range(n):
        level_index = min(i, n - 1 - i)
        lines.append(" " * (half - level_index) + "*" * (2 * level_index + 1))
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_hollow_square(level, rng):
    n = [3, 5, 8][level]
    lines = []
    for i in range(n):
        if i == 0 or i == n - 1:
            lines.append("*" * n)
        else:
            lines.append("*" + " " * (n - 2) + "*")
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_first_unique(level, rng):
    text = "".join(rng.choice("abcde") for _ in range([10, 50, 100][level]))
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    answer = "无"
    for ch in text:
        if counts[ch] == 1:
            answer = ch
            break
    return f"{text}\n", f"{answer}\n"


def gen_longest_consecutive(level, rng):
    n = [10, 100, 1000][level]
    values = [rng.randint(0, n) for _ in range(n)]
    unique = set(values)
    best = 0
    for value in unique:
        if value - 1 not in unique:
            current = value
            length = 1
            while current + 1 in unique:
                current += 1
                length += 1
            best = max(best, length)
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_char_frequency(level, rng):
    text = "".join(rng.choice("abcde") for _ in range([20, 60, 120][level]))
    counts = {}
    for ch in text:
        counts[ch] = counts.get(ch, 0) + 1
    best = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0]
    return f"{text}\n", f"{best[0]} {best[1]}\n"


def gen_next_greater(level, rng):
    n = [10, 50, 100][level]
    values = [rng.randint(0, 30) for _ in range(n)]
    result = [-1] * n
    stack = []
    for i in range(n - 1, -1, -1):
        while stack and values[stack[-1]] <= values[i]:
            stack.pop()
        result[i] = values[stack[-1]] if stack else -1
        stack.append(i)
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_daily_temps(level, rng):
    n = [10, 50, 100][level]
    temps = [rng.randint(0, 30) for _ in range(n)]
    result = [0] * n
    stack = []
    for i in range(n - 1, -1, -1):
        while stack and temps[stack[-1]] <= temps[i]:
            stack.pop()
        result[i] = stack[-1] - i if stack else 0
        stack.append(i)
    return f"{n}\n{arr_text(temps)}\n", arr_text(result) + "\n"


def gen_cycle_check(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(0, 100) for _ in range(n)]
    nxt = [i + 1 for i in range(n)]
    nxt[-1] = -1
    if rng.random() < 0.5:
        nxt[-1] = rng.randrange(n)
    slow = fast = 0
    has_cycle = False
    while fast != -1 and nxt[fast] != -1:
        slow = nxt[slow]
        fast = nxt[nxt[fast]]
        if slow == fast:
            has_cycle = True
            break
    text = f"{n}\n{arr_text(values)}\n{arr_text(nxt)}\n"
    return text, "有环\n" if has_cycle else "无环\n"


def gen_remove_kth(level, rng):
    n = [5, 20, 50][level]
    k = rng.randint(1, n - 1)
    values = [rng.randint(0, 100) for _ in range(n)]
    remaining = values[:n - k] + values[n - k + 1:]
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(remaining) + "\n"


def gen_postorder(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]

    def walk(index):
        if index > n:
            return []
        return walk(index * 2) + walk(index * 2 + 1) + [values[index - 1]]

    return f"{n}\n{arr_text(values)}\n", arr_text(walk(1)) + "\n"


def gen_tree_sum(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{sum(values)}\n"


def gen_peak_index(level, rng):
    n = [10, 50, 100][level]
    peak = rng.randint(1, n - 2)
    values = [0] * n
    values[peak] = rng.randint(50, 100)
    for i in range(peak - 1, -1, -1):
        values[i] = values[i + 1] - rng.randint(1, 5)
    for i in range(peak + 1, n):
        values[i] = values[i - 1] - rng.randint(1, 5)
    return f"{n}\n{arr_text(values)}\n", f"{peak}\n"


def gen_rotated_min(level, rng):
    n = [10, 50, 100][level]
    values = sorted(rng.sample(range(0, n * 10), n))
    shift = rng.randint(1, n - 1)
    rotated = values[shift:] + values[:shift]
    return f"{n}\n{arr_text(rotated)}\n", f"{values[0]}\n"


def gen_n_queens(level, rng):
    n = [4, 5, 6][level]

    def place(row, cols, diag1, diag2):
        if row == n:
            return 1
        total = 0
        available = ((1 << n) - 1) & ~(cols | diag1 | diag2)
        while available:
            bit = available & -available
            available -= bit
            total += place(row + 1, cols | bit, (diag1 | bit) << 1, (diag2 | bit) >> 1)
        return total

    return f"{n}\n", f"{place(0, 0, 0, 0)}\n"


def gen_maze_reachable(level, rng):
    n = m = [5, 8, 12][level]
    grid = [[1 if rng.random() < 0.35 else 0 for _ in range(m)] for _ in range(n)]
    grid[0][0] = 0
    grid[n - 1][m - 1] = 0
    from collections import deque
    seen = [[False] * m for _ in range(n)]
    seen[0][0] = True
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 0 and not seen[nx][ny]:
                seen[nx][ny] = True
                queue.append((nx, ny))
    return f"{n} {m}\n{grid_text(grid)}", ("YES\n" if seen[n - 1][m - 1] else "NO\n")


def gen_unique_paths(level, rng):
    n, m = [(3, 5), (6, 10), (10, 15)][level]
    dp = [[1] * m for _ in range(n)]
    for i in range(1, n):
        for j in range(1, m):
            dp[i][j] = dp[i - 1][j] + dp[i][j - 1]
    return f"{n} {m}\n", f"{dp[n - 1][m - 1]}\n"


def gen_min_path_sum(level, rng):
    n, m = [(3, 5), (6, 10), (10, 12)][level]
    grid = [[rng.randint(1, 9) for _ in range(m)] for _ in range(n)]
    dp = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            if i == 0 and j == 0:
                dp[i][j] = grid[i][j]
            elif i == 0:
                dp[i][j] = dp[i][j - 1] + grid[i][j]
            elif j == 0:
                dp[i][j] = dp[i - 1][j] + grid[i][j]
            else:
                dp[i][j] = min(dp[i - 1][j], dp[i][j - 1]) + grid[i][j]
    text = f"{n} {m}\n" + "\n".join(arr_text(row) for row in grid) + "\n"
    return text, f"{dp[n - 1][m - 1]}\n"


def gen_climb_cost(level, rng):
    n = [5, 15, 30][level]
    cost = [rng.randint(1, 20) for _ in range(n)]
    if n == 1:
        answer = cost[0]
    else:
        prev, current = cost[0], cost[1]
        for i in range(2, n):
            prev, current = current, min(prev, current) + cost[i]
        answer = min(prev, current)
    return f"{n}\n{arr_text(cost)}\n", f"{answer}\n"


def gen_lcm(level, rng):
    limit = [100, 10 ** 4, 10 ** 6][level]
    a = rng.randint(1, limit)
    b = rng.randint(1, limit)
    return f"{a} {b}\n", f"{a * b // math.gcd(a, b)}\n"


def gen_factorize(level, rng):
    n = rng.randint(2, [100, 10 ** 5, 10 ** 9][level])
    value = n
    factors = []
    divisor = 2
    while divisor * divisor <= value:
        while value % divisor == 0:
            factors.append(divisor)
            value //= divisor
        divisor += 1
    if value > 1:
        factors.append(value)
    return f"{n}\n", arr_text(factors) + "\n"


def gen_euler_phi(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    result = n
    value = n
    divisor = 2
    while divisor * divisor <= value:
        if value % divisor == 0:
            result -= result // divisor
            while value % divisor == 0:
                value //= divisor
        divisor += 1
    if value > 1:
        result -= result // value
    return f"{n}\n", f"{result}\n"


def gen_xor_single(level, rng):
    pairs = [4, 50, 500][level]
    unique = rng.randint(1, 1000)
    values = [unique]
    for _ in range(pairs):
        value = rng.randint(1, 1000)
        values.extend([value, value])
    rng.shuffle(values)
    answer = 0
    for value in values:
        answer ^= value
    return f"{len(values)}\n{arr_text(values)}\n", f"{answer}\n"


def gen_base_convert(level, rng):
    n = rng.randint(0, [100, 10 ** 5, 10 ** 9][level])
    return f"{n}\n", f"{n:X}\n"


def gen_bin_to_dec(level, rng):
    length = [8, 20, 40][level]
    text = "1" + "".join(rng.choice("01") for _ in range(length - 1))
    return f"{text}\n", f"{int(text, 2)}\n"


def gen_permutation_count(level, rng):
    n, k = [(5, 2), (10, 4), (15, 7)][level]
    return f"{n} {k}\n", f"{math.perm(n, k)}\n"


def gen_longest_common_prefix(level, rng):
    count = [3, 5, 8][level]
    prefix = "".join(rng.choice("abc") for _ in range(rng.randint(1, 3)))
    words = [prefix + "".join(rng.choice("abc") for _ in range(rng.randint(0, 5)))
             for _ in range(count)]
    answer = words[0]
    for word in words[1:]:
        while not word.startswith(answer):
            answer = answer[:-1]
    return f"{count}\n" + "\n".join(words) + "\n", f"{answer}\n"


def gen_count_char(level, rng):
    text = "".join(rng.choice("abcde") for _ in range([20, 60, 120][level]))
    target = rng.choice("abcde")
    return f"{text}\n{target}\n", f"{text.count(target)}\n"


def gen_replace_char(level, rng):
    text = "".join(rng.choice("abc") for _ in range([20, 60, 120][level]))
    old = rng.choice("abc")
    new = rng.choice("xyz")
    return f"{text}\n{old}\n{new}\n", f"{text.replace(old, new)}\n"


def gen_rotate_array(level, rng):
    n = [10, 30, 60][level]
    k = rng.randint(1, n)
    values = [rng.randint(0, 100) for _ in range(n)]
    shift = k % n
    rotated = values[-shift:] + values[:-shift] if shift else values
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(rotated) + "\n"


def gen_pair_sum_count(level, rng):
    n = [10, 50, 200][level]
    values = [rng.randint(0, 30) for _ in range(n)]
    target = rng.randint(0, 40)
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            if values[i] + values[j] == target:
                count += 1
    return f"{n} {target}\n{arr_text(values)}\n", f"{count}\n"


def gen_second_max(level, rng):
    n = [5, 20, 100][level]
    values = rng.sample(range(0, n * 10 + 10), n)
    return f"{n}\n{arr_text(values)}\n", f"{sorted(values)[-2]}\n"


def gen_digit_count(level, rng):
    n = rng.randint(0, [100, 10 ** 6, 10 ** 12][level])
    return f"{n}\n", f"{len(str(n))}\n"


def gen_trailing_zeros(level, rng):
    n = [10, 100, 1000][level]
    count = 0
    power = 5
    while power <= n:
        count += n // power
        power *= 5
    return f"{n}\n", f"{count}\n"


def gen_season(level, rng):
    month = rng.randint(1, 12)
    if month in (3, 4, 5):
        answer = "春"
    elif month in (6, 7, 8):
        answer = "夏"
    elif month in (9, 10, 11):
        answer = "秋"
    else:
        answer = "冬"
    return f"{month}\n", f"{answer}\n"


def gen_quadrant(level, rng):
    x = rng.choice([-1, 1]) * rng.randint(1, 100)
    y = rng.choice([-1, 1]) * rng.randint(1, 100)
    if x > 0 and y > 0:
        answer = 1
    elif x < 0 and y > 0:
        answer = 2
    elif x < 0 and y < 0:
        answer = 3
    else:
        answer = 4
    return f"{x} {y}\n", f"{answer}\n"


def gen_echo_int(level, rng):
    n = rng.randint(-1000, 1000)
    return f"{n}\n", f"{n}\n"


def gen_sum_two_lines(level, rng):
    a = rng.randint(-1000, 1000)
    b = rng.randint(-1000, 1000)
    return f"{a}\n{b}\n", f"{a + b}\n"


def gen_sort_desc(level, rng):
    n = [10, 50, 200][level]
    values = [rng.randint(0, 1000) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", arr_text(sorted(values, reverse=True)) + "\n"


def gen_merge_two_sorted(level, rng):
    n = [5, 20, 100][level]
    m = [5, 20, 100][level]
    first = sorted(rng.randint(0, 500) for _ in range(n))
    second = sorted(rng.randint(0, 500) for _ in range(m))
    return (f"{n} {m}\n{arr_text(first)}\n{arr_text(second)}\n",
            arr_text(sorted(first + second)) + "\n")


def gen_activity_select(level, rng):
    n = [5, 20, 50][level]
    intervals = []
    current = 0
    for _ in range(n):
        start = current + rng.randint(1, 5)
        end = start + rng.randint(1, 5)
        intervals.append((start, end))
        current = start
    ordered = sorted(intervals, key=lambda item: item[1])
    count = 0
    last_end = 0
    for start, end in ordered:
        if start >= last_end:
            count += 1
            last_end = end
    text = f"{n}\n" + "\n".join(f"{s} {e}" for s, e in intervals) + "\n"
    return text, f"{count}\n"


def gen_replace_substring(level, rng):
    text = "".join(rng.choice("ab") for _ in range([20, 60, 120][level]))
    pattern = "".join(rng.choice("ab") for _ in range(2))
    replacement = "x"
    return f"{text}\n{pattern}\n{replacement}\n", f"{text.replace(pattern, replacement)}\n"


# ---------------------------------------------------------------
# 第三批：前缀和、背包、链表、树、栈、哈希、二分答案、贪心、模拟、枚举、
# 排序、字符串、数论、位运算、组合、DP、搜索、递归、循环、条件、输入输出、数组
# ---------------------------------------------------------------
def gen_subarray_sum_k(level, rng):
    n = [15, 100, 500][level]
    values = [rng.randint(1, 10) for _ in range(n)]
    target = rng.randint(1, 30)
    prefix = 0
    seen = {0: 1}
    count = 0
    for value in values:
        prefix += value
        count += seen.get(prefix - target, 0)
        seen[prefix] = seen.get(prefix, 0) + 1
    return f"{n} {target}\n{arr_text(values)}\n", f"{count}\n"


def gen_diff_restore(level, rng):
    n = [5, 20, 50][level]
    diff = [rng.randint(-10, 10) for _ in range(n)]
    values = [diff[0]]
    for i in range(1, n):
        values.append(values[-1] + diff[i])
    return f"{n}\n{arr_text(diff)}\n", arr_text(values) + "\n"


def gen_prefix_parity(level, rng):
    n = [10, 100, 500][level]
    values = [rng.randint(1, 10) for _ in range(n)]
    parity = 0
    counts = [1, 0]
    total = 0
    for value in values:
        parity ^= value & 1
        total += counts[1 - parity]
        counts[parity] += 1
    return f"{n}\n{arr_text(values)}\n", f"{total}\n"


def gen_group_knapsack(level, rng):
    groups = [2, 3, 4][level]
    capacity = [10, 30, 60][level]
    data = []
    for _ in range(groups):
        items = [(rng.randint(1, capacity), rng.randint(1, 50)) for _ in range(rng.randint(1, 3))]
        data.append(items)
    dp = [0] * (capacity + 1)
    for items in data:
        new_dp = dp[:]
        for cap in range(capacity + 1):
            for weight, value in items:
                if cap >= weight:
                    new_dp[cap] = max(new_dp[cap], dp[cap - weight] + value)
        dp = new_dp
    lines = [f"{groups} {capacity}"]
    for items in data:
        lines.append(str(len(items)) + " " + " ".join(f"{w} {v}" for w, v in items))
    return "\n".join(lines) + "\n", f"{dp[capacity]}\n"


def gen_count_ways_fill(level, rng):
    n = [5, 10, 15][level]
    capacity = [10, 30, 50][level]
    items = [rng.randint(1, capacity) for _ in range(n)]
    dp = [0] * (capacity + 1)
    dp[0] = 1
    for weight in items:
        for cap in range(capacity, weight - 1, -1):
            dp[cap] += dp[cap - weight]
    return f"{n} {capacity}\n{arr_text(items)}\n", f"{dp[capacity]}\n"


def gen_min_items_exact(level, rng):
    n = [5, 10, 15][level]
    capacity = [10, 30, 50][level]
    weights = [rng.randint(1, capacity) for _ in range(n)]
    weights[0] = capacity
    dp = [10 ** 9] * (capacity + 1)
    dp[0] = 0
    for weight in weights:
        for cap in range(capacity, weight - 1, -1):
            dp[cap] = min(dp[cap], dp[cap - weight] + 1)
    answer = -1 if dp[capacity] >= 10 ** 9 else dp[capacity]
    return f"{n} {capacity}\n{arr_text(weights)}\n", f"{answer}\n"


def gen_remove_duplicates_sorted(level, rng):
    n = [8, 30, 100][level]
    values = sorted(rng.randint(0, n // 2) for _ in range(n))
    result = []
    for value in values:
        if not result or result[-1] != value:
            result.append(value)
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_sort_linked(level, rng):
    n = [5, 30, 100][level]
    values = [rng.randint(0, 1000) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", arr_text(sorted(values)) + "\n"


def gen_invert_tree(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    result = []
    start, width = 0, 1
    while start < n:
        result.extend(reversed(values[start:start + width]))
        start += width
        width *= 2
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_tree_count_greater(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    target = rng.randint(1, 100)
    return f"{n} {target}\n{arr_text(values)}\n", f"{sum(1 for v in values if v > target)}\n"


def gen_min_stack(level, rng):
    m = [8, 20, 40][level]
    stack = []
    operations = []
    outputs = []
    for _ in range(m):
        choices = ["push"]
        if stack:
            choices.extend(["pop", "min"])
        operation = rng.choice(choices)
        if operation == "push":
            value = rng.randint(-50, 50)
            stack.append((value, value if not stack else min(value, stack[-1][1])))
            operations.append(f"push {value}")
        elif operation == "pop":
            stack.pop()
            operations.append("pop")
        else:
            operations.append("min")
            outputs.append(str(stack[-1][1]))
    return f"{m}\n" + "\n".join(operations) + "\n", "\n".join(outputs) + "\n"


def gen_has_duplicate(level, rng):
    n = [10, 50, 200][level]
    values = [rng.randint(0, n) for _ in range(n)]
    if rng.random() < 0.5 and n > 2:
        values[1] = values[0]
    answer = "YES" if len(set(values)) < len(values) else "NO"
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_isomorphic(level, rng):
    n = [6, 20, 50][level]
    first = "".join(rng.choice("abc") for _ in range(n))
    mapping = dict(zip("abc", rng.sample("xyz", 3)))
    second = "".join(mapping[ch] for ch in first)
    if rng.random() < 0.5 and n > 1:
        index = rng.randrange(n)
        second = second[:index] + rng.choice("xyz") + second[index + 1:]

    def isomorphic(a, b):
        if len(a) != len(b):
            return False
        forward, backward = {}, {}
        for x, y in zip(a, b):
            if x in forward and forward[x] != y:
                return False
            if y in backward and backward[y] != x:
                return False
            forward[x] = y
            backward[y] = x
        return True

    answer = "YES" if isomorphic(first, second) else "NO"
    return f"{first}\n{second}\n", f"{answer}\n"


def gen_split_array(level, rng):
    n = [10, 50, 100][level]
    parts = [2, 3, 5][level]
    values = [rng.randint(1, 100) for _ in range(n)]

    def parts_needed(limit):
        total = 1
        current = 0
        for value in values:
            if current + value > limit:
                total += 1
                current = 0
            current += value
        return total

    low, high = max(values), sum(values)
    while low < high:
        mid = (low + high) // 2
        if parts_needed(mid) <= parts:
            high = mid
        else:
            low = mid + 1
    return f"{n} {parts}\n{arr_text(values)}\n", f"{low}\n"


def gen_koko(level, rng):
    n = [5, 20, 50][level]
    piles = [rng.randint(1, 100) for _ in range(n)]
    hours = n + rng.randint(0, n)

    def needed(speed):
        return sum((pile + speed - 1) // speed for pile in piles)

    low, high = 1, max(piles)
    while low < high:
        mid = (low + high) // 2
        if needed(mid) <= hours:
            high = mid
        else:
            low = mid + 1
    return f"{n} {hours}\n{arr_text(piles)}\n", f"{low}\n"


def gen_jump_game(level, rng):
    n = [10, 50, 100][level]
    values = [rng.randint(0, 5) for _ in range(n)]
    values[0] = max(values[0], 1)
    reach = 0
    for i, value in enumerate(values):
        if i > reach:
            break
        reach = max(reach, i + value)
    answer = "YES" if reach >= n - 1 else "NO"
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_cookies(level, rng):
    n = [5, 20, 50][level]
    m = [5, 20, 50][level]
    greed = [rng.randint(1, 20) for _ in range(n)]
    sizes = [rng.randint(1, 20) for _ in range(m)]
    greed.sort()
    sizes.sort()
    child = cookie = 0
    while child < n and cookie < m:
        if sizes[cookie] >= greed[child]:
            child += 1
        cookie += 1
    return f"{n} {m}\n{arr_text(greed)}\n{arr_text(sizes)}\n", f"{child}\n"


def gen_transpose(level, rng):
    n, m = [(3, 4), (5, 8), (8, 10)][level]
    grid = [[rng.randint(0, 100) for _ in range(m)] for _ in range(n)]
    result = [[grid[i][j] for i in range(n)] for j in range(m)]
    text = f"{n} {m}\n" + "\n".join(arr_text(row) for row in grid) + "\n"
    output = "\n".join(arr_text(row) for row in result) + "\n"
    return text, output


def gen_next_day(level, rng):
    year = [2020, 1999, 2000][level]
    month = rng.randint(1, 12)
    day = rng.randint(1, calendar.monthrange(year, month)[1])
    current = date(year, month, day)
    following = current + timedelta(days=1)
    return (f"{current.year} {current.month} {current.day}\n",
            f"{following.year} {following.month} {following.day}\n")


def gen_compress_string(level, rng):
    n = [12, 40, 80][level]
    text = "".join(rng.choice("abc") for _ in range(n))
    result = []
    index = 0
    while index < n:
        j = index
        while j < n and text[j] == text[index]:
            j += 1
        result.append(f"{text[index]}{j - index}")
        index = j
    return f"{text}\n", "".join(result) + "\n"


def gen_count_squares(level, rng):
    n = rng.randint(0, [100, 10 ** 5, 10 ** 9][level])
    return f"{n}\n", f"{math.isqrt(n)}\n"


def gen_palindromic_primes(level, rng):
    limit = [1000, 10 ** 5, 10 ** 6][level]
    sieve = [True] * (limit + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = [False] * ((limit - i * i) // i + 1)
    count = 0
    for value in range(2, limit + 1):
        if sieve[value] and str(value) == str(value)[::-1]:
            count += 1
    return f"{limit}\n", f"{count}\n"


def gen_multi_key_sort(level, rng):
    n = [5, 20, 50][level]
    pairs = [(rng.randint(0, 100), i + 1) for i in range(n)]
    ordered = sorted(pairs, key=lambda item: (-item[0], item[1]))
    text = f"{n}\n" + "\n".join(f"{score} {index}" for score, index in pairs) + "\n"
    return text, arr_text([index for _, index in ordered]) + "\n"


def gen_abs_sort(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(-100, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", arr_text(sorted(values, key=lambda x: (abs(x), x))) + "\n"


def gen_char_types(level, rng):
    n = [20, 60, 120][level]
    text = "".join(rng.choice("abcde0123456789") for _ in range(n))
    letters = sum(ch.isalpha() for ch in text)
    return f"{text}\n", f"{letters} {n - letters}\n"


def gen_anagram(level, rng):
    n = [6, 20, 50][level]
    first = "".join(rng.choice("abc") for _ in range(n))
    second = list(first)
    rng.shuffle(second)
    second = "".join(second)
    if rng.random() < 0.5 and n > 1:
        second = second[:-1] + rng.choice("abc")
    answer = "YES" if sorted(first) == sorted(second) else "NO"
    return f"{first}\n{second}\n", f"{answer}\n"


def gen_can_permute_palindrome(level, rng):
    n = [10, 30, 60][level]
    text = "".join(rng.choice("abcd") for _ in range(n))
    odd = sum(1 for count in Counter(text).values() if count % 2 == 1)
    answer = "YES" if odd <= 1 else "NO"
    return f"{text}\n", f"{answer}\n"


def gen_find_substring(level, rng):
    n = [20, 60, 120][level]
    text = "".join(rng.choice("ab") for _ in range(n))
    length = rng.randint(2, 3)
    if rng.random() < 0.7:
        start = rng.randint(0, n - length)
        pattern = text[start:start + length]
    else:
        pattern = "".join(rng.choice("ab") for _ in range(length))
    return f"{text}\n{pattern}\n", f"{text.find(pattern)}\n"


def gen_contains_substring(level, rng):
    n = [20, 60, 120][level]
    text = "".join(rng.choice("ab") for _ in range(n))
    length = rng.randint(2, 3)
    pattern = ("".join(rng.choice("ab") for _ in range(length))
               if rng.random() < 0.5 else text[rng.randint(0, n - length):][:length])
    return f"{text}\n{pattern}\n", ("YES\n" if pattern in text else "NO\n")


def gen_divisor_sum(level, rng):
    n = rng.randint(1, [100, 10 ** 5, 10 ** 9][level])
    total = 0
    divisor = 1
    while divisor * divisor <= n:
        if n % divisor == 0:
            total += divisor
            if divisor != n // divisor:
                total += n // divisor
        divisor += 1
    return f"{n}\n", f"{total}\n"


def gen_pow_mod(level, rng):
    a = rng.randint(2, 9)
    b = [10, 100, 1000][level]
    mod = [97, 10 ** 4 + 7, 10 ** 9 + 7][level]
    return f"{a} {b} {mod}\n", f"{pow(a, b, mod)}\n"


def gen_is_power_of_two(level, rng):
    if rng.random() < 0.5:
        n = 1 << rng.randint(0, [5, 20, 30][level])
    else:
        n = rng.randint(1, 1 << [5, 20, 30][level])
    answer = "YES" if n > 0 and n & (n - 1) == 0 else "NO"
    return f"{n}\n", f"{answer}\n"


def gen_reverse_bits(level, rng):
    n = rng.randint(0, [255, 10 ** 6, 10 ** 9][level])
    result = 0
    value = n
    for _ in range(32):
        result = (result << 1) | (value & 1)
        value >>= 1
    return f"{n}\n", f"{result}\n"


def gen_permutations_with_dup(level, rng):
    n = [8, 10, 12][level]
    text = "".join(rng.choice("abc") for _ in range(n))
    total = math.factorial(n)
    for count in Counter(text).values():
        total //= math.factorial(count)
    return f"{text}\n", f"{total}\n"


def gen_longest_palindrome(level, rng):
    n = [8, 30, 80][level]
    text = "".join(rng.choice("ab") for _ in range(n))
    best = 0
    for i in range(n):
        for j in range(i, n):
            piece = text[i:j + 1]
            if piece == piece[::-1]:
                best = max(best, j - i + 1)
    return f"{text}\n", f"{best}\n"


def gen_stock_profit(level, rng):
    n = [5, 30, 100][level]
    prices = [rng.randint(1, 100) for _ in range(n)]
    low = prices[0]
    best = 0
    for price in prices[1:]:
        best = max(best, price - low)
        low = min(low, price)
    return f"{n}\n{arr_text(prices)}\n", f"{best}\n"


def gen_max_product(level, rng):
    n = [5, 30, 100][level]
    values = [rng.choice([-1, 1]) * rng.randint(1, 10) for _ in range(n)]
    current_max = current_min = best = values[0]
    for value in values[1:]:
        candidates = (value, current_max * value, current_min * value)
        current_max, current_min = max(candidates), min(candidates)
        best = max(best, current_max)
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_combination_sum_count(level, rng):
    n = [3, 4, 5][level]
    values = sorted(rng.sample(range(1, 11), n))
    target = rng.randint(5, [10, 20, 30][level])

    def count(index, remain):
        if remain == 0:
            return 1
        if index == n:
            return 0
        total = 0
        use = 0
        while use * values[index] <= remain:
            total += count(index + 1, remain - use * values[index])
            use += 1
        return total

    return f"{n} {target}\n{arr_text(values)}\n", f"{count(0, target)}\n"


def gen_nearest_zero(level, rng):
    n = m = [5, 8, 10][level]
    grid = [[1 if rng.random() < 0.75 else 0 for _ in range(m)] for _ in range(n)]
    grid[rng.randrange(n)][rng.randrange(m)] = 0
    from collections import deque
    distance = [[-1] * m for _ in range(n)]
    queue = deque()
    for i in range(n):
        for j in range(m):
            if grid[i][j] == 0:
                distance[i][j] = 0
                queue.append((i, j))
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < m and distance[nx][ny] == -1:
                distance[nx][ny] = distance[x][y] + 1
                queue.append((nx, ny))
    text = f"{n} {m}\n{grid_text(grid)}"
    output = "\n".join(" ".join(str(value) for value in row) for row in distance) + "\n"
    return text, output


def gen_palindrome_number(level, rng):
    n = rng.randint(0, [1000, 10 ** 5, 10 ** 6][level])
    return f"{n}\n", ("YES\n" if str(n) == str(n)[::-1] else "NO\n")


def gen_digit_k_count(level, rng):
    n = [100, 10 ** 4, 10 ** 6][level]
    digit = rng.randint(0, 9)
    count = sum(str(value).count(str(digit)) for value in range(1, n + 1))
    return f"{n} {digit}\n", f"{count}\n"


def gen_triangle_type(level, rng):
    a = rng.randint(1, 20)
    b = rng.randint(1, 20)
    c = rng.randint(1, 20)
    if a + b <= c or a + c <= b or b + c <= a:
        answer = "不能构成三角形"
    elif a == b == c:
        answer = "等边三角形"
    elif a == b or b == c or a == c:
        answer = "等腰三角形"
    else:
        answer = "普通三角形"
    return f"{a} {b} {c}\n", f"{answer}\n"


def gen_three_sum(level, rng):
    values = [rng.randint(-1000, 1000) for _ in range(3)]
    return "\n".join(str(value) for value in values) + "\n", f"{sum(values)}\n"


def gen_format_decimal(level, rng):
    a = rng.randint(1, 1000)
    b = rng.randint(1, 1000)
    return f"{a} {b}\n", f"{a / b:.3f}\n"


def gen_mode(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 20) for _ in range(n)]
    counts = Counter(values)
    best = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[0][0]
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_is_sorted(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 100) for _ in range(n)]
    if rng.random() < 0.5:
        values.sort()
    answer = "YES" if all(values[i] <= values[i + 1] for i in range(n - 1)) else "NO"
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


# ---------------------------------------------------------------
# 第四批：双指针、滑窗、字符串、栈、链表、树、矩阵二分、排序、贪心、
# 模拟、枚举、数论、位运算、前缀和、背包、DP、图搜索、递归、循环、输入输出
# ---------------------------------------------------------------
def gen_two_pointer_pair(level, rng):
    n = [10, 50, 200][level]
    values = sorted(rng.randint(0, 100) for _ in range(n))
    target = rng.randint(0, 200)
    left, right = 0, n - 1
    found = False
    while left < right:
        total = values[left] + values[right]
        if total == target:
            found = True
            break
        if total < target:
            left += 1
        else:
            right -= 1
    return f"{n} {target}\n{arr_text(values)}\n", ("YES\n" if found else "NO\n")


def gen_sliding_window_sum(level, rng):
    n = [10, 50, 200][level]
    k = [3, 5, 8][level]
    values = [rng.randint(-50, 50) for _ in range(n)]
    best = max(sum(values[i:i + k]) for i in range(n - k + 1))
    return f"{n} {k}\n{arr_text(values)}\n", f"{best}\n"


def gen_move_zeros(level, rng):
    n = [10, 30, 100][level]
    values = [rng.choice([0, 0, rng.randint(1, 50)]) for _ in range(n)]
    result = [value for value in values if value != 0] + [0] * values.count(0)
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_majority_element(level, rng):
    n = [9, 51, 201][level]
    majority = rng.randint(0, 20)
    values = [majority] * (n // 2 + 1) + [rng.randint(21, 50) for _ in range(n - n // 2 - 1)]
    rng.shuffle(values)
    return f"{n}\n{arr_text(values)}\n", f"{majority}\n"


def gen_first_occurrence(level, rng):
    text = "".join(rng.choice("abcde") for _ in range([20, 60, 120][level]))
    target = rng.choice("abcde")
    return f"{text}\n{target}\n", f"{text.find(target)}\n"


def gen_remove_adjacent_dup(level, rng):
    text = "".join(rng.choice("abc") for _ in range([8, 20, 40][level]))
    stack = []
    for ch in text:
        if stack and stack[-1] == ch:
            stack.pop()
        else:
            stack.append(ch)
    answer = "".join(stack) if stack else "空"
    return f"{text}\n", f"{answer}\n"


def gen_longest_word_len(level, rng):
    count = [3, 8, 15][level]
    words = ["".join(rng.choice("abcde") for _ in range(rng.randint(1, 8))) for _ in range(count)]
    return " ".join(words) + "\n", f"{max(len(word) for word in words)}\n"


def gen_toggle_case(level, rng):
    text = "".join(rng.choice("abcdeABCDE") for _ in range([20, 60, 120][level]))
    return f"{text}\n", f"{text.swapcase()}\n"


def gen_reverse_words(level, rng):
    count = [3, 8, 15][level]
    words = ["".join(rng.choice("abcde") for _ in range(rng.randint(1, 6))) for _ in range(count)]
    return " ".join(words) + "\n", " ".join(reversed(words)) + "\n"


def gen_pattern_positions(level, rng):
    n = [20, 60, 120][level]
    text = "".join(rng.choice("ab") for _ in range(n))
    length = rng.randint(2, 3)
    pattern = "".join(rng.choice("ab") for _ in range(length))
    positions = []
    start = 0
    while True:
        index = text.find(pattern, start)
        if index == -1:
            break
        positions.append(index)
        start = index + 1
    answer = " ".join(map(str, positions)) if positions else "-1"
    return f"{text}\n{pattern}\n", answer + "\n"


def gen_first_duplicate(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, n // 2) for _ in range(n)]
    seen = set()
    answer = -1
    for value in values:
        if value in seen:
            answer = value
            break
        seen.add(value)
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_intersection_size(level, rng):
    n = [5, 20, 50][level]
    m = [5, 20, 50][level]
    first = [rng.randint(0, 20) for _ in range(n)]
    second = [rng.randint(0, 20) for _ in range(m)]
    return (f"{n} {m}\n{arr_text(first)}\n{arr_text(second)}\n",
            f"{len(set(first) & set(second))}\n")


def gen_stack_sequence(level, rng):
    n = [5, 20, 50][level]
    stack = []
    pushed = 1
    output = []
    while len(output) < n:
        if pushed <= n and (not stack or rng.random() < 0.55):
            stack.append(pushed)
            pushed += 1
        else:
            output.append(stack.pop())
    if rng.random() < 0.4 and n > 2:
        i, j = rng.sample(range(n), 2)
        output[i], output[j] = output[j], output[i]

    def valid(sequence):
        stack = []
        next_push = 1
        for value in sequence:
            while next_push <= n and (not stack or stack[-1] != value):
                stack.append(next_push)
                next_push += 1
            if not stack or stack[-1] != value:
                return False
            stack.pop()
        return True

    return f"{n}\n{arr_text(output)}\n", ("YES\n" if valid(output) else "NO\n")


def gen_longest_valid_brackets(level, rng):
    n = [10, 30, 60][level]
    text = "".join(rng.choice("()") for _ in range(n))
    best = 0
    stack = [-1]
    for i, ch in enumerate(text):
        if ch == "(":
            stack.append(i)
        else:
            stack.pop()
            if not stack:
                stack.append(i)
            else:
                best = max(best, i - stack[-1])
    return f"{text}\n", f"{best}\n"


def gen_partition_list(level, rng):
    n = [6, 20, 50][level]
    pivot = rng.randint(0, 50)
    values = [rng.randint(0, 50) for _ in range(n)]
    result = [v for v in values if v < pivot] + [v for v in values if v >= pivot]
    return f"{n} {pivot}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_odd_even_list(level, rng):
    n = [6, 20, 50][level]
    values = [rng.randint(0, 100) for _ in range(n)]
    result = values[::2] + values[1::2]
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_rotate_list(level, rng):
    n = [6, 20, 50][level]
    k = rng.randint(1, n)
    values = [rng.randint(0, 100) for _ in range(n)]
    shift = k % n
    result = values[-shift:] + values[:-shift] if shift else values
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_palindrome_list(level, rng):
    n = [6, 20, 50][level]
    half = [rng.randint(0, 20) for _ in range(n // 2)]
    values = half + ([rng.randint(0, 20)] if n % 2 else []) + half[::-1]
    if rng.random() < 0.4:
        values[rng.randrange(n)] = rng.randint(0, 20)
    answer = "YES" if values == values[::-1] else "NO"
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_search_value(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    target = rng.choice(values + [rng.randint(1, 100)])
    return f"{n} {target}\n{arr_text(values)}\n", ("YES\n" if target in values else "NO\n")


def gen_leaf_sum(level, rng):
    n = [7, 15, 31][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    first_leaf = n // 2
    return f"{n}\n{arr_text(values)}\n", f"{sum(values[first_leaf:])}\n"


def gen_search_2d(level, rng):
    n, m = [(3, 4), (5, 6), (8, 8)][level]
    ordered = sorted(rng.sample(range(0, n * m * 5), n * m))
    grid = [ordered[i * m:(i + 1) * m] for i in range(n)]
    target = rng.choice(ordered + [rng.randint(0, n * m * 5)])
    found = target in ordered
    text = f"{n} {m} {target}\n" + "\n".join(arr_text(row) for row in grid) + "\n"
    return text, ("YES\n" if found else "NO\n")


def gen_first_bad(level, rng):
    n = [10, 50, 200][level]
    first = rng.randint(0, n)
    array = [0] * first + [1] * (n - first)
    answer = first if first < n else -1
    return f"{n}\n{arr_text(array)}\n", f"{answer}\n"


def gen_inversion_count(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 50) for _ in range(n)]
    count = sum(1 for i in range(n) for j in range(i + 1, n) if values[i] > values[j])
    return f"{n}\n{arr_text(values)}\n", f"{count}\n"


def gen_sort_even_odd(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 100) for _ in range(n)]
    result = sorted(v for v in values if v % 2 == 1) + sorted(v for v in values if v % 2 == 0)
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_gas_station(level, rng):
    n = [5, 20, 50][level]
    gas = [rng.randint(0, 10) for _ in range(n)]
    cost = [rng.randint(0, 10) for _ in range(n)]
    total = 0
    current = 0
    start = 0
    for i in range(n):
        total += gas[i] - cost[i]
        current += gas[i] - cost[i]
        if current < 0:
            start = i + 1
            current = 0
    answer = start if total >= 0 and start < n else -1
    return f"{n}\n{arr_text(gas)}\n{arr_text(cost)}\n", f"{answer}\n"


def gen_max_tasks(level, rng):
    n = [5, 20, 50][level]
    tasks = []
    for _ in range(n):
        duration = rng.randint(1, 10)
        deadline = rng.randint(1, 40)
        tasks.append((duration, deadline))
    ordered = sorted(tasks, key=lambda item: item[1])
    time = 0
    count = 0
    for duration, deadline in ordered:
        if time + duration <= deadline:
            time += duration
            count += 1
    text = f"{n}\n" + "\n".join(f"{d} {dl}" for d, dl in tasks) + "\n"
    return text, f"{count}\n"


def gen_minesweeper(level, rng):
    n = m = [3, 5, 8][level]
    grid = [[1 if rng.random() < 0.2 else 0 for _ in range(m)] for _ in range(n)]
    rows = []
    for i in range(n):
        row = []
        for j in range(m):
            if grid[i][j] == 1:
                row.append("9")
                continue
            count = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < m and grid[ni][nj] == 1:
                        count += 1
            row.append(str(count))
        rows.append(" ".join(row))
    text = f"{n} {m}\n{grid_text(grid)}"
    return text, "\n".join(rows) + "\n"


def gen_robot_move(level, rng):
    length = [6, 15, 30][level]
    moves = "".join(rng.choice("UDLR") for _ in range(length))
    x = y = 0
    for move in moves:
        if move == "U":
            y += 1
        elif move == "D":
            y -= 1
        elif move == "L":
            x -= 1
        else:
            x += 1
    return f"{moves}\n", f"{x} {y}\n"


def gen_perfect_count(level, rng):
    limit = [100, 1000, 10 ** 5][level]
    divisor_sum = [0] * (limit + 1)
    for divisor in range(1, limit // 2 + 1):
        for multiple in range(divisor * 2, limit + 1, divisor):
            divisor_sum[multiple] += divisor
    count = sum(1 for value in range(2, limit + 1) if divisor_sum[value] == value)
    return f"{limit}\n", f"{count}\n"


def gen_prime_factor_count(level, rng):
    n = rng.randint(2, [100, 10 ** 5, 10 ** 9][level])
    value = n
    count = 0
    divisor = 2
    while divisor * divisor <= value:
        while value % divisor == 0:
            count += 1
            value //= divisor
        divisor += 1
    if value > 1:
        count += 1
    return f"{n}\n", f"{count}\n"


def gen_digital_root(level, rng):
    n = rng.randint(0, [1000, 10 ** 6, 10 ** 12][level])
    answer = 0 if n == 0 else (n - 1) % 9 + 1
    return f"{n}\n", f"{answer}\n"


def gen_is_perfect_square(level, rng):
    if rng.random() < 0.5:
        n = rng.randint(0, [100, 10 ** 4, 10 ** 9][level]) ** 2
    else:
        n = rng.randint(0, [100, 10 ** 4, 10 ** 9][level])
    root = math.isqrt(n)
    answer = "YES" if root * root == n else "NO"
    return f"{n}\n", f"{answer}\n"


def gen_single_number_three(level, rng):
    pairs = [3, 20, 60][level]
    unique = rng.randint(1, 1000)
    values = [unique]
    for _ in range(pairs):
        value = rng.randint(1, 1000)
        while value == unique:
            value = rng.randint(1, 1000)
        values.extend([value, value, value])
    rng.shuffle(values)
    return f"{len(values)}\n{arr_text(values)}\n", f"{unique}\n"


def gen_gray_code(level, rng):
    n = rng.randint(0, [10, 1000, 10 ** 6][level])
    return f"{n}\n", f"{n ^ (n >> 1)}\n"


def gen_equilibrium(level, rng):
    n = [7, 20, 50][level]
    pivot = rng.randint(1, n - 2)
    left = [rng.randint(0, 50) for _ in range(pivot)]
    values = left + [rng.randint(0, 50)] + left[::-1]
    if rng.random() < 0.4:
        values[-1] += 1
    total = sum(values)
    left_sum = 0
    answer = -1
    for i, value in enumerate(values):
        if left_sum == total - left_sum - value:
            answer = i
            break
        left_sum += value
    return f"{len(values)}\n{arr_text(values)}\n", f"{answer}\n"


def gen_subset_sum_exists(level, rng):
    n = [8, 15, 20][level]
    values = [rng.randint(1, 30) for _ in range(n)]
    target = rng.randint(0, 100)
    possible = [False] * (target + 1)
    possible[0] = True
    for value in values:
        for total in range(target, value - 1, -1):
            if possible[total - value]:
                possible[total] = True
    return f"{n} {target}\n{arr_text(values)}\n", ("YES\n" if possible[target] else "NO\n")


def gen_min_coins_any(level, rng):
    n = [3, 5, 7][level]
    values = sorted(rng.sample(range(1, 20), n))
    amount = rng.randint(1, [50, 200, 500][level])
    dp = [10 ** 9] * (amount + 1)
    dp[0] = 0
    for value in values:
        for total in range(value, amount + 1):
            dp[total] = min(dp[total], dp[total - value] + 1)
    answer = -1 if dp[amount] >= 10 ** 9 else dp[amount]
    return f"{n} {amount}\n{arr_text(values)}\n", f"{answer}\n"


def gen_rob_circle(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(1, 100) for _ in range(n)]

    def rob(line):
        prev = current = 0
        for value in line:
            prev, current = current, max(current, prev + value)
        return current

    answer = values[0] if n == 1 else max(rob(values[1:]), rob(values[:-1]))
    return f"{n}\n{arr_text(values)}\n", f"{answer}\n"


def gen_decode_ways(level, rng):
    n = [5, 15, 30][level]
    text = "".join(rng.choice("123456789") for _ in range(n))
    dp = [0] * (n + 1)
    dp[0] = 1
    dp[1] = 1
    for i in range(2, n + 1):
        dp[i] = dp[i - 1]
        two = int(text[i - 2:i])
        if 10 <= two <= 26:
            dp[i] += dp[i - 2]
    return f"{text}\n", f"{dp[n]}\n"


def gen_longest_inc_subarray(level, rng):
    n = [10, 50, 100][level]
    values = [rng.randint(0, 50) for _ in range(n)]
    best = current = 1
    for i in range(1, n):
        current = current + 1 if values[i] > values[i - 1] else 1
        best = max(best, current)
    return f"{n}\n{arr_text(values)}\n", f"{best}\n"


def gen_graph_components(level, rng):
    n = [5, 10, 20][level]
    m = [4, 12, 30][level]
    edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(m)]
    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for u, v in edges:
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
    components = len({find(i) for i in range(n)})
    text = f"{n} {m}\n" + "\n".join(f"{u} {v}" for u, v in edges) + "\n"
    return text, f"{components}\n"


def gen_graph_shortest(level, rng):
    n = [5, 10, 20][level]
    m = [6, 15, 35][level]
    edges = []
    for i in range(1, n):
        edges.append((rng.randrange(i), i))
    for _ in range(m):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.append((u, v))
    start, target = rng.randrange(n), rng.randrange(n)
    from collections import deque
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    distance = [-1] * n
    distance[start] = 0
    queue = deque([start])
    while queue:
        node = queue.popleft()
        for neighbor in graph[node]:
            if distance[neighbor] == -1:
                distance[neighbor] = distance[node] + 1
                queue.append(neighbor)
    text = f"{n} {len(edges)} {start} {target}\n" + "\n".join(f"{u} {v}" for u, v in edges) + "\n"
    return text, f"{distance[target]}\n"


def gen_recursive_bsearch(level, rng):
    n = [10, 50, 200][level]
    values = sorted(rng.sample(range(0, n * 5), n))
    target = rng.choice(values + [rng.randint(0, n * 5)])
    try:
        index = values.index(target)
    except ValueError:
        index = -1
    return f"{n} {target}\n{arr_text(values)}\n", f"{index}\n"


def gen_count_primes(level, rng):
    n = [100, 10 ** 4, 10 ** 6][level]
    sieve = [True] * (n + 1)
    sieve[0] = sieve[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = [False] * ((n - i * i) // i + 1)
    return f"{n}\n", f"{sum(sieve)}\n"


def gen_sum_until_zero(level, rng):
    count = [5, 12, 25][level]
    values = [rng.randint(-100, 100) for _ in range(count)]
    text = "\n".join(map(str, values)) + "\n0\n"
    return text, f"{sum(values)}\n"


# ---------------------------------------------------------------
# 第五批：日期、进制、位运算、数论、递推、回溯、图、矩阵、字符串、模拟
# ---------------------------------------------------------------
ROMAN_TABLE = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]


def gen_date_diff(level, rng):
    year = [2024, 2023, 2000][level]
    start = date(year, rng.randint(1, 12), rng.randint(1, 28))
    end = start + timedelta(days=rng.randint(0, [60, 200, 400][level]))
    return (f"{start.year} {start.month} {start.day}\n{end.year} {end.month} {end.day}\n",
            f"{(end - start).days}\n")


def gen_weekday(level, rng):
    current = date(rng.randint(1990, 2050), rng.randint(1, 12), rng.randint(1, 28))
    names = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    return f"{current.year} {current.month} {current.day}\n", f"{names[current.weekday()]}\n"


def gen_base_to_dec(level, rng):
    base = rng.choice([2, 8, 16])
    value = rng.randint(0, [255, 10 ** 5, 10 ** 9][level])
    text = format(value, "b") if base == 2 else format(value, "o") if base == 8 else format(value, "X")
    return f"{base}\n{text}\n", f"{value}\n"


def gen_dec_to_base(level, rng):
    base = rng.choice([2, 8, 16])
    value = rng.randint(0, [255, 10 ** 5, 10 ** 9][level])
    text = format(value, "b") if base == 2 else format(value, "o") if base == 8 else format(value, "X")
    return f"{value} {base}\n", f"{text}\n"


def gen_hamming_distance(level, rng):
    a = rng.randint(0, [255, 10 ** 6, 10 ** 9][level])
    b = rng.randint(0, [255, 10 ** 6, 10 ** 9][level])
    return f"{a} {b}\n", f"{(a ^ b).bit_count()}\n"


def gen_gcd_array(level, rng):
    n = [3, 10, 20][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    result = values[0]
    for value in values[1:]:
        result = math.gcd(result, value)
    return f"{n}\n{arr_text(values)}\n", f"{result}\n"


def gen_lcm_array(level, rng):
    n = [3, 6, 10][level]
    values = [rng.randint(1, 20) for _ in range(n)]
    result = 1
    for value in values:
        result = result * value // math.gcd(result, value)
    return f"{n}\n{arr_text(values)}\n", f"{result}\n"


def gen_pascal_triangle(level, rng):
    n = [3, 6, 10][level]
    rows = []
    for i in range(n):
        rows.append([math.comb(i, j) for j in range(i + 1)])
    return f"{n}\n", "\n".join(arr_text(row) for row in rows) + "\n"


def gen_subset_enum(level, rng):
    n = [3, 4, 5][level]
    values = sorted(rng.sample(range(1, 30), n))
    lines = []
    for mask in range(1 << n):
        chosen = [str(values[i]) for i in range(n) if mask >> i & 1]
        lines.append(" ".join(chosen) if chosen else "空")
    return f"{n}\n{arr_text(values)}\n", "\n".join(lines) + "\n"


def gen_word_search(level, rng):
    n = m = [4, 5, 6][level]
    grid = [[rng.choice("abc") for _ in range(m)] for _ in range(n)]
    path = [(rng.randrange(n), rng.randrange(m))]
    word = grid[path[0][0]][path[0][1]]
    for _ in range(2):
        x, y = path[-1]
        options = [(x + dx, y + dy) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                   if 0 <= x + dx < n and 0 <= y + dy < m and (x + dx, y + dy) not in path]
        if not options:
            break
        nxt = rng.choice(options)
        path.append(nxt)
        word += grid[nxt[0]][nxt[1]]
    if rng.random() < 0.5:
        word = "".join(rng.choice("abc") for _ in range(3))

    def exists():
        for i in range(n):
            for j in range(m):
                if grid[i][j] != word[0]:
                    continue
                stack = [((i, j), 1, {(i, j)})]
                while stack:
                    (x, y), index, used = stack.pop()
                    if index == len(word):
                        return True
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if (0 <= nx < n and 0 <= ny < m and (nx, ny) not in used
                                and grid[nx][ny] == word[index]):
                            stack.append(((nx, ny), index + 1, used | {(nx, ny)}))
        return False

    return f"{n} {m}\n{grid_text(grid)}{word}\n", ("YES\n" if exists() else "NO\n")


def gen_bipartite(level, rng):
    n = [4, 8, 12][level]
    m = [4, 10, 18][level]
    edges = [(rng.randrange(n), rng.randrange(n)) for _ in range(m)]
    graph = [[] for _ in range(n)]
    for u, v in edges:
        graph[u].append(v)
        graph[v].append(u)
    color = [-1] * n
    ok = True
    from collections import deque
    for start in range(n):
        if color[start] != -1:
            continue
        color[start] = 0
        queue = deque([start])
        while queue:
            node = queue.popleft()
            for neighbor in graph[node]:
                if color[neighbor] == -1:
                    color[neighbor] = color[node] ^ 1
                    queue.append(neighbor)
                elif color[neighbor] == color[node]:
                    ok = False
                    break
            if not ok:
                break
        if not ok:
            break
    text = f"{n} {m}\n" + "\n".join(f"{u} {v}" for u, v in edges) + "\n"
    return text, ("YES\n" if ok else "NO\n")


def gen_topo_check(level, rng):
    n = [5, 10, 15][level]
    m = [4, 10, 18][level]
    edges = []
    for _ in range(m):
        u = rng.randrange(n - 1)
        v = rng.randint(u + 1, n - 1)
        edges.append((u, v))
    permutation = list(range(n))
    if rng.random() < 0.5:
        rng.shuffle(permutation)
    position = {value: i for i, value in enumerate(permutation)}
    ok = all(position[u] < position[v] for u, v in edges)
    text = (f"{n} {m}\n" + "\n".join(f"{u} {v}" for u, v in edges) + "\n"
            + arr_text(permutation) + "\n")
    return text, ("YES\n" if ok else "NO\n")


def gen_matrix_add(level, rng):
    n, m = [(2, 3), (3, 4), (5, 6)][level]
    first = [[rng.randint(0, 50) for _ in range(m)] for _ in range(n)]
    second = [[rng.randint(0, 50) for _ in range(m)] for _ in range(n)]
    result = [[first[i][j] + second[i][j] for j in range(m)] for i in range(n)]
    text = f"{n} {m}\n" + "\n".join(arr_text(row) for row in first) + "\n" + \
           "\n".join(arr_text(row) for row in second) + "\n"
    return text, "\n".join(arr_text(row) for row in result) + "\n"


def gen_matrix_mul(level, rng):
    n, m, p = [(2, 3, 2), (3, 4, 3), (4, 5, 4)][level]
    first = [[rng.randint(0, 20) for _ in range(m)] for _ in range(n)]
    second = [[rng.randint(0, 20) for _ in range(p)] for _ in range(m)]
    result = [[sum(first[i][k] * second[k][j] for k in range(m)) for j in range(p)]
              for i in range(n)]
    text = f"{n} {m} {p}\n" + "\n".join(arr_text(row) for row in first) + "\n" + \
           "\n".join(arr_text(row) for row in second) + "\n"
    return text, "\n".join(arr_text(row) for row in result) + "\n"


def gen_color_sort(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 2) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", arr_text(sorted(values)) + "\n"


def gen_frequency_sort(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(0, 10) for _ in range(n)]
    counts = Counter(values)
    ordered = sorted(values, key=lambda value: (-counts[value], value))
    return f"{n}\n{arr_text(values)}\n", arr_text(ordered) + "\n"


def gen_longest_common_substring(level, rng):
    n = [8, 30, 60][level]
    first = "".join(rng.choice("ab") for _ in range(n))
    second = "".join(rng.choice("ab") for _ in range(n))
    best = 0
    for i in range(len(first)):
        for j in range(len(second)):
            length = 0
            while (i + length < len(first) and j + length < len(second)
                   and first[i + length] == second[j + length]):
                length += 1
            best = max(best, length)
    return f"{first}\n{second}\n", f"{best}\n"


def gen_max_square(level, rng):
    n = m = [4, 6, 10][level]
    grid = [[1 if rng.random() < 0.65 else 0 for _ in range(m)] for _ in range(n)]
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    best = 0
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if grid[i - 1][j - 1] == 1:
                dp[i][j] = min(dp[i - 1][j], dp[i][j - 1], dp[i - 1][j - 1]) + 1
                best = max(best, dp[i][j])
    return f"{n} {m}\n{grid_text(grid)}", f"{best}\n"


def gen_min_window_min(level, rng):
    n = [10, 30, 60][level]
    k = [3, 4, 6][level]
    values = [rng.randint(-50, 50) for _ in range(n)]
    windows = [min(values[i:i + k]) for i in range(n - k + 1)]
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(windows) + "\n"


def gen_add_strings(level, rng):
    length = [10, 25, 45][level]
    first = str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(length - 1))
    second = str(rng.randint(1, 9)) + "".join(rng.choice("0123456789") for _ in range(length - 1))
    total = int(first) + int(second)
    return f"{first}\n{second}\n", f"{total}\n"


def int_to_roman_value(value):
    result = []
    for number, symbol in ROMAN_TABLE:
        while value >= number:
            result.append(symbol)
            value -= number
    return "".join(result)


def gen_roman_to_int(level, rng):
    value = rng.randint(1, [50, 1000, 3999][level])
    Roman = int_to_roman_value(value)
    mapping = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}
    total = 0
    for i, ch in enumerate(Roman):
        if i + 1 < len(Roman) and mapping[ch] < mapping[Roman[i + 1]]:
            total -= mapping[ch]
        else:
            total += mapping[ch]
    return f"{Roman}\n", f"{total}\n"


def gen_int_to_roman(level, rng):
    value = rng.randint(1, [50, 1000, 3999][level])
    return f"{value}\n", f"{int_to_roman_value(value)}\n"


def gen_game_of_life(level, rng):
    n = m = [4, 6, 8][level]
    grid = [[1 if rng.random() < 0.4 else 0 for _ in range(m)] for _ in range(n)]
    result = [[0] * m for _ in range(n)]
    for i in range(n):
        for j in range(m):
            neighbors = 0
            for di in (-1, 0, 1):
                for dj in (-1, 0, 1):
                    if di == 0 and dj == 0:
                        continue
                    ni, nj = i + di, j + dj
                    if 0 <= ni < n and 0 <= nj < m:
                        neighbors += grid[ni][nj]
            if grid[i][j] == 1:
                result[i][j] = 1 if neighbors in (2, 3) else 0
            else:
                result[i][j] = 1 if neighbors == 3 else 0
    return f"{n} {m}\n{grid_text(grid)}", grid_text(result)


def gen_narcissistic_count(level, rng):
    digits = [1, 3, 4][level]
    low = 1 if digits == 1 else 10 ** (digits - 1)
    high = 10 ** digits - 1
    count = 0
    for value in range(low, high + 1):
        if sum(int(ch) ** digits for ch in str(value)) == value:
            count += 1
    return f"{digits}\n", f"{count}\n"


def gen_rotate_left(level, rng):
    n = [10, 30, 60][level]
    k = rng.randint(1, n)
    values = [rng.randint(0, 100) for _ in range(n)]
    shift = k % n
    result = values[shift:] + values[:shift]
    return f"{n} {k}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_next_permutation(level, rng):
    n = [4, 6, 8][level]
    values = list(range(1, n + 1))
    rng.shuffle(values)
    result = values[:]
    i = n - 2
    while i >= 0 and result[i] >= result[i + 1]:
        i -= 1
    if i < 0:
        result = sorted(values)
    else:
        j = n - 1
        while result[j] <= result[i]:
            j -= 1
        result[i], result[j] = result[j], result[i]
        result[i + 1:] = reversed(result[i + 1:])
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_climb_three(level, rng):
    n = [10, 20, 30][level]
    dp = [1] + [0] * n
    for step in range(1, n + 1):
        dp[step] = sum(dp[step - k] for k in (1, 2, 3) if step >= k)
    return f"{n}\n", f"{dp[n]}\n"


def gen_max_subarray_info(level, rng):
    n = [10, 30, 100][level]
    values = [rng.randint(-20, 20) for _ in range(n)]
    best = values[0]
    best_start = 0
    current = 0
    start = 0
    for i, value in enumerate(values):
        if current <= 0:
            current = value
            start = i
        else:
            current += value
        if current > best:
            best = current
            best_start = start
    return f"{n}\n{arr_text(values)}\n", f"{best} {best_start}\n"


def gen_valid_bst(level, rng):
    n = [7, 15, 31][level]
    ordered = sorted(rng.sample(range(1, 300), n))
    positions = []

    def walk(index):
        if index > n:
            return
        walk(index * 2)
        positions.append(index - 1)
        walk(index * 2 + 1)

    walk(1)
    tree = [0] * n
    for position, value in zip(positions, ordered):
        tree[position] = value
    if rng.random() < 0.45 and n > 2:
        i, j = rng.sample(range(n), 2)
        tree[i], tree[j] = tree[j], tree[i]
    inorder = [tree[position] for position in positions]
    ok = all(inorder[i] < inorder[i + 1] for i in range(n - 1))
    return f"{n}\n{arr_text(tree)}\n", ("YES\n" if ok else "NO\n")


def gen_merge_intervals(level, rng):
    n = [5, 15, 30][level]
    intervals = []
    for _ in range(n):
        left = rng.randint(0, 50)
        right = left + rng.randint(1, 10)
        intervals.append((left, right))
    ordered = sorted(intervals)
    merged = []
    for left, right in ordered:
        if merged and left <= merged[-1][1]:
            merged[-1] = (merged[-1][0], max(merged[-1][1], right))
        else:
            merged.append((left, right))
    text = f"{n}\n" + "\n".join(f"{l} {r}" for l, r in intervals) + "\n"
    output = f"{len(merged)}\n" + "\n".join(f"{l} {r}" for l, r in merged) + "\n"
    return text, output


# ---------------------------------------------------------------
# 第六批：基础题补充
# ---------------------------------------------------------------
def gen_num_triangle(level, rng):
    limit = [3, 5, 8][level]
    n = rng.randint(2, limit)
    lines = [" ".join(str(v) for v in range(1, i + 1)) for i in range(1, n + 1)]
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_hourglass(level, rng):
    limit = [2, 3, 4][level]
    h = rng.randint(1, limit)
    lines = []
    for i in range(h, 0, -1):
        lines.append(" " * (h - i) + "*" * (2 * i - 1))
    for i in range(2, h + 1):
        lines.append(" " * (h - i) + "*" * (2 * i - 1))
    return f"{h}\n", "\n".join(lines) + "\n"


def gen_parallelogram(level, rng):
    low, high = [(2, 3), (2, 5), (3, 6)][level]
    n = rng.randint(low, high)
    lines = [" " * (n - i) + "*" * n for i in range(1, n + 1)]
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_checkerboard(level, rng):
    low, high = [(2, 4), (3, 6), (4, 8)][level]
    n = rng.randint(low, high)
    lines = ["".join("*" if (i + j) % 2 == 0 else "." for j in range(n)) for i in range(n)]
    return f"{n}\n", "\n".join(lines) + "\n"


def gen_derangement(level, rng):
    limit = [5, 8, 10][level]
    n = rng.randint(1, limit)
    if n == 1:
        value = 0
    else:
        d0, d1 = 0, 1
        for k in range(3, n + 1):
            d0, d1 = d1, (k - 1) * (d0 + d1)
        value = d1
    return f"{n}\n", f"{value}\n"


def gen_tile_ways(level, rng):
    limit = [10, 20, 30][level]
    n = rng.randint(1, limit)
    if n == 1:
        value = 1
    else:
        a, b = 1, 2
        for _ in range(3, n + 1):
            a, b = b, a + b
        value = b
    return f"{n}\n", f"{value}\n"


def gen_step_ways_mod(level, rng):
    limit = [20, 50, 90][level]
    n = rng.randint(1, limit)
    if n == 1:
        value = 1
    else:
        a, b = 1, 2
        for _ in range(3, n + 1):
            a, b = b, (a + b) % 1000000007
        value = b
    return f"{n}\n", f"{value}\n"


def gen_hanoi_steps(level, rng):
    limit = [1, 2, 3][level]
    n = rng.randint(1, limit)
    moves = []

    def move(k, src, mid, dst):
        if k == 0:
            return
        move(k - 1, src, dst, mid)
        moves.append(f"{src}->{dst}")
        move(k - 1, mid, src, dst)

    move(n, "A", "B", "C")
    return f"{n}\n", "\n".join(moves) + "\n"


def gen_recursive_max(level, rng):
    n = [5, 10, 20][level]
    values = [rng.randint(-50, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{max(values)}\n"


def gen_prefix_output(level, rng):
    n = [5, 10, 15][level]
    values = [rng.randint(-20, 50) for _ in range(n)]
    prefix = []
    total = 0
    for value in values:
        total += value
        prefix.append(total)
    return f"{n}\n{arr_text(values)}\n", f"{arr_text(prefix)}\n"


def gen_range_add_point_query(level, rng):
    n, m, q = [(8, 4, 4), (30, 10, 6), (100, 30, 10)][level]
    operations = []
    for _ in range(m):
        left = rng.randint(1, n)
        right = rng.randint(left, n)
        value = rng.randint(-10, 10)
        operations.append((left, right, value))
    queries = [rng.randint(1, n) for _ in range(q)]
    array = [0] * (n + 1)
    for left, right, value in operations:
        for index in range(left, right + 1):
            array[index] += value
    text = f"{n} {m}\n" + "\n".join(f"{l} {r} {v}" for l, r, v in operations)
    text += f"\n{q}\n" + "\n".join(str(index) for index in queries) + "\n"
    return text, "\n".join(str(array[index]) for index in queries) + "\n"


def gen_knapsack_min_weight(level, rng):
    n = [5, 10, 15][level]
    items = [(rng.randint(1, 20), rng.randint(1, 10)) for _ in range(n)]
    total_value = sum(value for _, value in items)
    target = rng.randint(1, total_value)
    inf = 10 ** 9
    dp = [inf] * (total_value + 1)
    dp[0] = 0
    for weight, value in items:
        for current in range(total_value, value - 1, -1):
            if dp[current - value] + weight < dp[current]:
                dp[current] = dp[current - value] + weight
    best = min(dp[target:])
    text = f"{n} {target}\n" + "\n".join(f"{w} {v}" for w, v in items) + "\n"
    return text, f"{best}\n"


def gen_unbounded_ways(level, rng):
    n = [3, 5, 8][level]
    capacity = [20, 50, 100][level]
    weights = [rng.randint(1, 10) for _ in range(n)]
    dp = [0] * (capacity + 1)
    dp[0] = 1
    for weight in weights:
        for current in range(weight, capacity + 1):
            dp[current] += dp[current - weight]
    text = f"{n} {capacity}\n{arr_text(weights)}\n"
    return text, f"{dp[capacity]}\n"


def gen_connected8(level, rng):
    n = [5, 8, 12][level]
    grid = [[1 if rng.random() < 0.45 else 0 for _ in range(n)] for _ in range(n)]
    seen = [[False] * n for _ in range(n)]
    count = 0
    for i in range(n):
        for j in range(n):
            if grid[i][j] == 1 and not seen[i][j]:
                count += 1
                stack = [(i, j)]
                seen[i][j] = True
                while stack:
                    x, y = stack.pop()
                    for dx in (-1, 0, 1):
                        for dy in (-1, 0, 1):
                            if dx == 0 and dy == 0:
                                continue
                            nx, ny = x + dx, y + dy
                            if 0 <= nx < n and 0 <= ny < n and grid[nx][ny] == 1 and not seen[nx][ny]:
                                seen[nx][ny] = True
                                stack.append((nx, ny))
    return f"{n}\n{grid_text(grid)}", f"{count}\n"


def gen_climb_paths(level, rng):
    n = [4, 5, 6][level]
    paths = []

    def dfs(remain, path):
        if remain == 0:
            paths.append(" ".join(str(step) for step in path))
            return
        for step in (1, 2):
            if step <= remain:
                dfs(remain - step, path + [step])

    dfs(n, [])
    return f"{n}\n", "\n".join(paths) + "\n"


def gen_bfs_order(level, rng):
    n = [5, 8, 12][level]
    edges = set()
    for i in range(1, n):
        parent = rng.randint(0, i - 1)
        edges.add((min(parent, i), max(parent, i)))
    target_edges = [n, n + 3, n + 6][level]
    while len(edges) < target_edges:
        a = rng.randint(0, n - 1)
        b = rng.randint(0, n - 1)
        if a != b:
            edges.add((min(a, b), max(a, b)))
    adjacency = [[] for _ in range(n)]
    for a, b in edges:
        adjacency[a].append(b)
        adjacency[b].append(a)
    for lst in adjacency:
        lst.sort()
    from collections import deque
    visited = [False] * n
    visited[0] = True
    queue = deque([0])
    order = []
    while queue:
        node = queue.popleft()
        order.append(node)
        for nxt in adjacency[node]:
            if not visited[nxt]:
                visited[nxt] = True
                queue.append(nxt)
    text = f"{n} {len(edges)}\n" + "\n".join(f"{a} {b}" for a, b in sorted(edges)) + "\n"
    return text, arr_text(order) + "\n"


def gen_shortest_path_count(level, rng):
    n, m = [(4, 4), (5, 5), (6, 6)][level]
    grid = [[0 if rng.random() < 0.75 else 1 for _ in range(m)] for _ in range(n)]
    row = col = 0
    grid[0][0] = 0
    while row != n - 1 or col != m - 1:
        if row == n - 1:
            col += 1
        elif col == m - 1:
            row += 1
        elif rng.random() < 0.5:
            row += 1
        else:
            col += 1
        grid[row][col] = 0
    from collections import deque
    distance = [[-1] * m for _ in range(n)]
    ways = [[0] * m for _ in range(n)]
    distance[0][0] = 0
    ways[0][0] = 1
    queue = deque([(0, 0)])
    while queue:
        x, y = queue.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < n and 0 <= ny < m and grid[nx][ny] == 0:
                if distance[nx][ny] == -1:
                    distance[nx][ny] = distance[x][y] + 1
                    ways[nx][ny] = ways[x][y]
                    queue.append((nx, ny))
                elif distance[nx][ny] == distance[x][y] + 1:
                    ways[nx][ny] += ways[x][y]
    return f"{n} {m}\n{grid_text(grid)}", f"{ways[n - 1][m - 1]}\n"


def gen_coprime_pairs(level, rng):
    n = [8, 15, 30][level]
    values = [rng.randint(1, 20) for _ in range(n)]
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            if math.gcd(values[i], values[j]) == 1:
                count += 1
    return f"{n}\n{arr_text(values)}\n", f"{count}\n"


def gen_triangle_triples(level, rng):
    n = [8, 15, 25][level]
    values = [rng.randint(1, 20) for _ in range(n)]
    count = 0
    for i in range(n):
        for j in range(i + 1, n):
            for k in range(j + 1, n):
                a, b, c = sorted((values[i], values[j], values[k]))
                if a + b > c:
                    count += 1
    return f"{n}\n{arr_text(values)}\n", f"{count}\n"


def gen_list_add_two(level, rng):
    len_a, len_b = [(3, 3), (8, 6), (15, 12)][level]
    a = [rng.randint(0, 9) for _ in range(len_a)]
    b = [rng.randint(0, 9) for _ in range(len_b)]
    if len_a > 1 and a[-1] == 0:
        a[-1] = rng.randint(1, 9)
    if len_b > 1 and b[-1] == 0:
        b[-1] = rng.randint(1, 9)
    result = []
    carry = 0
    for i in range(max(len_a, len_b)):
        total = (a[i] if i < len_a else 0) + (b[i] if i < len_b else 0) + carry
        result.append(total % 10)
        carry = total // 10
    if carry:
        result.append(carry)
    text = f"{len_a} {len_b}\n{arr_text(a)}\n{arr_text(b)}\n"
    return text, arr_text(result) + "\n"


def gen_list_swap_pairs(level, rng):
    n = [6, 10, 20][level]
    values = [rng.randint(1, 99) for _ in range(n)]
    result = []
    for i in range(0, n - 1, 2):
        result.extend([values[i + 1], values[i]])
    if n % 2 == 1:
        result.append(values[-1])
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_list_unique_keep(level, rng):
    n = [8, 15, 30][level]
    values = [rng.randint(1, 8) for _ in range(n)]
    seen = set()
    result = []
    for value in values:
        if value not in seen:
            seen.add(value)
            result.append(value)
    return f"{n}\n{arr_text(values)}\n", arr_text(result) + "\n"


def gen_echo_string(level, rng):
    length = [5, 20, 50][level]
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))
    return f"{text}\n", f"{text}\n"


def gen_int_and_string(level, rng):
    length = [3, 5, 8][level]
    number = rng.randint(-1000, 1000)
    word = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))
    return f"{number}\n{word}\n", f"{number} {word}\n"


def gen_capitalize_words(level, rng):
    count = [3, 6, 10][level]
    words = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(2, 5)))
             for _ in range(count)]
    result = " ".join(word[0].upper() + word[1:] for word in words)
    return f"{' '.join(words)}\n", f"{result}\n"


def gen_remove_spaces(level, rng):
    count = [3, 8, 15][level]
    words = ["".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(rng.randint(2, 4)))
             for _ in range(count)]
    return f"{' '.join(words)}\n", "".join(words) + "\n"


def gen_run_length_decode(level, rng):
    length = [9, 24, 45][level]
    original = "".join(rng.choice("abc") for _ in range(length))
    encoded = []
    i = 0
    while i < len(original):
        j = i
        while j < len(original) and original[j] == original[i]:
            j += 1
        encoded.append(f"{original[i]}{j - i}")
        i = j
    return f"{''.join(encoded)}\n", f"{original}\n"


def gen_is_subsequence(level, rng):
    length = [8, 16, 30][level]
    t = "".join(rng.choice("ab") for _ in range(length))

    def is_subsequence(s):
        pos = 0
        for ch in t:
            if pos < len(s) and s[pos] == ch:
                pos += 1
        return pos == len(s)

    if rng.random() < 0.5:
        count = rng.randint(1, length)
        positions = sorted(rng.sample(range(length), count))
        s = "".join(t[p] for p in positions)
    else:
        s = None
        for _ in range(200):
            candidate = "".join(rng.choice("ab") for _ in range(rng.randint(1, length)))
            if not is_subsequence(candidate):
                s = candidate
                break
        if s is None:
            s = "".join(rng.choice("ab") for _ in range(length + 1))
    answer = "YES\n" if is_subsequence(s) else "NO\n"
    return f"{s}\n{t}\n", answer


def gen_caesar_cipher(level, rng):
    length = [8, 20, 40][level]
    shift = rng.randint(1, 25)
    text = "".join(rng.choice("abcdefghijklmnopqrstuvwxyz") for _ in range(length))
    shifted = "".join(chr((ord(ch) - 97 + shift) % 26 + 97) for ch in text)
    return f"{shift}\n{text}\n", f"{shifted}\n"


def gen_search_range(level, rng):
    n = [10, 30, 80][level]
    values = sorted(rng.randint(1, 20) for _ in range(n))
    target = rng.choice(values)
    first = values.index(target)
    last = n - 1 - values[::-1].index(target)
    return f"{n} {target}\n{arr_text(values)}\n", f"{first} {last}\n"


def gen_tree_max_value(level, rng):
    limit = [7, 15, 31][level]
    n = rng.randint(1, limit)
    values = [rng.randint(1, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{max(values)}\n"


def gen_tree_depth_sum(level, rng):
    limit = [7, 15, 31][level]
    n = rng.randint(1, limit)
    total = 0
    for i in range(1, n + 1):
        value = i
        depth = 0
        while value > 1:
            value //= 2
            depth += 1
        total += depth
    return f"{n}\n", f"{total}\n"


def gen_array_median(level, rng):
    n = [5, 9, 15][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    ordered = sorted(values)
    return f"{n}\n{arr_text(values)}\n", f"{ordered[n // 2]}\n"


def gen_array_span(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(-50, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{max(values) - min(values)}\n"


def gen_count_negative(level, rng):
    n = [8, 20, 50][level]
    values = [rng.randint(-50, 50) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{sum(1 for v in values if v < 0)}\n"


def gen_second_min(level, rng):
    n = [3, 10, 30][level]
    values = rng.sample(range(-50, 101), n)
    ordered = sorted(values)
    return f"{n}\n{arr_text(values)}\n", f"{ordered[1]}\n"


def gen_square_sum(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(1, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{sum(v * v for v in values)}\n"


def gen_max_index(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(1, 50) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{values.index(max(values))}\n"


def gen_count_greater(level, rng):
    n = [8, 20, 50][level]
    k = rng.randint(-50, 50)
    values = [rng.randint(-50, 50) for _ in range(n)]
    return f"{n} {k}\n{arr_text(values)}\n", f"{sum(1 for v in values if v > k)}\n"


def gen_abs_sum(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(-100, 100) for _ in range(n)]
    return f"{n}\n{arr_text(values)}\n", f"{sum(abs(v) for v in values)}\n"


def gen_adjacent_diff_sum(level, rng):
    n = [5, 20, 50][level]
    values = [rng.randint(-50, 50) for _ in range(n)]
    total = sum(abs(values[i + 1] - values[i]) for i in range(n - 1))
    return f"{n}\n{arr_text(values)}\n", f"{total}\n"


def gen_odd_sum(level, rng):
    limit = [10, 100, 1000][level]
    n = rng.randint(1, limit)
    return f"{n}\n", f"{sum(range(1, n + 1, 2))}\n"


def gen_product_digits(level, rng):
    limit = [100, 10000, 10 ** 9][level]
    n = rng.randint(0, limit)
    product = 1
    for ch in str(n):
        product *= int(ch)
    return f"{n}\n", f"{product}\n"


def gen_multiples_sum(level, rng):
    limit = [20, 100, 1000][level]
    n = rng.randint(1, limit)
    total = sum(v for v in range(1, n + 1) if v % 3 == 0 or v % 5 == 0)
    return f"{n}\n", f"{total}\n"


def gen_print_1_to_n(level, rng):
    limit = [5, 10, 20][level]
    n = rng.randint(1, limit)
    return f"{n}\n", "\n".join(str(v) for v in range(1, n + 1)) + "\n"


def gen_compare_two(level, rng):
    limit = [100, 1000, 10 ** 5][level]
    a = rng.randint(-limit, limit)
    b = rng.randint(-limit, limit)
    if a > b:
        sign = ">"
    elif a < b:
        sign = "<"
    else:
        sign = "="
    return f"{a} {b}\n", f"{sign}\n"


def gen_max_of_four(level, rng):
    limit = [100, 10000, 10 ** 6][level]
    values = [rng.randint(-limit, limit) for _ in range(4)]
    return f"{arr_text(values)}\n", f"{max(values)}\n"


def gen_sign_function(level, rng):
    limit = [100, 1000, 10 ** 5][level]
    n = rng.randint(-limit, limit)
    return f"{n}\n", f"{(1 if n > 0 else 0) - (1 if n < 0 else 0)}\n"


def gen_feb_days(level, rng):
    low, high = [(1900, 2000), (1900, 2100), (1600, 2400)][level]
    year = rng.randint(low, high)
    leap = (year % 4 == 0 and year % 100 != 0) or year % 400 == 0
    return f"{year}\n", f"{29 if leap else 28}\n"


def gen_is_coprime(level, rng):
    limit = [50, 500, 10 ** 6][level]
    a = rng.randint(1, limit)
    b = rng.randint(1, limit)
    return f"{a} {b}\n", ("YES\n" if math.gcd(a, b) == 1 else "NO\n")


def gen_next_prime(level, rng):
    limit = [50, 1000, 10 ** 6][level]
    n = rng.randint(2, limit)
    candidate = n + 1
    while True:
        is_prime = True
        divisor = 2
        while divisor * divisor <= candidate:
            if candidate % divisor == 0:
                is_prime = False
                break
            divisor += 1
        if is_prime:
            break
        candidate += 1
    return f"{n}\n", f"{candidate}\n"


def gen_sum_primes_range(level, rng):
    high = [100, 1000, 10000][level]
    left = rng.randint(2, high // 2)
    right = rng.randint(left, high)
    sieve = [True] * (right + 1)
    sieve[0] = False
    if right >= 1:
        sieve[1] = False
    divisor = 2
    while divisor * divisor <= right:
        if sieve[divisor]:
            for multiple in range(divisor * divisor, right + 1, divisor):
                sieve[multiple] = False
        divisor += 1
    total = sum(i for i in range(left, right + 1) if sieve[i])
    return f"{left} {right}\n", f"{total}\n"


def gen_lowest_bit(level, rng):
    limit = [255, 10 ** 6, 10 ** 9][level]
    n = rng.randint(1, limit)
    return f"{n}\n", f"{n & -n}\n"


def gen_kth_largest(level, rng):
    n = [10, 30, 100][level]
    k = rng.randint(1, n)
    values = [rng.randint(1, 100) for _ in range(n)]
    ordered = sorted(values, reverse=True)
    return f"{n} {k}\n{arr_text(values)}\n", f"{ordered[k - 1]}\n"


# ---------------------------------------------------------------
# 题型注册表
# ---------------------------------------------------------------
FAMILIES = [
    # 程序设计入门
    ("add", "两数之和", "程序设计入门", "变量与运算", "给定两个整数 a 和 b，计算并输出它们的和。",
     "一行两个整数 a 和 b，用空格分隔。", "输出一个整数，表示 a + b 的结果。",
     ["0 ≤ a, b ≤ 100", "-1000 ≤ a, b ≤ 1000", "-10^9 ≤ a, b ≤ 10^9"], gen_add),
    ("sub", "两数之差", "程序设计入门", "变量与运算", "给定两个整数 a 和 b，计算并输出 a 减去 b 的差。",
     "一行两个整数 a 和 b，用空格分隔。", "输出一个整数，表示 a - b 的结果。",
     ["0 ≤ a, b ≤ 100", "-1000 ≤ a, b ≤ 1000", "-10^9 ≤ a, b ≤ 10^9"], gen_sub),
    ("mul", "两数之积", "程序设计入门", "变量与运算", "给定两个整数 a 和 b，计算并输出它们的乘积。",
     "一行两个整数 a 和 b，用空格分隔。", "输出一个整数，表示 a × b 的结果。",
     ["0 ≤ a, b ≤ 100", "-1000 ≤ a, b ≤ 1000", "-10^6 ≤ a, b ≤ 10^6"], gen_mul),
    ("avg", "两数平均值", "程序设计入门", "变量与运算", "给定两个整数 a 和 b，计算它们的平均值，结果保留两位小数。",
     "一行两个整数 a 和 b，用空格分隔。", "输出一个实数，表示 a 与 b 的平均值，保留两位小数。",
     ["0 ≤ a, b ≤ 100", "0 ≤ a, b ≤ 10000", "-10^6 ≤ a, b ≤ 10^6"], gen_avg),
    ("divmod", "整数除法与余数", "程序设计入门", "变量与运算", "给定两个正整数 a 和 b（b 不为 0），求 a 除以 b 的商和余数。",
     "一行两个正整数 a 和 b，用空格分隔。", "输出两个整数，依次为商和余数，用空格分隔。",
     ["0 ≤ a ≤ 100，1 ≤ b ≤ 100", "0 ≤ a ≤ 10^6，1 ≤ b ≤ 10^6", "0 ≤ a ≤ 10^9，1 ≤ b ≤ 10^9"], gen_divmod),
    ("rect", "长方形面积与周长", "程序设计入门", "变量与运算", "给定长方形的长 a 和宽 b，计算它的面积与周长。",
     "一行两个正整数 a 和 b，用空格分隔。", "输出两个整数，依次为面积和周长，用空格分隔。",
     ["1 ≤ a, b ≤ 100", "1 ≤ a, b ≤ 10^5", "1 ≤ a, b ≤ 10^9"], gen_rect),
    ("temp", "摄氏温度转华氏温度", "程序设计入门", "变量与运算", "给定摄氏温度 c（5 的倍数），转换为华氏温度。转换公式为 F = C × 9 / 5 + 32。",
     "一行一个整数 c，表示摄氏温度。", "输出一个整数，表示对应的华氏温度。",
     ["0 ≤ c ≤ 100", "0 ≤ c ≤ 1000", "0 ≤ c ≤ 10000"], gen_temp),
    ("seconds", "秒数转换时分秒", "程序设计入门", "变量与运算", "给定一个表示秒数的非负整数 t，把它转换成小时、分钟和秒。",
     "一行一个整数 t，表示总秒数。", "输出三个整数，依次为小时、分钟、秒，用空格分隔。",
     ["0 ≤ t ≤ 86400", "0 ≤ t ≤ 10^6", "0 ≤ t ≤ 10^8"], gen_seconds),
    ("swap", "交换两个整数", "程序设计入门", "变量与运算", "给定两个整数 a 和 b，交换它们的值后输出。",
     "一行两个整数 a 和 b，用空格分隔。", "输出交换后的两个整数，用空格分隔。",
     ["0 ≤ a, b ≤ 100", "-10^6 ≤ a, b ≤ 10^6", "-10^9 ≤ a, b ≤ 10^9"], gen_swap),
    ("chicken", "鸡兔同笼", "程序设计入门", "变量与运算", "笼子里有若干只鸡和兔子。已知头的总数为 h，脚的总数为 f，求鸡和兔各有多少只。数据保证有解。",
     "一行两个整数 h 和 f，用空格分隔。", "输出两个整数，依次为鸡的数量和兔的数量。",
     ["1 ≤ h ≤ 20", "1 ≤ h ≤ 200", "1 ≤ h ≤ 2000"], gen_chicken),
    ("parity", "判断奇偶", "程序设计入门", "条件分支", "给定一个非负整数 n，判断它是奇数还是偶数。",
     "一行一个整数 n。", "如果 n 是偶数输出“偶数”，否则输出“奇数”。",
     ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"], gen_parity),
    ("max3", "三个数中的最大值", "程序设计入门", "条件分支", "给定三个整数 a、b、c，输出其中的最大值。",
     "一行三个整数 a、b、c，用空格分隔。", "输出一个整数，表示三个数中的最大值。",
     ["0 ≤ a, b, c ≤ 100", "-10^5 ≤ a, b, c ≤ 10^5", "-10^9 ≤ a, b, c ≤ 10^9"], gen_max3),
    ("grade", "成绩等级", "程序设计入门", "条件分支", "给定一个 0 到 100 的整数成绩，按以下规则输出等级：90 分及以上为优秀，80 到 89 分为良好，60 到 79 分为及格，60 分以下为不及格。",
     "一行一个整数 score，表示成绩。", "输出成绩对应的等级文字。",
     ["0 ≤ score ≤ 100", "0 ≤ score ≤ 100", "0 ≤ score ≤ 100"], gen_grade),
    ("leap", "判断闰年", "程序设计入门", "条件分支", "给定一个年份，判断它是否为闰年。能被 4 整除但不能被 100 整除的年份是闰年；能被 400 整除的年份也是闰年。",
     "一行一个整数 year，表示年份。", "如果是闰年输出“闰年”，否则输出“平年”。",
     ["1900 ≤ year ≤ 2100", "1 ≤ year ≤ 9999", "1000 ≤ year ≤ 99999"], gen_leap),
    ("triangle", "三角形的周长", "程序设计入门", "条件分支", "给定三条边的长度 a、b、c，如果它们能构成三角形，输出三角形的周长；数据保证能构成三角形。",
     "一行三个正整数 a、b、c，用空格分隔。", "输出一个整数，表示三角形的周长。",
     ["1 ≤ a, b, c ≤ 20", "1 ≤ a, b, c ≤ 1000", "1 ≤ a, b, c ≤ 10^6"], gen_triangle),
    ("abs", "绝对值", "程序设计入门", "条件分支", "给定一个整数 n，输出它的绝对值。",
     "一行一个整数 n。", "输出一个整数，表示 n 的绝对值。",
     ["-100 ≤ n ≤ 100", "-10^6 ≤ n ≤ 10^6", "-10^9 ≤ n ≤ 10^9"], gen_abs),
    ("sum_n", "1 到 n 求和", "程序设计入门", "循环结构", "给定一个非负整数 n，计算 1 + 2 + … + n 的结果。",
     "一行一个整数 n。", "输出一个整数，表示从 1 到 n 的累加和。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^5", "0 ≤ n ≤ 10^9"], gen_sum_n),
    ("fact", "阶乘", "程序设计入门", "循环结构", "给定一个非负整数 n，计算 n! = 1 × 2 × … × n，规定 0! = 1。",
     "一行一个整数 n。", "输出一个整数，表示 n 的阶乘。",
     ["0 ≤ n ≤ 8", "0 ≤ n ≤ 15", "0 ≤ n ≤ 20"], gen_fact),
    ("digit_sum", "数位之和", "程序设计入门", "循环结构", "给定一个非负整数 n，求它各位数字之和。",
     "一行一个整数 n。", "输出一个整数，表示 n 的各位数字之和。",
     ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^15"], gen_digit_sum),
    ("reverse_num", "倒序输出数字", "程序设计入门", "循环结构", "给定一个正整数 n，将它倒序后输出（去掉前导零）。",
     "一行一个正整数 n。", "输出倒序后的整数。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^12"], gen_reverse_num),
    ("table_row", "乘法表第 n 行", "程序设计入门", "循环结构", "输出九九乘法表中第 n 行的结果，即 n×1 到 n×9。",
     "一行一个整数 n（1 ≤ n ≤ 9）。", "输出 9 个整数，依次为 n×1、n×2、…、n×9，用空格分隔。",
     ["1 ≤ n ≤ 9", "1 ≤ n ≤ 9", "1 ≤ n ≤ 9"], gen_table_row),
    ("even_count", "区间内偶数个数", "程序设计入门", "循环结构", "给定两个整数 left 和 right（left ≤ right），统计区间 [left, right] 内偶数的个数。",
     "一行两个整数 left 和 right，用空格分隔。", "输出一个整数，表示区间内偶数的个数。",
     ["0 ≤ left ≤ right ≤ 100", "0 ≤ left ≤ right ≤ 10^6", "0 ≤ left ≤ right ≤ 10^9"], gen_even_count),
    ("arr_sum", "数组求和", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，求所有元素之和。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出一个整数，表示数组元素之和。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_arr_sum),
    ("arr_minmax", "数组最大值与最小值", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，求最大值和最小值。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出两个整数，依次为最大值和最小值，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_arr_minmax),
    ("arr_reverse", "数组逆序输出", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，按相反顺序输出所有元素。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出逆序后的数组，元素之间用一个空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_arr_reverse),
    ("above_avg", "大于平均值的元素个数", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，统计严格大于平均值的元素个数。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出一个整数，表示严格大于平均值的元素个数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_above_avg),
    ("arr_sort", "数组升序排序", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，将它按升序排序后输出。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出排序后的数组，元素之间用一个空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_arr_sort),
    ("arr_unique", "数组去重", "程序设计入门", "数组", "给定一个长度为 n 的整数数组，按元素第一次出现的顺序输出去重后的结果。",
     "第一行一个整数 n；第二行 n 个整数，用空格分隔。", "输出去重后的数组，元素之间用一个空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_arr_unique),
    ("str_len", "字符串长度", "程序设计入门", "字符串", "给定一个只包含小写字母的字符串，输出它的长度。",
     "一行一个字符串，不含空格。", "输出一个整数，表示字符串长度。",
     ["1 ≤ 长度 ≤ 8", "1 ≤ 长度 ≤ 40", "1 ≤ 长度 ≤ 200"], gen_str_len),
    ("str_reverse", "字符串反转", "程序设计入门", "字符串", "给定一个只包含小写字母的字符串，将它反转后输出。",
     "一行一个字符串，不含空格。", "输出反转后的字符串。",
     ["1 ≤ 长度 ≤ 8", "1 ≤ 长度 ≤ 40", "1 ≤ 长度 ≤ 200"], gen_str_reverse),
    ("vowel", "统计元音字母", "程序设计入门", "字符串", "给定一个只包含小写字母的字符串，统计其中元音字母 a、e、i、o、u 的个数。",
     "一行一个字符串，不含空格。", "输出一个整数，表示元音字母的个数。",
     ["1 ≤ 长度 ≤ 10", "1 ≤ 长度 ≤ 50", "1 ≤ 长度 ≤ 200"], gen_vowel_count),
    ("palindrome", "回文串判断", "程序设计入门", "字符串", "给定一个只包含小写字母的字符串，判断它是否为回文串（正着读和倒着读相同）。",
     "一行一个字符串，不含空格。", "如果是回文串输出“是”，否则输出“否”。",
     ["1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 100"], gen_palindrome),
    ("upper", "小写转大写", "程序设计入门", "字符串", "给定一个只包含小写字母的字符串，将所有字母转换为大写后输出。",
     "一行一个字符串，不含空格。", "输出转换后的字符串。",
     ["1 ≤ 长度 ≤ 8", "1 ≤ 长度 ≤ 40", "1 ≤ 长度 ≤ 200"], gen_upper),
    ("word_count", "统计单词数量", "程序设计入门", "字符串", "给定一行由小写字母单词组成的句子，单词之间用一个空格分隔，统计单词个数。",
     "一行一个句子，单词之间用一个空格分隔。", "输出一个整数，表示单词个数。",
     ["1 ≤ 单词数 ≤ 3", "1 ≤ 单词数 ≤ 20", "1 ≤ 单词数 ≤ 100"], gen_word_count),
    ("fib", "斐波那契数列", "程序设计入门", "函数与递归", "斐波那契数列定义为 F(1)=1，F(2)=1，当 n≥3 时 F(n)=F(n-1)+F(n-2)。求第 n 项。",
     "一行一个整数 n。", "输出一个整数，表示 F(n)。",
     ["1 ≤ n ≤ 15", "1 ≤ n ≤ 30", "1 ≤ n ≤ 45"], gen_fib),
    ("gcd", "最大公约数", "程序设计入门", "函数与递归", "给定两个正整数 a 和 b，求它们的最大公约数。",
     "一行两个正整数 a 和 b，用空格分隔。", "输出一个整数，表示 a 和 b 的最大公约数。",
     ["1 ≤ a, b ≤ 100", "1 ≤ a, b ≤ 10^5", "1 ≤ a, b ≤ 10^9"], gen_gcd),
    ("hanoi", "汉诺塔移动次数", "程序设计入门", "函数与递归", "有 n 个圆盘放在柱子 A 上，要全部移动到柱子 C 上，每次只能移动一个圆盘且大盘不能放在小盘上。求最少移动次数。",
     "一行一个整数 n，表示圆盘数量。", "输出一个整数，表示最少移动次数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 20", "1 ≤ n ≤ 30"], gen_hanoi),
    ("rect_stars", "打印矩形", "程序设计入门", "打印图形", "给定行数 n 和列数 m，输出一个由星号 * 组成的 n 行 m 列矩形。",
     "一行两个整数 n 和 m，用空格分隔。", "输出 n 行，每行 m 个星号。",
     ["1 ≤ n, m ≤ 3", "1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8"], gen_rect_stars),
    ("tri_stars", "打印直角三角形", "程序设计入门", "打印图形", "给定行数 n，输出一个 n 行的直角三角形：第 1 行 1 个星号，第 2 行 2 个星号，依此类推。",
     "一行一个整数 n。", "输出 n 行，第 i 行包含 i 个星号。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 5", "1 ≤ n ≤ 8"], gen_triangle_stars),
    # 基础算法
    ("narcissistic", "水仙花数判断", "基础算法", "枚举", "给定一个三位数 n，判断它是否为水仙花数（各位数字的立方和等于它本身）。",
     "一行一个三位数 n。", "如果是水仙花数输出“是”，否则输出“不是”。",
     ["100 ≤ n ≤ 999", "100 ≤ n ≤ 999", "100 ≤ n ≤ 999"], gen_narcissistic),
    ("perfect", "完数判断", "基础算法", "枚举", "给定一个正整数 n，判断它是否为完数（所有真因子之和等于它本身）。",
     "一行一个正整数 n。", "如果是完数输出“是”，否则输出“不是”。",
     ["2 ≤ n ≤ 1000", "2 ≤ n ≤ 10000", "2 ≤ n ≤ 100000"], gen_perfect),
    ("prime", "质数判断", "基础算法", "枚举", "给定一个大于 1 的整数 n，判断它是否为质数。",
     "一行一个整数 n。", "如果是质数输出“是”，否则输出“不是”。",
     ["2 ≤ n ≤ 1000", "2 ≤ n ≤ 10^5", "2 ≤ n ≤ 10^7"], gen_prime),
    ("divisors", "约数个数", "基础算法", "枚举", "给定一个正整数 n，求它约数的个数。",
     "一行一个正整数 n。", "输出一个整数，表示 n 的约数个数。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^7"], gen_divisors),
    ("seven", "逢七过的个数", "基础算法", "模拟", "从 1 数到 n，遇到 7 的倍数或者数字中包含 7 的数就跳过。统计一共跳过了多少个数。",
     "一行一个整数 n。", "输出一个整数，表示跳过的数字个数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10000", "1 ≤ n ≤ 10^6"], gen_seven),
    ("day_of_year", "一年中的第几天", "基础算法", "模拟", "给定年、月、日，计算这一天是当年的第几天。闰年的判断规则为：能被 4 整除但不能被 100 整除，或者能被 400 整除。",
     "一行三个整数 year、month、day，用空格分隔。", "输出一个整数，表示这一天是当年的第几天。",
     ["1900 ≤ year ≤ 2100", "1900 ≤ year ≤ 3000", "1900 ≤ year ≤ 9999"], gen_day_of_year),
    ("kth", "第 k 小元素", "基础算法", "排序", "给定一个长度为 n 的整数数组和一个整数 k，求数组中第 k 小的元素（从 1 开始计数）。",
     "第一行两个整数 n 和 k；第二行 n 个整数，用空格分隔。", "输出一个整数，表示第 k 小的元素。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_kth),
    ("bsearch", "有序数组查找", "基础算法", "二分查找", "给定一个长度为 n 的升序数组和一个目标值 target，请找出 target 在数组中的下标（从 0 开始）。如果不存在，输出 -1。",
     "第一行两个整数 n 和 target；第二行 n 个升序排列的整数。", "输出目标值的下标；不存在则输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_binary_search),
    ("change", "找零钱", "基础算法", "贪心", "有面额为 100、50、20、10、5、1 的硬币，给定金额 amount，求最少需要多少枚硬币。",
     "一行一个整数 amount。", "输出一个整数，表示最少硬币数。",
     ["0 ≤ amount ≤ 100", "0 ≤ amount ≤ 10000", "0 ≤ amount ≤ 10^7"], gen_change),
    ("stairs", "爬楼梯", "基础算法", "递推", "楼梯有 n 级台阶，每次可以走 1 级或 2 级。求走到第 n 级共有多少种走法。",
     "一行一个整数 n。", "输出一个整数，表示走法总数。",
     ["1 ≤ n ≤ 20", "1 ≤ n ≤ 30", "1 ≤ n ≤ 40"], gen_stairs),
    ("range_sum", "区间和查询", "基础算法", "前缀和与差分", "给定一个长度为 n 的整数数组和 q 次查询，每次查询给出区间 [l, r]（下标从 1 开始），输出该区间的元素之和。",
     "第一行两个整数 n 和 q；第二行 n 个整数；接下来 q 行，每行两个整数 l 和 r。", "输出 q 行，每行一个整数，表示对应区间的元素之和。",
     ["1 ≤ n ≤ 50，1 ≤ q ≤ 10", "1 ≤ n ≤ 200，1 ≤ q ≤ 30", "1 ≤ n ≤ 500，1 ≤ q ≤ 50"], gen_range_sum),
    # 数据结构
    ("brackets", "括号匹配", "数据结构", "栈与队列", "给定一个只包含括号字符 ( ) [ ] { } 的字符串，判断括号是否合法匹配。",
     "一行一个括号字符串。", "如果合法输出“是”，否则输出“否”。",
     ["长度 ≤ 6", "长度 ≤ 20", "长度 ≤ 60"], gen_brackets),
    ("two_sum_idx", "两数之和的下标", "数据结构", "哈希表", "给定一个长度为 n 的整数数组和一个目标值 target，数组中恰好存在一对元素之和等于 target。输出这两个元素的下标（从 0 开始，按从小到大排列）。",
     "第一行两个整数 n 和 target；第二行 n 个整数。", "输出两个整数，表示满足条件的两个下标。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_two_sum_index),
    ("linked_reverse", "链表反转", "数据结构", "链表", "给定一个长度为 n 的整数序列，将它看作单链表后反转，输出反转后的序列。",
     "第一行一个整数 n；第二行 n 个整数。", "输出反转后的序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 200"], gen_linked_reverse),
    ("preorder", "二叉树前序遍历", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列（第 i 个结点为 i 号结点，根为 1 号），输出它的前序遍历序列。",
     "第一行一个整数 n；第二行 n 个整数，表示按层序排列的结点值。", "输出前序遍历序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_preorder),
    # 搜索算法
    ("permutation", "全排列", "搜索算法", "深度优先搜索", "给定整数 n，按字典序输出 1 到 n 的所有排列，每个排列占一行，数字之间用空格分隔。",
     "一行一个整数 n。", "输出 n! 行，每行一个排列。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 4", "1 ≤ n ≤ 6"], gen_permutation),
    ("maze", "迷宫最短路", "搜索算法", "广度优先搜索", "给定一个 n 行 m 列的迷宫，0 表示可以通行，1 表示墙壁。从左上角 (0,0) 走到右下角 (n-1,m-1)，每次可以上下左右移动一格，求最少步数。无法到达时输出 -1。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出一个整数，表示最少步数；无法到达输出 -1。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8", "1 ≤ n, m ≤ 12"], gen_maze),
    # 动态规划
    ("max_subarray", "最大子段和", "动态规划", "线性动态规划", "给定一个长度为 n 的整数数组，求连续子数组的最大和（子数组至少包含一个元素）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最大子段和。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_max_subarray),
    ("knapsack", "01 背包", "动态规划", "背包问题", "有 n 件物品和一个容量为 C 的背包，第 i 件物品的重量为 w_i、价值为 v_i，每件物品最多选一次。求背包能装下的最大总价值。",
     "第一行两个整数 n 和 C；接下来 n 行，每行两个整数 w_i 和 v_i。", "输出一个整数，表示最大总价值。",
     ["1 ≤ n ≤ 5，1 ≤ C ≤ 10", "1 ≤ n ≤ 10，1 ≤ C ≤ 50", "1 ≤ n ≤ 20，1 ≤ C ≤ 100"], gen_knapsack),
    # 数学
    ("combination", "组合数", "数学", "组合数学", "给定两个整数 n 和 k（0 ≤ k ≤ n），计算从 n 个不同元素中取出 k 个元素的组合数 C(n,k)。",
     "一行两个整数 n 和 k，用空格分隔。", "输出一个整数，表示 C(n,k)。",
     ["0 ≤ n ≤ 10", "0 ≤ n ≤ 30", "0 ≤ n ≤ 50"], gen_combination),
    ("dec_to_bin", "十进制转二进制", "数学", "进制与位运算", "给定一个非负整数 n，输出它的二进制表示（不含前导零）。",
     "一行一个整数 n。", "输出一个由 0 和 1 组成的字符串，表示 n 的二进制形式。",
     ["0 ≤ n ≤ 255", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^12"], gen_bin),
    ("popcount", "二进制中 1 的个数", "数学", "进制与位运算", "给定一个非负整数 n，统计它二进制表示中数字 1 的个数。",
     "一行一个整数 n。", "输出一个整数，表示二进制中 1 的个数。",
     ["0 ≤ n ≤ 255", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^15"], gen_popcount),
    # 字符串算法
    ("substring_count", "子串出现次数", "字符串算法", "字符串匹配", "给定一个只包含 a、b 的字符串 text 和一个模式串 pattern，统计 pattern 在 text 中出现的次数（允许重叠）。",
     "第一行一个字符串 text；第二行一个字符串 pattern。", "输出一个整数，表示出现次数。",
     ["1 ≤ 长度 ≤ 20", "1 ≤ 长度 ≤ 100", "1 ≤ 长度 ≤ 500"], gen_substring_count),
    # 二分查找
    ("lower_bound", "查找第一个不小于目标的位置", "基础算法", "二分查找", "给定一个长度为 n 的非降序数组和一个目标值 target，找出第一个大于等于 target 的元素下标（从 0 开始）。不存在时输出 -1。",
     "第一行两个整数 n 和 target；第二行 n 个非降序排列的整数。", "输出一个整数，表示第一个大于等于 target 的元素下标；不存在输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_lower_bound),
    ("upper_bound", "查找第一个大于目标的位置", "基础算法", "二分查找", "给定一个长度为 n 的非降序数组和一个目标值 target，找出第一个严格大于 target 的元素下标（从 0 开始）。不存在时输出 -1。",
     "第一行两个整数 n 和 target；第二行 n 个非降序排列的整数。", "输出一个整数，表示第一个大于 target 的元素下标；不存在输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_upper_bound),
    ("count_target", "统计目标值出现次数", "基础算法", "二分查找", "给定一个长度为 n 的非降序数组和一个目标值 target，统计 target 在数组中出现的次数。",
     "第一行两个整数 n 和 target；第二行 n 个非降序排列的整数。", "输出一个整数，表示 target 出现的次数。",
     ["1 ≤ n ≤ 20", "1 ≤ n ≤ 200", "1 ≤ n ≤ 1000"], gen_count_target),
    ("isqrt", "整数平方根", "基础算法", "二分查找", "给定一个非负整数 n，求它的整数平方根，即最大的整数 x，使得 x 的平方不超过 n。",
     "一行一个整数 n。", "输出一个整数，表示 n 的整数平方根。",
     ["0 ≤ n ≤ 10^4", "0 ≤ n ≤ 10^9", "0 ≤ n ≤ 10^18"], gen_isqrt),
    ("wood_cut", "切割木材的最大长度", "基础算法", "二分查找", "有 n 根木材，第 i 根长度为 L_i。需要切割出至少 k 段长度相同的木材（余料不计），求每段木材的最大长度。无法切出 k 段时输出 0。",
     "第一行两个整数 n 和 k；第二行 n 个正整数，表示每根木材的长度。", "输出一个整数，表示每段木材的最大长度。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_wood_cut),
    ("ship", "包裹运输的最小容量", "基础算法", "二分查找", "有 n 件包裹需要按给定顺序运输，第 i 件重量为 w_i。船每天只能运输一次，且当天装载的包裹必须连续。给定最多运输天数 d，求船的最小载重能力。",
     "第一行两个整数 n 和 d；第二行 n 个正整数，表示包裹重量。", "输出一个整数，表示船的最小载重能力。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_ship),
    ("guess", "猜数字的最少次数", "基础算法", "二分查找", "在 1 到 n 之间猜一个整数，每次猜测后会被告知偏大或偏小。采用最优策略，最少需要猜多少次才能保证猜中？",
     "一行一个整数 n（n ≥ 2）。", "输出一个整数，表示保证猜中所需的最少次数。",
     ["2 ≤ n ≤ 100", "2 ≤ n ≤ 10^6", "2 ≤ n ≤ 10^9"], gen_guess),
    # 搜索算法
    ("islands", "岛屿数量", "搜索算法", "深度优先搜索", "给定 n 行 m 列的 0/1 网格，1 表示陆地，0 表示海水。上下左右相邻的陆地属于同一个岛屿，求岛屿数量。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出一个整数，表示岛屿数量。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 10", "1 ≤ n, m ≤ 20"], gen_islands),
    ("max_island", "最大连通块面积", "搜索算法", "深度优先搜索", "给定 n 行 m 列的 0/1 网格，1 表示陆地。上下左右相邻的陆地属于同一个连通块，求最大连通块的陆地格数。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出一个整数，表示最大连通块的面积。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 10", "1 ≤ n, m ≤ 20"], gen_max_island),
    ("subset_count", "和为目标的子集数量", "搜索算法", "深度优先搜索", "给定 n 个正整数和目标值 target，求有多少个不同的下标子集，其元素之和恰好等于 target。",
     "第一行两个整数 n 和 target；第二行 n 个正整数。", "输出一个整数，表示满足条件的子集数量。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 15", "1 ≤ n ≤ 20"], gen_subset_count),
    ("rotten", "腐烂橘子的扩散时间", "搜索算法", "广度优先搜索", "给定一个网格，0 表示空格，1 表示新鲜橘子，2 表示腐烂橘子。每分钟所有腐烂橘子会让上下左右相邻的新鲜橘子腐烂。求所有橘子都腐烂所需分钟数；若存在无法腐烂的橘子输出 -1。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0、1 或 2 字符。", "输出一个整数，表示所需分钟数；无法全部腐烂输出 -1。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8", "1 ≤ n, m ≤ 12"], gen_rotten),
    ("knight", "骑士的最短步数", "搜索算法", "广度优先搜索", "在 n×n 的棋盘上，骑士从 (x1,y1) 走到 (x2,y2)，每步走日字。坐标从 0 开始。求最少步数，无法到达输出 -1。",
     "一行五个整数 n、x1、y1、x2、y2。", "输出一个整数，表示最少步数；无法到达输出 -1。",
     ["n = 8", "n = 20", "n = 50"], gen_knight),
    # 动态规划
    ("lcs", "最长公共子序列", "动态规划", "线性动态规划", "给定两个只包含小写字母 a、b 的字符串，求它们的最长公共子序列长度。",
     "第一行一个字符串；第二行一个字符串。", "输出一个整数，表示最长公共子序列长度。",
     ["长度 ≤ 8", "长度 ≤ 40", "长度 ≤ 120"], gen_lcs),
    ("edit_distance", "编辑距离", "动态规划", "线性动态规划", "给定两个字符串，每次可以插入、删除或替换一个字符。求把第一个字符串变成第二个字符串的最少操作次数。",
     "第一行一个字符串；第二行一个字符串。", "输出一个整数，表示最少操作次数。",
     ["长度 ≤ 6", "长度 ≤ 30", "长度 ≤ 80"], gen_edit_distance),
    ("lis", "最长上升子序列", "动态规划", "线性动态规划", "给定一个长度为 n 的整数数组，求最长严格上升子序列的长度。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最长严格上升子序列长度。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_lis),
    ("number_triangle", "数字三角形最大路径和", "动态规划", "线性动态规划", "给定 n 行数字三角形，从顶部出发，每次可以走到下一行相邻的位置，求到达底部的最大路径和。",
     "第一行一个整数 n；接下来 n 行，第 i 行有 i 个整数。", "输出一个整数，表示最大路径和。",
     ["1 ≤ n ≤ 4", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_number_triangle),
    ("rob", "打家劫舍", "动态规划", "线性动态规划", "有 n 间房屋排成一排，第 i 间房屋内有 a_i 元。不能同时偷相邻的两间房屋，求最多能偷到的金额。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最多能偷到的金额。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 200"], gen_rob),
    ("complete_knapsack", "完全背包", "动态规划", "背包问题", "有 n 种物品和一个容量为 C 的背包。第 i 种物品重量为 w_i、价值为 v_i，每种物品可以选任意多次。求背包能装下的最大总价值。",
     "第一行两个整数 n 和 C；接下来 n 行，每行两个整数 w_i 和 v_i。", "输出一个整数，表示最大总价值。",
     ["1 ≤ n ≤ 5，1 ≤ C ≤ 10", "1 ≤ n ≤ 10，1 ≤ C ≤ 50", "1 ≤ n ≤ 15，1 ≤ C ≤ 100"], gen_complete_knapsack),
    ("coin_change", "最少硬币兑换", "动态规划", "背包问题", "给定 n 种硬币面额（每种数量无限）和金额 amount，求凑出 amount 所需的最少硬币数。保证可以凑出。",
     "第一行两个整数 n 和 amount；第二行 n 个正整数，表示硬币面额。", "输出一个整数，表示最少硬币数。",
     ["amount ≤ 20", "amount ≤ 100", "amount ≤ 1000"], gen_coin_change),
    ("multi_knapsack", "多重背包", "动态规划", "背包问题", "有 n 种物品和一个容量为 C 的背包。第 i 种物品重量 w_i、价值 v_i、数量 c_i。求背包能装下的最大总价值。",
     "第一行两个整数 n 和 C；接下来 n 行，每行三个整数 w_i、v_i、c_i。", "输出一个整数，表示最大总价值。",
     ["1 ≤ n ≤ 5，1 ≤ C ≤ 10", "1 ≤ n ≤ 10，1 ≤ C ≤ 50", "1 ≤ n ≤ 15，1 ≤ C ≤ 100"], gen_multi_knapsack),
    # 链表
    ("middle_node", "链表的中间节点", "数据结构", "链表", "给定一个长度为 n 的整数序列（视为单链表），输出中间节点的值。若有两个中间节点，输出后一个。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示中间节点的值。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 200"], gen_middle_node),
    ("merge_lists", "合并两个有序链表", "数据结构", "链表", "给定两个非降序整数序列（视为两个有序单链表），将它们合并为一个非降序序列后输出。",
     "第一行两个整数 n 和 m；第二行 n 个整数；第三行 m 个整数。", "输出合并后的非降序序列，元素之间用空格分隔。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 20", "1 ≤ n, m ≤ 100"], gen_merge_lists),
    ("remove_node", "删除链表中的指定元素", "数据结构", "链表", "给定一个长度为 n 的整数序列（视为单链表）和一个整数 target，删除所有值等于 target 的节点后输出剩余序列。",
     "第一行两个整数 n 和 target；第二行 n 个整数。", "输出删除后的序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 30", "1 ≤ n ≤ 200"], gen_remove_node),
    ("kth_from_end", "链表的倒数第 k 个节点", "数据结构", "链表", "给定一个长度为 n 的整数序列（视为单链表）和整数 k，输出倒数第 k 个节点的值。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示倒数第 k 个节点的值。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 200"], gen_kth_from_end),
    # 二叉树
    ("inorder", "二叉树的中序遍历", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列（第 i 个结点编号为 i，根为 1 号），输出它的中序遍历序列。",
     "第一行一个整数 n；第二行 n 个整数，表示按层序排列的结点值。", "输出中序遍历序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_inorder),
    ("leaf_count", "完全二叉树的叶子节点数", "数据结构", "二叉树", "给定一棵完全二叉树的结点数 n，求叶子结点的个数。",
     "一行一个整数 n。", "输出一个整数，表示叶子结点个数。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_leaf_count),
    ("tree_height", "二叉树的高度", "数据结构", "二叉树", "给定一棵完全二叉树的结点数 n，求它的高度（根结点为第 1 层）。",
     "一行一个整数 n。", "输出一个整数，表示树的高度。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_tree_height),
    # 前缀和与差分
    ("matrix_sum", "子矩阵元素和", "基础算法", "前缀和与差分", "给定一个 n 行 m 列的整数矩阵和 q 次查询，每次查询子矩阵 (x1,y1) 到 (x2,y2) 的元素和（下标从 1 开始）。",
     "第一行三个整数 n、m、q；接下来 n 行，每行 m 个整数；接下来 q 行，每行四个整数 x1、y1、x2、y2。", "输出 q 行，每行一个整数，表示对应子矩阵的元素和。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 15", "1 ≤ n, m ≤ 30"], gen_matrix_sum),
    ("diff_array", "区间加法后的数组", "基础算法", "前缀和与差分", "给定一个长度为 n 的整数数组和 m 次操作，每次操作把区间 [l, r] 内的所有元素加上 v。输出所有操作结束后的数组。",
     "第一行两个整数 n 和 m；第二行 n 个整数；接下来 m 行，每行三个整数 l、r、v。", "输出操作后的数组，元素之间用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_diff_array),
    # 枚举
    ("chicken100", "百钱买百鸡", "基础算法", "枚举", "公鸡 5 钱一只，母鸡 3 钱一只，小鸡 1 钱三只。用 m 钱恰好买 c 只鸡（每种鸡数量可以为 0），求方案数。",
     "一行两个整数 m 和 c。", "输出一个整数，表示满足条件的方案数。",
     ["m = c = 100", "m = c = 200", "m = c = 300"], gen_chicken100),
    ("twin_primes", "孪生素数对数量", "基础算法", "枚举", "孪生素数对指两个相差 2 的素数，例如 3 和 5。求不超过 n 的孪生素数对数量。",
     "一行一个整数 n。", "输出一个整数，表示孪生素数对数量。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^6"], gen_twin_primes),
    ("pythagorean", "勾股数个数", "基础算法", "枚举", "求满足 a ≤ b < c ≤ n 且 a² + b² = c² 的正整数三元组 (a,b,c) 的个数。",
     "一行一个整数 n。", "输出一个整数，表示勾股数三元组的个数。",
     ["1 ≤ n ≤ 50", "1 ≤ n ≤ 200", "1 ≤ n ≤ 500"], gen_pythagorean),
    # 栈与队列
    ("postfix", "后缀表达式求值", "数据结构", "栈与队列", "给定一个后缀表达式，操作数为整数，运算符为 +、-、*，求表达式的值。保证表达式合法且结果在 64 位整数范围内。",
     "一行若干个用空格分隔的整数或运算符。", "输出一个整数，表示表达式的值。",
     ["至少包含 2 个操作数", "至少包含 4 个操作数", "至少包含 8 个操作数"], gen_postfix),
    ("sliding_max", "滑动窗口最大值", "数据结构", "栈与队列", "给定一个长度为 n 的整数数组和窗口大小 k，输出每个长度为 k 的连续窗口中的最大值。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出 n-k+1 个整数，表示每个窗口的最大值，用空格分隔。",
     ["1 ≤ n ≤ 20", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_sliding_max),
    # 递推
    ("pascal_row", "杨辉三角第 n 行", "基础算法", "递推", "输出杨辉三角的第 n 行（从第 1 行开始计数），第 n 行有 n 个整数。",
     "一行一个整数 n。", "输出第 n 行的所有整数，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_pascal_row),
    ("catalan", "合法括号方案数", "基础算法", "递推", "求 n 对括号能够组成的合法括号序列的方案数（即第 n 个卡特兰数）。",
     "一行一个整数 n。", "输出一个整数，表示合法方案数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 20", "1 ≤ n ≤ 30"], gen_catalan),
    ("plane", "直线分割平面", "基础算法", "递推", "n 条直线最多能把平面分成多少个区域？",
     "一行一个整数 n。", "输出一个整数，表示最多区域数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_plane),
    # 模拟
    ("spiral", "螺旋矩阵", "基础算法", "模拟", "输出一个 n 行 n 列的螺旋矩阵，数字从 1 到 n 的平方，按顺时针方向从外层向内层依次填充。",
     "一行一个整数 n。", "输出 n 行，每行 n 个整数，表示螺旋矩阵。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 5", "1 ≤ n ≤ 8"], gen_spiral),
    ("josephus", "约瑟夫环", "基础算法", "模拟", "n 个人围成一圈，从第 1 个人开始报数，报到 k 的人出圈，然后从下一个人继续从 1 报数。求最后剩下的人的编号。",
     "一行两个整数 n 和 k。", "输出一个整数，表示最后剩下的人的编号。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_josephus),
    # 函数与递归
    ("factorial_rec", "递归求阶乘", "程序设计入门", "函数与递归", "使用递归的方式计算 n 的阶乘，规定 0! = 1。",
     "一行一个非负整数 n。", "输出一个整数，表示 n 的阶乘。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 15"], gen_factorial_rec),
    ("fast_power", "快速幂", "程序设计入门", "函数与递归", "给定底数 a 和指数 b，计算 a 的 b 次方。",
     "一行两个整数 a 和 b。", "输出一个整数，表示 a^b。",
     ["2 ≤ a ≤ 9，b = 10", "2 ≤ a ≤ 9，b = 30", "2 ≤ a ≤ 9，b = 60"], gen_fast_power),
    ("recursive_sum", "递归求和", "程序设计入门", "函数与递归", "使用递归的方式计算 1 + 2 + … + n。",
     "一行一个非负整数 n。", "输出一个整数，表示求和结果。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 10000"], gen_recursive_sum),
    # 打印图形
    ("isosceles", "打印等腰三角形", "程序设计入门", "打印图形", "给定行数 n，输出一个 n 行的等腰三角形，由星号 * 组成，第 i 行有 2i-1 个星号。",
     "一行一个整数 n。", "输出 n 行，表示等腰三角形。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 5", "1 ≤ n ≤ 8"], gen_isosceles),
    ("diamond", "打印菱形", "程序设计入门", "打印图形", "给定奇数行数 n，输出一个 n 行的菱形，由星号 * 组成。",
     "一行一个奇数 n。", "输出 n 行，表示菱形。",
     ["n = 3", "n = 5", "n = 7"], gen_diamond),
    ("hollow_square", "打印空心正方形", "程序设计入门", "打印图形", "给定边长 n，输出一个 n 行 n 列的空心正方形，边框由星号 * 组成。",
     "一行一个整数 n。", "输出 n 行，表示空心正方形。",
     ["3 ≤ n ≤ 3", "3 ≤ n ≤ 5", "3 ≤ n ≤ 8"], gen_hollow_square),
    # 哈希表
    ("first_unique", "第一个只出现一次的字符", "数据结构", "哈希表", "给定一个只包含小写字母的字符串，找出第一个只出现一次的字符。如果不存在，输出「无」。",
     "一行一个字符串。", "输出一个字符或「无」。",
     ["长度 ≤ 10", "长度 ≤ 50", "长度 ≤ 100"], gen_first_unique),
    ("longest_consecutive", "最长连续序列", "数据结构", "哈希表", "给定一个整数数组，求其中最长的连续整数序列长度（元素不要求在原数组中连续）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最长连续序列长度。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_longest_consecutive),
    ("char_frequency", "出现次数最多的字符", "数据结构", "哈希表", "给定一个只包含小写字母的字符串，找出出现次数最多的字符及其次数；次数相同时输出字典序最小的字符。",
     "一行一个字符串。", "输出两个值：字符和出现次数，用空格分隔。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_char_frequency),
    # 栈与队列
    ("next_greater", "下一个更大元素", "数据结构", "栈与队列", "给定一个整数数组，对每个元素输出它右侧第一个严格大于它的元素；不存在则输出 -1。",
     "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_next_greater),
    ("daily_temps", "每日温度", "数据结构", "栈与队列", "给定每天的温度，对每天输出需要等待多少天才会出现更高的温度；之后没有更高温度则输出 0。",
     "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_daily_temps),
    # 链表
    ("cycle_check", "判断链表是否有环", "数据结构", "链表", "给定 n 个结点的值与每个结点的 next 下标（-1 表示空），头结点为 0 号。判断链表中是否存在环。",
     "第一行一个整数 n；第二行 n 个结点值；第三行 n 个 next 下标。", "输出「有环」或「无环」。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_cycle_check),
    ("remove_kth", "删除倒数第 k 个节点", "数据结构", "链表", "给定一个长度为 n 的整数序列（视为单链表）和整数 k，删除倒数第 k 个节点后输出剩余序列。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出删除后的序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_remove_kth),
    # 二叉树
    ("postorder", "二叉树的后序遍历", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列（第 i 个结点编号为 i，根为 1 号），输出它的后序遍历序列。",
     "第一行一个整数 n；第二行 n 个整数。", "输出后序遍历序列，元素之间用空格分隔。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_postorder),
    ("tree_sum", "二叉树结点值之和", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列，求所有结点值之和。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示结点值之和。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_tree_sum),
    # 二分查找
    ("peak_index", "寻找峰值下标", "基础算法", "二分查找", "给定一个先严格递增后严格递减的数组，求峰值元素的下标（从 0 开始）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示峰值下标。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_peak_index),
    ("rotated_min", "旋转数组的最小值", "基础算法", "二分查找", "给定一个升序数组循环右移若干位后的结果，求数组中的最小值。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最小值。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_rotated_min),
    # 搜索算法
    ("n_queens", "N 皇后方案数", "搜索算法", "深度优先搜索", "在 n×n 的棋盘上放置 n 个皇后，使任意两个皇后不在同一行、同一列或同一斜线上。求方案数。",
     "一行一个整数 n。", "输出一个整数，表示方案数。",
     ["n = 4", "n = 5", "n = 6"], gen_n_queens),
    ("maze_reachable", "迷宫是否可达", "搜索算法", "广度优先搜索", "给定一个 n 行 m 列的迷宫，0 表示通路，1 表示墙壁。从左上角 (0,0) 出发，每次上下左右移动一格，判断能否到达右下角 (n-1,m-1)。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "能到达输出 YES，否则输出 NO。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8", "1 ≤ n, m ≤ 12"], gen_maze_reachable),
    # 动态规划
    ("unique_paths", "不同路径", "动态规划", "线性动态规划", "在一个 n 行 m 列的网格中，从左上角走到右下角，每次只能向右或向下移动一格，求不同路径的数量。",
     "一行两个整数 n 和 m。", "输出一个整数，表示路径数量。",
     ["3 ≤ n ≤ 5，3 ≤ m ≤ 5", "6 ≤ n ≤ 10，6 ≤ m ≤ 10", "10 ≤ n ≤ 15，10 ≤ m ≤ 15"], gen_unique_paths),
    ("min_path_sum", "最小路径和", "动态规划", "线性动态规划", "给定一个 n 行 m 列的正整数矩阵，从左上角走到右下角，每次只能向右或向下移动，求路径上元素之和的最小值。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个整数。", "输出一个整数，表示最小路径和。",
     ["3 × 5 以内", "6 × 10 以内", "10 × 12 以内"], gen_min_path_sum),
    ("climb_cost", "爬楼梯的最小花费", "动态规划", "线性动态规划", "给定 n 级楼梯，第 i 级有一个非负花费。每次可以爬 1 级或 2 级，可以从第 1 级或第 2 级开始。求到达楼顶的最小花费。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最小花费。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 15", "1 ≤ n ≤ 30"], gen_climb_cost),
    # 数论
    ("lcm", "最小公倍数", "数学", "数论", "给定两个正整数 a 和 b，求它们的最小公倍数。",
     "一行两个整数 a 和 b。", "输出一个整数，表示最小公倍数。",
     ["1 ≤ a, b ≤ 100", "1 ≤ a, b ≤ 10^4", "1 ≤ a, b ≤ 10^6"], gen_lcm),
    ("factorize", "质因数分解", "数学", "数论", "给定一个大于 1 的整数 n，将它分解为质因数的乘积，按从小到大的顺序输出所有质因数。",
     "一行一个整数 n。", "输出若干个整数，用空格分隔。",
     ["2 ≤ n ≤ 100", "2 ≤ n ≤ 10^5", "2 ≤ n ≤ 10^9"], gen_factorize),
    ("euler_phi", "欧拉函数", "数学", "数论", "给定一个正整数 n，求小于等于 n 且与 n 互质的正整数个数。",
     "一行一个整数 n。", "输出一个整数，表示互质数的个数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], gen_euler_phi),
    # 进制与位运算
    ("xor_single", "只出现一次的数", "数学", "进制与位运算", "给定一个长度为奇数的数组，除一个数只出现一次外，其余每个数都恰好出现两次。求这个只出现一次的数。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示只出现一次的数。",
     ["n = 9", "n = 101", "n = 1001"], gen_xor_single),
    ("base_convert", "十进制转十六进制", "数学", "进制与位运算", "给定一个非负整数 n，输出它的十六进制表示（大写字母，不含前缀 0x）。",
     "一行一个整数 n。", "输出一个字符串，表示十六进制表示。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^5", "0 ≤ n ≤ 10^9"], gen_base_convert),
    ("bin_to_dec", "二进制转十进制", "数学", "进制与位运算", "给定一个二进制字符串，输出它对应的十进制整数。",
     "一行一个二进制字符串。", "输出一个整数。",
     ["长度 = 8", "长度 = 20", "长度 = 40"], gen_bin_to_dec),
    # 组合数学
    ("permutation_count", "排列数", "数学", "组合数学", "给定 n 和 k，计算从 n 个不同元素中有顺序地取出 k 个元素的方案数 A(n,k)。",
     "一行两个整数 n 和 k（1 ≤ k ≤ n）。", "输出一个整数，表示排列数。",
     ["n = 5，k = 2", "n = 10，k = 4", "n = 15，k = 7"], gen_permutation_count),
    # 字符串处理
    ("longest_common_prefix", "最长公共前缀", "字符串算法", "字符串处理", "给定若干个只包含小写字母的字符串，求它们的最长公共前缀。",
     "第一行一个整数 n；接下来 n 行，每行一个字符串。", "输出最长公共前缀。",
     ["n = 3", "n = 5", "n = 8"], gen_longest_common_prefix),
    ("count_char", "统计字符出现次数", "字符串算法", "字符串处理", "给定一个字符串和一个字符，统计该字符在字符串中出现的次数。",
     "第一行一个字符串；第二行一个字符。", "输出一个整数，表示出现次数。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_count_char),
    ("replace_char", "字符替换", "字符串算法", "字符串处理", "给定一个字符串，将其中的所有某个字符替换为另一个字符后输出。",
     "第一行一个字符串；第二行一个字符 old；第三行一个字符 new。", "输出替换后的字符串。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_replace_char),
    # 数组
    ("rotate_array", "数组循环右移", "程序设计入门", "数组", "给定一个长度为 n 的数组，将它循环右移 k 位后输出。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出移动后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 60"], gen_rotate_array),
    ("pair_sum_count", "和为目标的数对数量", "程序设计入门", "数组", "给定一个整数数组和目标值 target，统计有多少对下标 i < j 满足 a_i + a_j = target。",
     "第一行两个整数 n 和 target；第二行 n 个整数。", "输出一个整数，表示数对数量。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_pair_sum_count),
    ("second_max", "数组中第二大的值", "程序设计入门", "数组", "给定一个长度为 n 且元素互不相同的数组，求第二大的元素。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示第二大元素。",
     ["2 ≤ n ≤ 5", "2 ≤ n ≤ 20", "2 ≤ n ≤ 100"], gen_second_max),
    # 循环结构
    ("digit_count", "数字的位数", "程序设计入门", "循环结构", "给定一个非负整数 n，求它的十进制位数。",
     "一行一个整数 n。", "输出一个整数，表示位数。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^12"], gen_digit_count),
    ("trailing_zeros", "阶乘末尾零的个数", "程序设计入门", "循环结构", "给定正整数 n，求 n! 末尾连续零的个数。",
     "一行一个整数 n。", "输出一个整数，表示末尾零的个数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_trailing_zeros),
    # 条件分支
    ("season", "季节判断", "程序设计入门", "条件分支", "给定月份，判断它属于哪个季节：3-5 月为春，6-8 月为夏，9-11 月为秋，12、1、2 月为冬。",
     "一行一个整数 month。", "输出「春」「夏」「秋」或「冬」。",
     ["1 ≤ month ≤ 12", "1 ≤ month ≤ 12", "1 ≤ month ≤ 12"], gen_season),
    ("quadrant", "象限判断", "程序设计入门", "条件分支", "给定一个非零坐标 (x, y)，判断它位于第几象限。",
     "一行两个非零整数 x 和 y。", "输出 1、2、3 或 4。",
     ["|x|, |y| ≤ 100", "|x|, |y| ≤ 100", "|x|, |y| ≤ 100"], gen_quadrant),
    # 输入和输出
    ("echo_int", "原样输出整数", "程序设计入门", "输入和输出", "给定一个整数，将它原样输出。",
     "一行一个整数 n。", "输出这个整数。",
     ["|n| ≤ 1000", "|n| ≤ 1000", "|n| ≤ 1000"], gen_echo_int),
    ("sum_two_lines", "两行整数求和", "程序设计入门", "输入和输出", "输入分两行给出两个整数，输出它们的和。",
     "第一行一个整数 a；第二行一个整数 b。", "输出一个整数，表示 a + b。",
     ["|a|, |b| ≤ 1000", "|a|, |b| ≤ 1000", "|a|, |b| ≤ 1000"], gen_sum_two_lines),
    # 排序
    ("sort_desc", "数组降序排序", "基础算法", "排序", "给定一个整数数组，将它按降序排序后输出。",
     "第一行一个整数 n；第二行 n 个整数。", "输出降序排列的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_sort_desc),
    ("merge_two_sorted", "合并两个有序数组", "基础算法", "排序", "给定两个非降序数组，将它们合并为一个非降序数组后输出。",
     "第一行两个整数 n 和 m；第二行 n 个整数；第三行 m 个整数。", "输出合并后的非降序数组，用空格分隔。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 20", "1 ≤ n, m ≤ 100"], gen_merge_two_sorted),
    # 贪心
    ("activity_select", "最多可参加的活动数", "基础算法", "贪心", "给定 n 个活动的开始和结束时间，同一时间只能参加一个活动，求最多能参加多少个活动。",
     "第一行一个整数 n；接下来 n 行，每行两个整数 start 和 end。", "输出一个整数，表示最多活动数。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_activity_select),
    # 字符串匹配
    ("replace_substring", "替换所有子串", "字符串算法", "字符串匹配", "给定一个只包含 a、b 的字符串 text、一个长度为 2 的模式串 pattern 和一个替换字符，将所有不重叠出现的 pattern 替换为替换字符后输出。",
     "第一行字符串 text；第二行模式串 pattern；第三行一个替换字符。", "输出替换后的字符串。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_replace_substring),
    # 前缀和与差分
    ("subarray_sum_k", "和为目标的子数组数量", "基础算法", "前缀和与差分", "给定一个正整数数组和目标值 k，统计有多少个连续子数组的元素之和恰好等于 k。",
     "第一行两个整数 n 和 k；第二行 n 个正整数。", "输出一个整数，表示满足条件的子数组数量。",
     ["1 ≤ n ≤ 15", "1 ≤ n ≤ 100", "1 ≤ n ≤ 500"], gen_subarray_sum_k),
    ("diff_restore", "由差分数组还原原数组", "基础算法", "前缀和与差分", "给定一个长度为 n 的差分数组 d，其中 a[0]=d[0]，a[i]=a[i-1]+d[i]。求原数组 a。",
     "第一行一个整数 n；第二行 n 个整数，表示差分数组。", "输出原数组，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_diff_restore),
    ("prefix_parity", "和为奇数的子数组数量", "基础算法", "前缀和与差分", "给定一个正整数数组，统计有多少个连续子数组的元素之和为奇数。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示和为奇数的子数组数量。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 500"], gen_prefix_parity),
    # 背包问题
    ("group_knapsack", "分组背包", "动态规划", "背包问题", "有 n 组物品和一个容量为 C 的背包，每组最多选一件物品。求背包能装下的最大总价值。",
     "第一行两个整数 n 和 C；接下来 n 行，每行先给出该组物品数量，随后是每件物品的 w_i 和 v_i。", "输出一个整数，表示最大总价值。",
     ["1 ≤ n ≤ 2，1 ≤ C ≤ 10", "1 ≤ n ≤ 3，1 ≤ C ≤ 30", "1 ≤ n ≤ 4，1 ≤ C ≤ 60"], gen_group_knapsack),
    ("count_ways_fill", "恰好装满背包的方案数", "动态规划", "背包问题", "有 n 件物品和一个容量为 C 的背包，每件物品最多选一次。求有多少种选取方案能使物品总重量恰好等于 C。",
     "第一行两个整数 n 和 C；第二行 n 个正整数，表示物品重量。", "输出一个整数，表示方案数。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 15"], gen_count_ways_fill),
    ("min_items_exact", "恰好装满的最少物品数", "动态规划", "背包问题", "有 n 件物品和一个容量为 C 的背包，每件物品最多选一次。求使总重量恰好等于 C 的最少物品数；无法恰好装满输出 -1。",
     "第一行两个整数 n 和 C；第二行 n 个正整数，表示物品重量。", "输出一个整数，表示最少物品数；无法装满输出 -1。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 15"], gen_min_items_exact),
    # 链表
    ("remove_duplicates_sorted", "删除有序链表中的重复元素", "数据结构", "链表", "给定一个非降序整数序列（视为有序单链表），删除重复元素，使每个值只保留一个，输出结果。",
     "第一行一个整数 n；第二行 n 个非降序整数。", "输出去重后的序列，用空格分隔。",
     ["1 ≤ n ≤ 8", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_remove_duplicates_sorted),
    ("sort_linked", "链表升序排序", "数据结构", "链表", "给定一个整数序列（视为单链表），将它升序排序后输出。",
     "第一行一个整数 n；第二行 n 个整数。", "输出升序排列的序列，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_sort_linked),
    # 二叉树
    ("invert_tree", "翻转二叉树", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列，将它左右翻转后输出新的层序序列。",
     "第一行一个整数 n；第二行 n 个整数。", "输出翻转后的层序序列，用空格分隔。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_invert_tree),
    ("tree_count_greater", "统计大于目标的结点数", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列和一个目标值 x，统计值严格大于 x 的结点个数。",
     "第一行两个整数 n 和 x；第二行 n 个整数。", "输出一个整数，表示结点个数。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_tree_count_greater),
    # 栈与队列
    ("min_stack", "最小栈", "数据结构", "栈与队列", "维护一个支持 push、pop 和查询当前最小值的栈。按顺序执行操作，对每次 min 操作输出当前栈中最小值。保证操作合法。",
     "第一行一个整数 m；接下来 m 行，每行为 push v、pop 或 min。", "对每次 min 操作输出一个整数，每行一个。",
     ["1 ≤ m ≤ 8", "1 ≤ m ≤ 20", "1 ≤ m ≤ 40"], gen_min_stack),
    # 哈希表
    ("has_duplicate", "是否存在重复元素", "数据结构", "哈希表", "给定一个整数数组，判断是否存在至少两个相同的元素。",
     "第一行一个整数 n；第二行 n 个整数。", "存在重复元素输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_has_duplicate),
    ("isomorphic", "同构字符串判断", "数据结构", "哈希表", "给定两个长度相同的字符串，判断它们是否同构：第一个字符串中的每个字符都能唯一映射到第二个字符串中的字符，且不同字符不能映射到同一字符。",
     "第一行一个字符串；第二行一个字符串。", "同构输出 YES，否则输出 NO。",
     ["长度 ≤ 6", "长度 ≤ 20", "长度 ≤ 50"], gen_isomorphic),
    # 二分查找
    ("split_array", "分割数组的最大值最小", "基础算法", "二分查找", "给定一个非负整数数组和整数 m，将数组分成 m 个连续子数组，使各子数组和的最大值尽可能小。求这个最小值。",
     "第一行两个整数 n 和 m；第二行 n 个非负整数。", "输出一个整数，表示最小的最大值。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_split_array),
    ("koko", "吃香蕉的最小速度", "基础算法", "二分查找", "有 n 堆香蕉，第 i 堆有 piles[i] 根。每小时选择一个速度 k 吃香蕉，每堆最多吃 k 根，吃完一堆后下一小时才能吃下一堆。给定 h 小时，求能在 h 小时内吃完所有香蕉的最小速度。",
     "第一行两个整数 n 和 h；第二行 n 个正整数。", "输出一个整数，表示最小速度。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_koko),
    # 贪心
    ("jump_game", "跳跃游戏", "基础算法", "贪心", "给定一个非负整数数组，初始位于下标 0，每个元素表示从该位置最多能跳的步数。判断能否到达最后一个下标。",
     "第一行一个整数 n；第二行 n 个非负整数。", "能到达输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_jump_game),
    ("cookies", "分发饼干", "基础算法", "贪心", "有 n 个孩子和 m 块饼干，第 i 个孩子的胃口为 g_i，第 j 块饼干大小为 s_j。每块饼干最多分给一个孩子，饼干大小不小于胃口时孩子才会满足。求最多能满足多少个孩子。",
     "第一行两个整数 n 和 m；第二行 n 个整数；第三行 m 个整数。", "输出一个整数，表示最多满足的孩子数。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 20", "1 ≤ n, m ≤ 50"], gen_cookies),
    # 模拟
    ("transpose", "矩阵转置", "基础算法", "模拟", "给定一个 n 行 m 列的整数矩阵，输出它的转置矩阵（m 行 n 列）。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个整数。", "输出 m 行，每行 n 个整数。",
     ["3 × 4 以内", "5 × 8 以内", "8 × 10 以内"], gen_transpose),
    ("next_day", "计算下一天", "基础算法", "模拟", "给定一个合法日期，输出它的下一天。需要正确处理每月天数和闰年。",
     "一行三个整数 year、month、day。", "输出下一天的 year、month、day，用空格分隔。",
     ["2020 年的日期", "1999 年的日期", "2000 年的日期"], gen_next_day),
    ("compress_string", "字符串压缩", "基础算法", "模拟", "给定一个只包含 a、b、c 的字符串，将它压缩为「字符+连续出现次数」的形式，例如 aaabbc 压缩为 a3b2c1。",
     "一行一个字符串。", "输出压缩后的字符串。",
     ["长度 ≤ 12", "长度 ≤ 40", "长度 ≤ 80"], gen_compress_string),
    # 枚举
    ("count_squares", "完全平方数的个数", "基础算法", "枚举", "求 1 到 n 之间完全平方数的个数（包括 1 和 n 本身，如果它们是平方数）。",
     "一行一个整数 n。", "输出一个整数，表示完全平方数个数。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^5", "0 ≤ n ≤ 10^9"], gen_count_squares),
    ("palindromic_primes", "回文素数个数", "基础算法", "枚举", "求不超过 n 的素数中，十进制表示为回文数的素数个数。",
     "一行一个整数 n。", "输出一个整数，表示回文素数个数。",
     ["1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^6"], gen_palindromic_primes),
    # 排序
    ("multi_key_sort", "成绩排序", "基础算法", "排序", "给定 n 个学生的成绩和编号，按成绩从高到低排序；成绩相同时按编号从小到大排序。输出排序后的编号。",
     "第一行一个整数 n；接下来 n 行，每行两个整数 score 和 id。", "输出 n 个编号，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_multi_key_sort),
    ("abs_sort", "按绝对值排序", "基础算法", "排序", "给定一个整数数组，按绝对值从小到大排序；绝对值相同时按数值从小到大排序。",
     "第一行一个整数 n；第二行 n 个整数。", "输出排序后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_abs_sort),
    # 字符串处理
    ("char_types", "统计字母和数字个数", "字符串算法", "字符串处理", "给定一个只包含小写字母和数字的字符串，统计其中字母和数字的个数。",
     "一行一个字符串。", "输出两个整数：字母个数和数字个数，用空格分隔。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_char_types),
    ("anagram", "判断异位词", "字符串算法", "字符串处理", "给定两个只包含 a、b、c 的字符串，判断它们是否互为异位词（字符种类和数量完全相同，顺序可以不同）。",
     "第一行一个字符串；第二行一个字符串。", "互为异位词输出 YES，否则输出 NO。",
     ["长度 ≤ 6", "长度 ≤ 20", "长度 ≤ 50"], gen_anagram),
    ("can_permute_palindrome", "能否构成回文串", "字符串算法", "字符串处理", "给定一个只包含 a、b、c、d 的字符串，判断能否重新排列其中的字符，使其成为一个回文串。",
     "一行一个字符串。", "可以构成回文串输出 YES，否则输出 NO。",
     ["长度 ≤ 10", "长度 ≤ 30", "长度 ≤ 60"], gen_can_permute_palindrome),
    # 字符串匹配
    ("find_substring", "查找子串首次出现位置", "字符串算法", "字符串匹配", "给定一个只包含 a、b 的字符串 text 和一个模式串 pattern，输出 pattern 在 text 中第一次出现的下标；不存在输出 -1。",
     "第一行字符串 text；第二行模式串 pattern。", "输出一个整数，表示首次出现的下标；不存在输出 -1。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_find_substring),
    ("contains_substring", "判断是否包含子串", "字符串算法", "字符串匹配", "给定一个只包含 a、b 的字符串 text 和一个模式串 pattern，判断 text 中是否包含 pattern。",
     "第一行字符串 text；第二行模式串 pattern。", "包含输出 YES，否则输出 NO。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_contains_substring),
    # 数论
    ("divisor_sum", "约数之和", "数学", "数论", "给定一个正整数 n，求它所有约数（包括 1 和 n 本身）的和。",
     "一行一个整数 n。", "输出一个整数，表示约数之和。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^5", "1 ≤ n ≤ 10^9"], gen_divisor_sum),
    ("pow_mod", "快速幂取模", "数学", "数论", "给定 a、b、m，计算 a 的 b 次方对 m 取模的结果。",
     "一行三个整数 a、b、m。", "输出一个整数，表示 a^b mod m。",
     ["b = 10，m = 97", "b = 100，m = 10^4+7", "b = 1000，m = 10^9+7"], gen_pow_mod),
    # 进制与位运算
    ("is_power_of_two", "判断是否为 2 的幂", "数学", "进制与位运算", "给定一个正整数 n，判断它是否为 2 的整数次幂。",
     "一行一个整数 n。", "是则输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 32", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"], gen_is_power_of_two),
    ("reverse_bits", "二进制反转", "数学", "进制与位运算", "给定一个非负整数 n，将它看作 32 位无符号整数，输出其二进制位反转后的数值。",
     "一行一个整数 n。", "输出一个整数，表示反转后的数值。",
     ["0 ≤ n ≤ 255", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^9"], gen_reverse_bits),
    # 组合数学
    ("permutations_with_dup", "有重复元素的排列数", "数学", "组合数学", "给定一个只包含 a、b、c 的字符串，求它的字符重新排列后能得到多少个不同的字符串。",
     "一行一个字符串。", "输出一个整数，表示不同排列的数量。",
     ["长度 = 8", "长度 = 10", "长度 = 12"], gen_permutations_with_dup),
    # 动态规划
    ("longest_palindrome", "最长回文子串长度", "动态规划", "线性动态规划", "给定一个只包含 a、b 的字符串，求它的最长回文子串长度。",
     "一行一个字符串。", "输出一个整数，表示最长回文子串长度。",
     ["长度 ≤ 8", "长度 ≤ 30", "长度 ≤ 80"], gen_longest_palindrome),
    ("stock_profit", "买卖股票的最佳时机", "动态规划", "线性动态规划", "给定每天的股票价格，最多允许买卖一次（先买后卖），求最大利润；不能获利时输出 0。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示最大利润。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_stock_profit),
    ("max_product", "乘积最大的子数组", "动态规划", "线性动态规划", "给定一个非零整数数组，求连续子数组的最大乘积。",
     "第一行一个整数 n；第二行 n 个非零整数。", "输出一个整数，表示最大乘积。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_max_product),
    # 搜索
    ("combination_sum_count", "组合总和方案数", "搜索算法", "深度优先搜索", "给定 n 个互不相同的正整数和一个目标值 target，每个数可以选任意多次，求有多少种组合的元素之和等于 target（组合不计顺序）。",
     "第一行两个整数 n 和 target；第二行 n 个正整数。", "输出一个整数，表示组合方案数。",
     ["1 ≤ n ≤ 3，target ≤ 10", "1 ≤ n ≤ 4，target ≤ 20", "1 ≤ n ≤ 5，target ≤ 30"], gen_combination_sum_count),
    ("nearest_zero", "每个位置到最近 0 的距离", "搜索算法", "广度优先搜索", "给定一个 0/1 矩阵，对每个位置求它到最近的 0 的最短曼哈顿距离（每步上下左右移动一格）。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出 n 行，每行 m 个整数，表示距离。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8", "1 ≤ n, m ≤ 10"], gen_nearest_zero),
    # 递归、循环、条件、输入输出、数组
    ("palindrome_number", "回文数判断", "程序设计入门", "函数与递归", "给定一个非负整数 n，判断它是否为回文数（正着读和倒着读相同）。",
     "一行一个整数 n。", "是回文数输出 YES，否则输出 NO。",
     ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^5", "0 ≤ n ≤ 10^6"], gen_palindrome_number),
    ("digit_k_count", "数字 k 出现的次数", "程序设计入门", "循环结构", "给定 n 和一个数字 k，统计从 1 到 n 的所有整数中，数字 k 出现的总次数。",
     "一行两个整数 n 和 k（0 ≤ k ≤ 9）。", "输出一个整数，表示出现次数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^4", "1 ≤ n ≤ 10^6"], gen_digit_k_count),
    ("triangle_type", "三角形类型判断", "程序设计入门", "条件分支", "给定三条边的长度，判断能否构成三角形，以及是等边、等腰还是普通三角形。",
     "一行三个整数 a、b、c。", "输出「等边三角形」「等腰三角形」「普通三角形」或「不能构成三角形」。",
     ["1 ≤ a, b, c ≤ 20", "1 ≤ a, b, c ≤ 20", "1 ≤ a, b, c ≤ 20"], gen_triangle_type),
    ("three_sum", "三行整数求和", "程序设计入门", "输入和输出", "输入分三行给出三个整数，输出它们的和。",
     "三行，每行一个整数。", "输出一个整数，表示三者之和。",
     ["|n| ≤ 1000", "|n| ≤ 1000", "|n| ≤ 1000"], gen_three_sum),
    ("format_decimal", "两数相除保留三位小数", "程序设计入门", "输入和输出", "给定两个正整数 a 和 b，输出 a 除以 b 的结果，保留三位小数。",
     "一行两个整数 a 和 b。", "输出一个保留三位小数的实数。",
     ["1 ≤ a, b ≤ 1000", "1 ≤ a, b ≤ 1000", "1 ≤ a, b ≤ 1000"], gen_format_decimal),
    ("mode", "求众数", "程序设计入门", "数组", "给定一个整数数组，求出现次数最多的元素；出现次数相同时输出较小的元素。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示众数。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_mode),
    ("is_sorted", "判断数组是否非降序", "程序设计入门", "数组", "给定一个整数数组，判断它是否按非降序排列。",
     "第一行一个整数 n；第二行 n 个整数。", "是非降序输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_is_sorted),
    # 数组
    ("two_pointer_pair", "有序数组两数之和", "程序设计入门", "数组", "给定一个非降序数组和目标值 target，判断是否存在两个不同位置的元素之和等于 target。",
     "第一行两个整数 n 和 target；第二行 n 个非降序整数。", "存在输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_two_pointer_pair),
    ("sliding_window_sum", "长度为 k 的子数组最大和", "程序设计入门", "数组", "给定一个整数数组和整数 k，求所有长度为 k 的连续子数组中的最大元素和。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示最大和。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_sliding_window_sum),
    ("move_zeros", "移动零到末尾", "程序设计入门", "数组", "给定一个整数数组，将所有 0 移动到数组末尾，同时保持非零元素的相对顺序。",
     "第一行一个整数 n；第二行 n 个整数。", "输出移动后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_move_zeros),
    ("majority_element", "求出现次数超过一半的元素", "程序设计入门", "数组", "给定一个长度为奇数的数组，其中有一个元素出现次数严格超过一半，求这个元素。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示该元素。",
     ["n = 9", "n = 51", "n = 201"], gen_majority_element),
    # 字符串处理
    ("first_occurrence", "字符第一次出现的位置", "字符串算法", "字符串处理", "给定一个字符串和一个字符，输出该字符第一次出现的下标；不存在输出 -1。",
     "第一行一个字符串；第二行一个字符。", "输出一个整数，表示下标；不存在输出 -1。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_first_occurrence),
    ("remove_adjacent_dup", "删除相邻重复字符", "字符串算法", "字符串处理", "给定一个只包含 a、b、c 的字符串，反复删除相邻的相同字符，直到不存在相邻重复为止。若结果为空输出「空」。",
     "一行一个字符串。", "输出处理后的字符串或「空」。",
     ["长度 ≤ 8", "长度 ≤ 20", "长度 ≤ 40"], gen_remove_adjacent_dup),
    ("longest_word_len", "最长单词长度", "字符串算法", "字符串处理", "给定一行由小写字母单词组成的句子，单词之间用一个空格分隔，求最长单词的长度。",
     "一行一个句子。", "输出一个整数，表示最长单词长度。",
     ["单词数 ≤ 3", "单词数 ≤ 8", "单词数 ≤ 15"], gen_longest_word_len),
    ("toggle_case", "大小写互换", "字符串算法", "字符串处理", "给定一个只包含字母的字符串，将其中大写字母转为小写、小写字母转为大写后输出。",
     "一行一个字符串。", "输出转换后的字符串。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_toggle_case),
    ("reverse_words", "反转单词顺序", "字符串算法", "字符串处理", "给定一行由小写字母单词组成的句子，单词之间用一个空格分隔，将单词顺序反转后输出。",
     "一行一个句子。", "输出反转单词顺序后的句子。",
     ["单词数 ≤ 3", "单词数 ≤ 8", "单词数 ≤ 15"], gen_reverse_words),
    # 字符串匹配
    ("pattern_positions", "模式串出现的所有位置", "字符串算法", "字符串匹配", "给定一个只包含 a、b 的字符串 text 和一个模式串 pattern，输出 pattern 在 text 中每次出现的起始下标（允许重叠）。不存在输出 -1。",
     "第一行字符串 text；第二行模式串 pattern。", "输出若干个整数，用空格分隔；不存在输出 -1。",
     ["长度 ≤ 20", "长度 ≤ 60", "长度 ≤ 120"], gen_pattern_positions),
    # 哈希表
    ("first_duplicate", "第一个重复出现的元素", "数据结构", "哈希表", "给定一个整数数组，从左到右扫描，输出第一个第二次出现的元素；不存在输出 -1。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示第一个重复元素；不存在输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_first_duplicate),
    ("intersection_size", "两个数组交集的大小", "数据结构", "哈希表", "给定两个整数数组，求它们交集（不同元素）的个数。",
     "第一行两个整数 n 和 m；第二行 n 个整数；第三行 m 个整数。", "输出一个整数，表示交集大小。",
     ["1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 20", "1 ≤ n, m ≤ 50"], gen_intersection_size),
    # 栈与队列
    ("stack_sequence", "合法的出栈序列", "数据结构", "栈与队列", "给定 1 到 n 的入栈顺序，判断给定的出栈序列是否可能由某个合法的入栈、出栈过程产生。",
     "第一行一个整数 n；第二行 n 个整数，表示出栈序列。", "合法输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_stack_sequence),
    ("longest_valid_brackets", "最长有效括号长度", "数据结构", "栈与队列", "给定一个只包含左括号和右括号的字符串，求最长的合法括号子串长度。",
     "一行一个字符串。", "输出一个整数，表示最长有效括号长度。",
     ["长度 ≤ 10", "长度 ≤ 30", "长度 ≤ 60"], gen_longest_valid_brackets),
    # 链表
    ("partition_list", "分割链表", "数据结构", "链表", "给定一个整数序列（视为单链表）和一个值 x，将所有小于 x 的结点排在大于等于 x 的结点之前，并保持各部分原有相对顺序。",
     "第一行两个整数 n 和 x；第二行 n 个整数。", "输出分割后的序列，用空格分隔。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_partition_list),
    ("odd_even_list", "奇偶位置重排", "数据结构", "链表", "给定一个整数序列（视为单链表），将所有奇数位置（从 1 开始计数）的结点排在偶数位置结点之前，并保持各自相对顺序。",
     "第一行一个整数 n；第二行 n 个整数。", "输出重排后的序列，用空格分隔。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_odd_even_list),
    ("rotate_list", "链表右移 k 位", "数据结构", "链表", "给定一个整数序列（视为单链表）和整数 k，将链表每个结点向右移动 k 个位置后输出。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出移动后的序列，用空格分隔。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_rotate_list),
    ("palindrome_list", "判断回文链表", "数据结构", "链表", "给定一个整数序列（视为单链表），判断它是否为回文序列。",
     "第一行一个整数 n；第二行 n 个整数。", "是回文输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_palindrome_list),
    # 二叉树
    ("search_value", "二叉树中查找值", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列和一个目标值，判断树中是否存在该值。",
     "第一行两个整数 n 和 target；第二行 n 个整数。", "存在输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_search_value),
    ("leaf_sum", "叶子结点值之和", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列，求所有叶子结点的值之和。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示叶子结点值之和。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_leaf_sum),
    # 二分查找
    ("search_2d", "有序矩阵查找", "基础算法", "二分查找", "给定一个 n 行 m 列的矩阵，每行从左到右递增，且下一行第一个元素大于上一行最后一个元素。判断目标值是否存在于矩阵中。",
     "第一行三个整数 n、m、target；接下来 n 行，每行 m 个整数。", "存在输出 YES，否则输出 NO。",
     ["3 × 4 以内", "5 × 6 以内", "8 × 8 以内"], gen_search_2d),
    ("first_bad", "第一个错误版本", "基础算法", "二分查找", "给定 n 个版本，其中前若干个好版本（0）之后全是坏版本（1）。求第一个坏版本的下标；全部是好版本输出 -1。",
     "第一行一个整数 n；第二行 n 个 0 或 1。", "输出第一个 1 的下标；不存在输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_first_bad),
    # 排序
    ("inversion_count", "逆序对数量", "基础算法", "排序", "给定一个整数数组，统计有多少对下标 i < j 满足 a_i > a_j。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示逆序对数量。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_inversion_count),
    ("sort_even_odd", "奇数在前偶数在后", "基础算法", "排序", "给定一个整数数组，将所有奇数按升序排在前面，所有偶数按升序排在后面。",
     "第一行一个整数 n；第二行 n 个整数。", "输出重排后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_sort_even_odd),
    # 贪心
    ("gas_station", "加油站", "基础算法", "贪心", "有 n 个加油站围成一圈，第 i 个加油站有 gas[i] 升油，到下一个加油站需要 cost[i] 升油。求能绕圈一周的起始加油站下标；不存在输出 -1。",
     "第一行一个整数 n；第二行 n 个整数 gas；第三行 n 个整数 cost。", "输出一个整数，表示起始下标；不存在输出 -1。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_gas_station),
    ("max_tasks", "最多可完成的任务数", "基础算法", "贪心", "给定 n 个任务的耗时和截止时间，任务需连续完成，求最多能按时完成多少个任务。",
     "第一行一个整数 n；接下来 n 行，每行两个整数 duration 和 deadline。", "输出一个整数，表示最多完成的任务数。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_max_tasks),
    # 模拟
    ("minesweeper", "扫雷统计", "基础算法", "模拟", "给定一个 n 行 m 列的雷区，1 表示地雷，0 表示安全格。对每个安全格输出其周围八个方向的地雷数；地雷格输出 9。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出 n 行，每行 m 个整数。",
     ["1 ≤ n, m ≤ 3", "1 ≤ n, m ≤ 5", "1 ≤ n, m ≤ 8"], gen_minesweeper),
    ("robot_move", "机器人移动", "基础算法", "模拟", "机器人从 (0,0) 出发，按 U（上）、D（下）、L（左）、R（右）指令移动，求最终坐标。",
     "一行一个由 U、D、L、R 组成的字符串。", "输出两个整数 x 和 y，用空格分隔。",
     ["长度 ≤ 6", "长度 ≤ 15", "长度 ≤ 30"], gen_robot_move),
    # 枚举
    ("perfect_count", "完全数的个数", "基础算法", "枚举", "完全数是指所有真因子之和等于它本身的正整数（例如 6）。求不超过 n 的完全数个数。",
     "一行一个整数 n。", "输出一个整数，表示完全数个数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 1000", "1 ≤ n ≤ 10^5"], gen_perfect_count),
    # 数论
    ("prime_factor_count", "质因数的个数", "数学", "数论", "给定一个大于 1 的整数 n，求它质因数分解后质因子的总个数（相同质因子重复计数）。",
     "一行一个整数 n。", "输出一个整数，表示质因子个数。",
     ["2 ≤ n ≤ 100", "2 ≤ n ≤ 10^5", "2 ≤ n ≤ 10^9"], gen_prime_factor_count),
    ("digital_root", "数根", "数学", "数论", "给定一个非负整数 n，反复将各位数字相加，直到结果为一位数，输出这个一位数。",
     "一行一个整数 n。", "输出一个整数，表示数根。",
     ["0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^6", "0 ≤ n ≤ 10^12"], gen_digital_root),
    ("is_perfect_square", "判断完全平方数", "数学", "数论", "给定一个非负整数 n，判断它是否为完全平方数。",
     "一行一个整数 n。", "是则输出 YES，否则输出 NO。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^4", "0 ≤ n ≤ 10^9"], gen_is_perfect_square),
    # 进制与位运算
    ("single_number_three", "只出现一次的数（其余三次）", "数学", "进制与位运算", "给定一个数组，除一个数只出现一次外，其余每个数都恰好出现三次。求这个只出现一次的数。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数。",
     ["n = 10", "n = 61", "n = 181"], gen_single_number_three),
    ("gray_code", "格雷码", "数学", "进制与位运算", "给定非负整数 n，求它的格雷码，格雷码定义为 n 与 n 右移一位的结果按位异或。",
     "一行一个整数 n。", "输出一个整数，表示格雷码。",
     ["0 ≤ n ≤ 10", "0 ≤ n ≤ 1000", "0 ≤ n ≤ 10^6"], gen_gray_code),
    # 前缀和
    ("equilibrium", "平衡下标", "基础算法", "前缀和与差分", "给定一个整数数组，求第一个满足「左侧元素之和等于右侧元素之和」的下标（不含该元素本身）；不存在输出 -1。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示平衡下标；不存在输出 -1。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_equilibrium),
    # 背包问题
    ("subset_sum_exists", "子集和是否存在", "动态规划", "背包问题", "给定 n 个正整数和一个目标值 target，判断是否存在一个子集使其元素之和恰好等于 target。",
     "第一行两个整数 n 和 target；第二行 n 个正整数。", "存在输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 8", "1 ≤ n ≤ 15", "1 ≤ n ≤ 20"], gen_subset_sum_exists),
    ("min_coins_any", "任意面额的最少硬币数", "动态规划", "背包问题", "给定 n 种硬币面额（每种数量无限）和金额 amount，求凑出 amount 的最少硬币数；无法凑出输出 -1。",
     "第一行两个整数 n 和 amount；第二行 n 个正整数，表示面额。", "输出一个整数，表示最少硬币数；无法凑出输出 -1。",
     ["amount ≤ 50", "amount ≤ 200", "amount ≤ 500"], gen_min_coins_any),
    # 线性动态规划
    ("rob_circle", "环形打家劫舍", "动态规划", "线性动态规划", "有 n 间房屋围成一圈，第 i 间有 a_i 元。不能同时偷相邻的两间房屋，求最多能偷到的金额。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最多金额。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_rob_circle),
    ("decode_ways", "解码方法", "动态规划", "线性动态规划", "给定一个由数字 1-9 组成的字符串，1 表示 A、2 表示 B、…、26 表示 Z。求共有多少种解码方法。",
     "一行一个数字字符串。", "输出一个整数，表示解码方案数。",
     ["长度 ≤ 5", "长度 ≤ 15", "长度 ≤ 30"], gen_decode_ways),
    ("longest_inc_subarray", "最长连续递增子数组", "动态规划", "线性动态规划", "给定一个整数数组，求最长的连续递增子数组长度（严格递增）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示长度。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 100"], gen_longest_inc_subarray),
    # 图搜索
    ("graph_components", "无向图连通块数量", "搜索算法", "深度优先搜索", "给定一个 n 个结点、m 条边的无向图（结点编号 0 到 n-1），求连通块的数量。",
     "第一行两个整数 n 和 m；接下来 m 行，每行两个整数 u 和 v。", "输出一个整数，表示连通块数量。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_graph_components),
    ("graph_shortest", "无权图最短路", "搜索算法", "广度优先搜索", "给定一个 n 个结点的无向图和起点 s、终点 t，每条边长度均为 1，求 s 到 t 的最短距离；不可达输出 -1。",
     "第一行四个整数 n、m、s、t；接下来 m 行，每行两个整数 u 和 v。", "输出一个整数，表示最短距离；不可达输出 -1。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_graph_shortest),
    # 递归、循环、输入输出
    ("recursive_bsearch", "递归二分查找", "程序设计入门", "函数与递归", "给定一个升序数组和目标值，使用递归的二分查找求出目标值的下标；不存在输出 -1。",
     "第一行两个整数 n 和 target；第二行 n 个升序整数。", "输出一个整数，表示下标；不存在输出 -1。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 50", "1 ≤ n ≤ 200"], gen_recursive_bsearch),
    ("count_primes", "统计素数个数", "程序设计入门", "循环结构", "给定正整数 n，统计 1 到 n 之间素数的个数。",
     "一行一个整数 n。", "输出一个整数，表示素数个数。",
     ["1 ≤ n ≤ 100", "1 ≤ n ≤ 10^4", "1 ≤ n ≤ 10^6"], gen_count_primes),
    ("sum_until_zero", "读到 0 结束求和", "程序设计入门", "输入和输出", "输入若干行整数，最后一行是 0 表示结束，求 0 之前所有整数的和。",
     "若干行，每行一个整数，最后一行是 0。", "输出一个整数，表示前面所有整数的和。",
     ["数据行数 ≤ 5", "数据行数 ≤ 12", "数据行数 ≤ 25"], gen_sum_until_zero),
    # 日期与模拟
    ("date_diff", "两个日期相差的天数", "基础算法", "模拟", "给定两个合法日期，求它们之间相差多少天（绝对值）。",
     "第一行三个整数，表示第一个日期；第二行三个整数，表示第二个日期。", "输出一个整数，表示相差天数。",
     ["日期在 2024 年", "日期在 2023 年", "日期在 2000 年"], gen_date_diff),
    ("weekday", "判断星期几", "基础算法", "模拟", "给定一个合法日期，输出它是星期几。",
     "一行三个整数 year、month、day。", "输出「星期一」到「星期日」。",
     ["1990 ≤ year ≤ 2050", "1990 ≤ year ≤ 2050", "1990 ≤ year ≤ 2050"], gen_weekday),
    # 进制与位运算
    ("base_to_dec", "任意进制转十进制", "数学", "进制与位运算", "给定一个 2、8 或 16 进制表示的整数，将它转换为十进制输出。16 进制使用大写字母。",
     "第一行一个整数 base（2、8 或 16）；第二行一个该进制下的数字串。", "输出一个十进制整数。",
     ["数值 ≤ 255", "数值 ≤ 10^5", "数值 ≤ 10^9"], gen_base_to_dec),
    ("dec_to_base", "十进制转任意进制", "数学", "进制与位运算", "给定一个非负整数 n 和目标进制 base（2、8 或 16），输出它的 base 进制表示。16 进制使用大写字母。",
     "一行两个整数 n 和 base。", "输出一个字符串，表示转换结果。",
     ["n ≤ 255", "n ≤ 10^5", "n ≤ 10^9"], gen_dec_to_base),
    ("hamming_distance", "汉明距离", "数学", "进制与位运算", "给定两个非负整数，求它们二进制表示中不同位的个数。",
     "一行两个整数 a 和 b。", "输出一个整数，表示汉明距离。",
     ["0 ≤ a, b ≤ 255", "0 ≤ a, b ≤ 10^6", "0 ≤ a, b ≤ 10^9"], gen_hamming_distance),
    # 数论
    ("gcd_array", "数组的最大公约数", "数学", "数论", "给定一个正整数数组，求所有元素的最大公约数。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示最大公约数。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_gcd_array),
    ("lcm_array", "数组的最小公倍数", "数学", "数论", "给定一个正整数数组，求所有元素的最小公倍数。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示最小公倍数。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 6", "1 ≤ n ≤ 10"], gen_lcm_array),
    # 递推
    ("pascal_triangle", "杨辉三角前 n 行", "基础算法", "递推", "输出杨辉三角的前 n 行，每行数字之间用空格分隔。",
     "一行一个整数 n。", "输出 n 行，表示杨辉三角。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 6", "1 ≤ n ≤ 10"], gen_pascal_triangle),
    ("climb_three", "三步爬楼梯", "基础算法", "递推", "楼梯有 n 级台阶，每次可以走 1 级、2 级或 3 级，求走到第 n 级的走法数。",
     "一行一个整数 n。", "输出一个整数，表示走法数。",
     ["n = 10", "n = 20", "n = 30"], gen_climb_three),
    # 搜索算法
    ("subset_enum", "输出所有子集", "搜索算法", "深度优先搜索", "给定 n 个互不相同的正整数，按二进制掩码从小到大的顺序输出所有子集，每个子集内元素按原顺序排列。空子集输出「空」。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出 2^n 行，每行一个子集。",
     ["n = 3", "n = 4", "n = 5"], gen_subset_enum),
    ("word_search", "网格中搜索单词", "搜索算法", "深度优先搜索", "给定一个 n 行 m 列的字母网格和一个长度为 3 的单词，判断能否在网格中沿上下左右相邻格找到该单词（同一格不能重复使用）。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个小写字母；最后一行一个长度为 3 的单词。", "能搜索到输出 YES，否则输出 NO。",
     ["4 × 4 以内", "5 × 5 以内", "6 × 6 以内"], gen_word_search),
    ("bipartite", "判断二分图", "搜索算法", "广度优先搜索", "给定一个 n 个结点的无向图，判断它是否为二分图。",
     "第一行两个整数 n 和 m；接下来 m 行，每行两个整数 u 和 v。", "是二分图输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 4", "1 ≤ n ≤ 8", "1 ≤ n ≤ 12"], gen_bipartite),
    ("topo_check", "判断合法拓扑序", "搜索算法", "广度优先搜索", "给定一个 n 个结点、m 条有向边（保证无环）的图和一个结点排列，判断该排列是否为合法的拓扑序。",
     "第一行两个整数 n 和 m；接下来 m 行，每行一条有向边 u → v；最后一行 n 个整数，表示排列。", "合法输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 15"], gen_topo_check),
    # 矩阵
    ("matrix_add", "矩阵加法", "基础算法", "模拟", "给定两个 n 行 m 列的整数矩阵，输出它们的和矩阵。",
     "第一行两个整数 n 和 m；接下来 n 行表示第一个矩阵；再接下来 n 行表示第二个矩阵。", "输出 n 行，每行 m 个整数。",
     ["2 × 3 以内", "3 × 4 以内", "5 × 6 以内"], gen_matrix_add),
    ("matrix_mul", "矩阵乘法", "基础算法", "模拟", "给定一个 n 行 m 列的矩阵 A 和一个 m 行 p 列的矩阵 B，输出它们的乘积矩阵 A×B。",
     "第一行三个整数 n、m、p；接下来 n 行表示矩阵 A；再接下来 m 行表示矩阵 B。", "输出 n 行，每行 p 个整数。",
     ["2 × 3 × 2 以内", "3 × 4 × 3 以内", "4 × 5 × 4 以内"], gen_matrix_mul),
    # 排序
    ("color_sort", "颜色分类", "基础算法", "排序", "给定一个只包含 0、1、2 的数组，将它按 0、1、2 的顺序排序后输出。",
     "第一行一个整数 n；第二行 n 个整数（只含 0、1、2）。", "输出排序后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_color_sort),
    ("frequency_sort", "按出现频率排序", "基础算法", "排序", "给定一个整数数组，按元素出现频率从高到低排序；频率相同时按元素值从小到大排序。",
     "第一行一个整数 n；第二行 n 个整数。", "输出排序后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_frequency_sort),
    # 动态规划
    ("longest_common_substring", "最长公共子串", "动态规划", "线性动态规划", "给定两个只包含 a、b 的字符串，求它们的最长公共连续子串长度。",
     "第一行一个字符串；第二行一个字符串。", "输出一个整数，表示最长公共子串长度。",
     ["长度 ≤ 8", "长度 ≤ 30", "长度 ≤ 60"], gen_longest_common_substring),
    ("max_square", "最大正方形", "动态规划", "线性动态规划", "给定一个 0/1 矩阵，求其中只包含 1 的最大正方形的边长。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出一个整数，表示最大正方形边长。",
     ["4 × 4 以内", "6 × 6 以内", "10 × 10 以内"], gen_max_square),
    # 栈与队列
    ("min_window_min", "滑动窗口最小值", "数据结构", "栈与队列", "给定一个整数数组和窗口大小 k，输出每个长度为 k 的连续窗口中的最小值。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出 n-k+1 个整数，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 60"], gen_min_window_min),
    # 字符串处理
    ("add_strings", "字符串相加", "字符串算法", "字符串处理", "给定两个用字符串表示的非负整数，求它们的和并以字符串形式输出。",
     "第一行一个数字字符串；第二行一个数字字符串。", "输出一个数字字符串，表示两数之和。",
     ["长度 ≤ 10", "长度 ≤ 25", "长度 ≤ 45"], gen_add_strings),
    ("roman_to_int", "罗马数字转整数", "字符串算法", "字符串处理", "给定一个合法的罗马数字字符串，将它转换为整数。",
     "一行一个罗马数字字符串。", "输出一个整数。",
     ["数值 ≤ 50", "数值 ≤ 1000", "数值 ≤ 3999"], gen_roman_to_int),
    ("int_to_roman", "整数转罗马数字", "字符串算法", "字符串处理", "给定一个 1 到 3999 之间的整数，输出它的罗马数字表示。",
     "一行一个整数 n。", "输出一个罗马数字字符串。",
     ["1 ≤ n ≤ 50", "1 ≤ n ≤ 1000", "1 ≤ n ≤ 3999"], gen_int_to_roman),
    # 模拟
    ("game_of_life", "生命游戏", "基础算法", "模拟", "给定一个 0/1 矩阵表示细胞状态，按照康威生命游戏规则演化一步：活细胞周围有 2 或 3 个活细胞则存活，否则死亡；死细胞周围恰有 3 个活细胞则复活。输出演化后的矩阵。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出 n 行，每行 m 个 0 或 1 字符。",
     ["4 × 4 以内", "6 × 6 以内", "8 × 8 以内"], gen_game_of_life),
    # 枚举
    ("narcissistic_count", "水仙花数的个数", "基础算法", "枚举", "给定位数 d，求所有 d 位水仙花数的个数（各位数字的 d 次方之和等于它本身）。1 位数统计 1 到 9。",
     "一行一个整数 d。", "输出一个整数，表示个数。",
     ["d = 1", "d = 3", "d = 4"], gen_narcissistic_count),
    # 数组
    ("rotate_left", "数组循环左移", "程序设计入门", "数组", "给定一个长度为 n 的数组，将它循环左移 k 位后输出。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出移动后的数组，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 60"], gen_rotate_left),
    ("next_permutation", "下一个排列", "程序设计入门", "数组", "给定一个 1 到 n 的排列，输出按字典序的下一个排列；如果已经是最后一个排列，输出升序排列。",
     "第一行一个整数 n；第二行 n 个整数，表示一个排列。", "输出下一个排列，用空格分隔。",
     ["n = 4", "n = 6", "n = 8"], gen_next_permutation),
    # 动态规划（最大子段信息）
    ("max_subarray_info", "最大子段和与起点", "动态规划", "线性动态规划", "给定一个整数数组，求连续子数组的最大和，以及该子数组的起始下标（从 0 开始，若有多个取最靠左的）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出两个整数：最大和与起始下标，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_max_subarray_info),
    # 二叉树
    ("valid_bst", "验证二叉搜索树", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列，判断它是否满足二叉搜索树性质：左子树所有结点值小于根，右子树所有结点值大于根。",
     "第一行一个整数 n；第二行 n 个整数。", "是二叉搜索树输出 YES，否则输出 NO。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_valid_bst),
    # 贪心
    ("merge_intervals", "合并区间", "基础算法", "贪心", "给定 n 个闭区间，合并所有重叠或相邻的区间，输出合并后的区间个数以及按左端点排序的合并结果。",
     "第一行一个整数 n；接下来 n 行，每行两个整数 l 和 r。", "第一行输出合并后的区间个数；接下来每行输出一个合并后的区间。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 15", "1 ≤ n ≤ 30"], gen_merge_intervals),
    # ---------- 第六批：打印图形 ----------
    ("num_triangle", "打印数字直角三角形", "程序设计入门", "打印图形", "给定行数 n，输出一个 n 行的数字直角三角形：第 i 行依次输出 1 到 i，数字之间用一个空格分隔。",
     "一行一个整数 n。", "输出 n 行，第 i 行包含 1 到 i 的数字，用空格分隔。",
     ["1 ≤ n ≤ 3", "1 ≤ n ≤ 5", "1 ≤ n ≤ 8"], gen_num_triangle),
    ("hourglass", "打印沙漏", "程序设计入门", "打印图形", "给定沙漏的半高 n，输出一个由星号 * 组成的沙漏图形，共 2n-1 行：上半部分每行星号数依次减少 2，中间一行 1 个星号，下半部分再逐行增加 2。每行先用空格缩进使其居中，行末不要输出多余空格。",
     "一行一个整数 n，表示沙漏的半高。", "输出 2n-1 行，表示沙漏图形。",
     ["1 ≤ n ≤ 2", "1 ≤ n ≤ 3", "1 ≤ n ≤ 4"], gen_hourglass),
    ("parallelogram", "打印平行四边形", "程序设计入门", "打印图形", "给定行数 n，输出一个 n 行的平行四边形：第 i 行先输出 n-i 个空格，再输出 n 个星号 *。",
     "一行一个整数 n。", "输出 n 行，表示平行四边形。",
     ["2 ≤ n ≤ 3", "2 ≤ n ≤ 5", "3 ≤ n ≤ 6"], gen_parallelogram),
    ("checkerboard", "打印棋盘", "程序设计入门", "打印图形", "给定边长 n，输出一个 n 行 n 列的棋盘：左上角为星号 *，每个格子与上下左右相邻格子的符号不同，星号 * 与点 . 交替出现。",
     "一行一个整数 n。", "输出 n 行，每行 n 个字符，由 * 和 . 组成。",
     ["2 ≤ n ≤ 4", "3 ≤ n ≤ 6", "4 ≤ n ≤ 8"], gen_checkerboard),
    # ---------- 递推 ----------
    ("derangement", "错排方案数", "基础算法", "递推", "有 n 个元素的一个排列，若所有元素都不在原来的位置上，则称为错排。求 n 个元素的错排方案数。",
     "一行一个整数 n。", "输出一个整数，表示错排方案数。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 8", "1 ≤ n ≤ 10"], gen_derangement),
    ("tile_ways", "铺砖方案数", "基础算法", "递推", "有一个 2 行 n 列的矩形，用 1×2 的砖块铺满，砖块可以横放也可以竖放。求不同的铺法数量。",
     "一行一个整数 n。", "输出一个整数，表示铺法数量。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 20", "1 ≤ n ≤ 30"], gen_tile_ways),
    ("step_ways_mod", "爬楼梯方案数取模", "基础算法", "递推", "楼梯有 n 级台阶，每次可以走 1 级或 2 级。求走到第 n 级的走法数量对 1000000007 取模的结果。",
     "一行一个整数 n。", "输出一个整数，表示走法数量对 1000000007 取模的结果。",
     ["1 ≤ n ≤ 20", "1 ≤ n ≤ 50", "1 ≤ n ≤ 90"], gen_step_ways_mod),
    # ---------- 函数与递归 ----------
    ("hanoi_steps", "汉诺塔移动步骤", "程序设计入门", "函数与递归", "有 n 个圆盘放在柱子 A 上，要全部移动到柱子 C 上，柱子 B 可以借助。每次只能移动一个圆盘，且任何时刻大盘不能放在小盘上。输出一种最少步数的移动方案。",
     "一行一个整数 n。", "每行输出一步移动，格式为 源柱子->目标柱子（例如 A->B），共 2^n-1 行。",
     ["n = 1", "n = 2", "n = 3"], gen_hanoi_steps),
    ("recursive_max", "递归求数组最大值", "程序设计入门", "函数与递归", "使用递归的方式求一个数组中的最大值。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示数组最大值。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_recursive_max),
    # ---------- 前缀和与差分 ----------
    ("prefix_output", "输出前缀和数组", "基础算法", "前缀和与差分", "给定一个长度为 n 的整数数组 a，定义前缀和 p[i]=a[0]+a[1]+…+a[i]。输出前缀和数组。",
     "第一行一个整数 n；第二行 n 个整数。", "输出 n 个整数，表示前缀和数组，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 15"], gen_prefix_output),
    ("range_add_point_query", "区间加与单点查询", "基础算法", "前缀和与差分", "给定一个长度为 n 的数组，初始全为 0。执行 m 次操作，每次把下标区间 [l, r] 内的所有元素加上 v（下标从 1 开始）。最后进行 q 次单点查询。",
     "第一行两个整数 n 和 m；接下来 m 行，每行三个整数 l、r、v；接下来一行一个整数 q；接下来 q 行，每行一个下标。", "对每次查询输出一行，表示该下标处的值。",
     ["1 ≤ n ≤ 8，1 ≤ m ≤ 4", "1 ≤ n ≤ 30，1 ≤ m ≤ 10", "1 ≤ n ≤ 100，1 ≤ m ≤ 30"], gen_range_add_point_query),
    # ---------- 背包问题 ----------
    ("knapsack_min_weight", "达到目标价值的最小重量", "动态规划", "背包问题", "有 n 件物品，第 i 件物品重量为 w_i、价值为 v_i。从中选取若干件（每件最多选一次），使总价值至少为 V，求所需的最小总重量。数据保证可以做到。",
     "第一行两个整数 n 和 V；接下来 n 行，每行两个整数 w_i 和 v_i。", "输出一个整数，表示最小总重量。",
     ["1 ≤ n ≤ 5，V 不超过总价值", "1 ≤ n ≤ 10，V 不超过总价值", "1 ≤ n ≤ 15，V 不超过总价值"], gen_knapsack_min_weight),
    ("unbounded_ways", "完全背包方案数", "动态规划", "背包问题", "有 n 种物品和一个容量为 C 的背包，第 i 种物品重量为 w_i，每种物品可以选任意多件。求恰好装满背包的方案数（不考虑物品的选择顺序）。",
     "第一行两个整数 n 和 C；第二行 n 个正整数，表示每种物品的重量。", "输出一个整数，表示方案数。",
     ["1 ≤ n ≤ 3，1 ≤ C ≤ 20", "1 ≤ n ≤ 5，1 ≤ C ≤ 50", "1 ≤ n ≤ 8，1 ≤ C ≤ 100"], gen_unbounded_ways),
    # ---------- 深度优先搜索 ----------
    ("connected8", "八连通块数量", "搜索算法", "深度优先搜索", "给定 n 行 n 列的 0/1 网格，1 表示陆地。若两个陆地格在上下左右或斜对角方向相邻（八连通），则属于同一个连通块。求连通块的数量。",
     "第一行一个整数 n；接下来 n 行，每行 n 个 0 或 1 字符。", "输出一个整数，表示连通块数量。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 8", "1 ≤ n ≤ 12"], gen_connected8),
    ("climb_paths", "爬楼梯的所有方案", "搜索算法", "深度优先搜索", "楼梯有 n 级台阶，每次可以走 1 级或 2 级。按字典序输出走到第 n 级的所有走法，每种走法一行，依次输出每一步的级数，用空格分隔。",
     "一行一个整数 n。", "按字典序输出所有走法，每行一种，步数之间用空格分隔。",
     ["n = 4", "n = 5", "n = 6"], gen_climb_paths),
    # ---------- 广度优先搜索 ----------
    ("bfs_order", "无向图的广度优先遍历", "搜索算法", "广度优先搜索", "给定一个 n 个结点、m 条边的无向图（结点编号 0 到 n-1，保证连通），从 0 号结点开始进行广度优先遍历。访问一个结点时，按编号从小到大的顺序访问它的邻接点。输出遍历顺序。",
     "第一行两个整数 n 和 m；接下来 m 行，每行两个整数 u 和 v，表示一条无向边。", "输出 n 个整数，表示广度优先遍历顺序，用空格分隔。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 8", "1 ≤ n ≤ 12"], gen_bfs_order),
    ("shortest_path_count", "最短路径条数", "搜索算法", "广度优先搜索", "给定一个 n 行 m 列的 0/1 网格，0 表示可以通行，1 表示障碍。从左上角 (0,0) 出发，每次可以上下左右移动一格，求到达右下角 (n-1,m-1) 的不同最短路径条数。数据保证至少存在一条路径。",
     "第一行两个整数 n 和 m；接下来 n 行，每行 m 个 0 或 1 字符。", "输出一个整数，表示最短路径条数。",
     ["2 ≤ n, m ≤ 4", "2 ≤ n, m ≤ 5", "2 ≤ n, m ≤ 6"], gen_shortest_path_count),
    # ---------- 枚举 ----------
    ("coprime_pairs", "互质数对数量", "基础算法", "枚举", "给定一个正整数数组，统计有多少对下标 i<j 满足 a_i 与 a_j 互质（最大公约数为 1）。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示互质数对数量。",
     ["1 ≤ n ≤ 8，元素 ≤ 20", "1 ≤ n ≤ 15，元素 ≤ 20", "1 ≤ n ≤ 30，元素 ≤ 20"], gen_coprime_pairs),
    ("triangle_triples", "能组成三角形的三元组个数", "基础算法", "枚举", "给定一个正整数数组，统计有多少个下标三元组 i<j<k，使得 a_i、a_j、a_k 能够构成三角形（任意两边之和大于第三边）。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示三元组个数。",
     ["1 ≤ n ≤ 8，元素 ≤ 20", "1 ≤ n ≤ 15，元素 ≤ 20", "1 ≤ n ≤ 25，元素 ≤ 20"], gen_triangle_triples),
    # ---------- 链表 ----------
    ("list_add_two", "两个链表表示的数相加", "数据结构", "链表", "两个非负整数的各位数字分别按低位到高位的顺序存储在两个单链表中。求它们的和，并按低位到高位的顺序输出和的各位数字。",
     "第一行两个整数 n 和 m，分别表示两个数的位数；第二行 n 个数字，表示第一个数（低位在前）；第三行 m 个数字，表示第二个数（低位在前）。", "输出若干个数字，表示和的各位（低位在前），用空格分隔。",
     ["1 ≤ n, m ≤ 3", "1 ≤ n, m ≤ 8", "1 ≤ n, m ≤ 15"], gen_list_add_two),
    ("list_swap_pairs", "两两交换链表节点", "数据结构", "链表", "给定一个整数序列（视为单链表），将相邻的两个节点两两交换；如果节点个数为奇数，最后一个节点保持不动。输出交换后的序列。",
     "第一行一个整数 n；第二行 n 个整数。", "输出交换后的序列，用空格分隔。",
     ["1 ≤ n ≤ 6", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_list_swap_pairs),
    ("list_unique_keep", "无序链表去重", "数据结构", "链表", "给定一个整数序列（视为单链表），删除其中重复出现的节点，只保留每个值第一次出现的节点。输出剩余的序列。",
     "第一行一个整数 n；第二行 n 个整数。", "输出去重后的序列，用空格分隔。",
     ["1 ≤ n ≤ 8", "1 ≤ n ≤ 15", "1 ≤ n ≤ 30"], gen_list_unique_keep),
    # ---------- 输入和输出 ----------
    ("echo_string", "原样输出字符串", "程序设计入门", "输入和输出", "给定一个只包含小写字母的字符串，将它原样输出。",
     "一行一个字符串。", "输出这个字符串。",
     ["长度 = 5", "长度 = 20", "长度 = 50"], gen_echo_string),
    ("int_and_string", "同时输出整数和字符串", "程序设计入门", "输入和输出", "输入一个整数和一个单词，将它们输出在同一行，用一个空格分隔。",
     "第一行一个整数 n；第二行一个只包含小写字母的单词。", "输出一行，包含这个整数和这个单词，用一个空格分隔。",
     ["-1000 ≤ n ≤ 1000，单词长度 = 3", "-1000 ≤ n ≤ 1000，单词长度 = 5", "-1000 ≤ n ≤ 1000，单词长度 = 8"], gen_int_and_string),
    # ---------- 字符串处理 ----------
    ("capitalize_words", "单词首字母大写", "字符串算法", "字符串处理", "给定一行由小写字母单词组成的句子，单词之间用一个空格分隔。将每个单词的首字母改为大写后输出。",
     "一行一个句子。", "输出处理后的句子。",
     ["单词数 ≤ 3", "单词数 ≤ 6", "单词数 ≤ 10"], gen_capitalize_words),
    ("remove_spaces", "删除所有空格", "字符串算法", "字符串处理", "给定一行由小写字母单词组成的句子，单词之间用一个空格分隔。删除其中所有空格后输出。",
     "一行一个句子。", "输出删除空格后的字符串。",
     ["单词数 ≤ 3", "单词数 ≤ 8", "单词数 ≤ 15"], gen_remove_spaces),
    ("run_length_decode", "解压字符串", "字符串算法", "字符串处理", "字符串按「字符+连续出现次数」的形式压缩，例如 aaabbc 压缩为 a3b2c1。给定一个压缩后的字符串，还原出原始字符串。",
     "一行一个压缩字符串，只包含小写字母 a、b、c 和数字。", "输出还原后的字符串。",
     ["原串长度 ≤ 9", "原串长度 ≤ 24", "原串长度 ≤ 45"], gen_run_length_decode),
    ("is_subsequence", "判断子序列", "字符串算法", "字符串处理", "给定两个只包含 a、b 的字符串 s 和 t，判断 s 是否为 t 的子序列。子序列指从 t 中删除若干字符（可以不删除）后能得到 s，字符相对顺序不变。",
     "第一行一个字符串 s；第二行一个字符串 t。", "是子序列输出 YES，否则输出 NO。",
     ["长度 ≤ 8", "长度 ≤ 16", "长度 ≤ 30"], gen_is_subsequence),
    ("caesar_cipher", "凯撒密码", "字符串算法", "字符串处理", "给定一个偏移量 k 和一个只包含小写字母的字符串，将每个字母向后移动 k 位（超出 z 后从 a 继续），输出加密后的字符串。",
     "第一行一个整数 k（1 ≤ k ≤ 25）；第二行一个字符串。", "输出加密后的字符串。",
     ["长度 ≤ 8", "长度 ≤ 20", "长度 ≤ 40"], gen_caesar_cipher),
    # ---------- 二分查找 ----------
    ("search_range", "目标值的第一个和最后一个位置", "基础算法", "二分查找", "给定一个非降序数组和一个目标值 target（保证 target 在数组中存在），求 target 第一次和最后一次出现的下标（从 0 开始）。",
     "第一行两个整数 n 和 target；第二行 n 个非降序整数。", "输出两个整数：第一个下标和最后一个下标，用空格分隔。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 80"], gen_search_range),
    # ---------- 二叉树 ----------
    ("tree_max_value", "二叉树的最大值", "数据结构", "二叉树", "给定一棵完全二叉树的层序序列（第 i 个结点编号为 i，根为 1 号），求所有结点值中的最大值。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示最大值。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_tree_max_value),
    ("tree_depth_sum", "所有结点深度之和", "数据结构", "二叉树", "给定一棵完全二叉树的结点数 n（结点按层序编号，根为 1 号），根结点的深度为 0。求所有结点深度之和。",
     "一行一个整数 n。", "输出一个整数，表示所有结点深度之和。",
     ["1 ≤ n ≤ 7", "1 ≤ n ≤ 15", "1 ≤ n ≤ 31"], gen_tree_depth_sum),
    # ---------- 数组 ----------
    ("array_median", "数组的中位数", "程序设计入门", "数组", "给定一个长度为奇数 n 的整数数组，求它的中位数，即排序后位于正中间的元素。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示中位数。",
     ["n = 5", "n = 9", "n = 15"], gen_array_median),
    ("array_span", "数组的极差", "程序设计入门", "数组", "给定一个整数数组，求它的极差，即最大值与最小值之差。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示极差。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_array_span),
    ("count_negative", "统计负数个数", "程序设计入门", "数组", "给定一个整数数组，统计其中严格小于 0 的元素个数。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示负数个数。",
     ["1 ≤ n ≤ 8", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_count_negative),
    ("second_min", "数组的第二小值", "程序设计入门", "数组", "给定一个长度为 n 且元素互不相同的整数数组，求第二小的元素。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示第二小元素。",
     ["2 ≤ n ≤ 3", "2 ≤ n ≤ 10", "2 ≤ n ≤ 30"], gen_second_min),
    ("square_sum", "数组平方和", "程序设计入门", "数组", "给定一个正整数数组，求所有元素平方之和。",
     "第一行一个整数 n；第二行 n 个正整数。", "输出一个整数，表示平方和。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_square_sum),
    ("max_index", "最大值第一次出现的下标", "程序设计入门", "数组", "给定一个整数数组，求最大值第一次出现的下标（从 0 开始）。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示下标。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_max_index),
    ("count_greater", "统计严格大于 k 的元素个数", "程序设计入门", "数组", "给定一个整数数组和一个整数 k，统计数组中严格大于 k 的元素个数。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示个数。",
     ["1 ≤ n ≤ 8", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_count_greater),
    ("abs_sum", "数组绝对值之和", "程序设计入门", "数组", "给定一个整数数组，求所有元素绝对值之和。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示绝对值之和。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_abs_sum),
    ("adjacent_diff_sum", "相邻元素差值绝对值之和", "程序设计入门", "数组", "给定一个整数数组，求所有相邻两个元素之差的绝对值之和，即 |a_1-a_0|+|a_2-a_1|+…。",
     "第一行一个整数 n；第二行 n 个整数。", "输出一个整数，表示相邻差值绝对值之和。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 20", "1 ≤ n ≤ 50"], gen_adjacent_diff_sum),
    # ---------- 循环结构 ----------
    ("odd_sum", "1 到 n 奇数之和", "程序设计入门", "循环结构", "给定一个正整数 n，计算 1 到 n 之间所有奇数之和。",
     "一行一个整数 n。", "输出一个整数，表示奇数之和。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_odd_sum),
    ("product_digits", "各位数字之积", "程序设计入门", "循环结构", "给定一个非负整数 n，求它各位数字的乘积。",
     "一行一个整数 n。", "输出一个整数，表示各位数字之积。",
     ["0 ≤ n ≤ 100", "0 ≤ n ≤ 10^4", "0 ≤ n ≤ 10^9"], gen_product_digits),
    ("multiples_sum", "3 或 5 的倍数之和", "程序设计入门", "循环结构", "给定一个正整数 n，求 1 到 n 之间所有是 3 的倍数或是 5 的倍数的整数之和。",
     "一行一个整数 n。", "输出一个整数，表示这些倍数之和。",
     ["1 ≤ n ≤ 20", "1 ≤ n ≤ 100", "1 ≤ n ≤ 1000"], gen_multiples_sum),
    ("print_1_to_n", "输出 1 到 n", "程序设计入门", "循环结构", "给定一个正整数 n，按从小到大的顺序输出 1 到 n，每个数占一行。",
     "一行一个整数 n。", "输出 n 行，每行一个整数，依次为 1 到 n。",
     ["1 ≤ n ≤ 5", "1 ≤ n ≤ 10", "1 ≤ n ≤ 20"], gen_print_1_to_n),
    # ---------- 条件分支 ----------
    ("compare_two", "比较两个整数的大小", "程序设计入门", "条件分支", "给定两个整数 a 和 b，比较它们的大小。",
     "一行两个整数 a 和 b。", "若 a 大于 b 输出 >，若 a 小于 b 输出 <，若相等输出 =。",
     ["|a|, |b| ≤ 100", "|a|, |b| ≤ 1000", "|a|, |b| ≤ 10^5"], gen_compare_two),
    ("max_of_four", "四个数中的最大值", "程序设计入门", "条件分支", "给定四个整数，输出其中的最大值。",
     "一行四个整数。", "输出一个整数，表示最大值。",
     ["|数| ≤ 100", "|数| ≤ 10^4", "|数| ≤ 10^6"], gen_max_of_four),
    ("sign_function", "符号函数", "程序设计入门", "条件分支", "给定一个整数 n，输出它的符号：大于 0 输出 1，等于 0 输出 0，小于 0 输出 -1。",
     "一行一个整数 n。", "输出 1、0 或 -1。",
     ["|n| ≤ 100", "|n| ≤ 1000", "|n| ≤ 10^5"], gen_sign_function),
    ("feb_days", "某年二月的天数", "程序设计入门", "条件分支", "给定一个年份，输出这一年的二月有多少天。闰年的二月有 29 天，平年有 28 天。",
     "一行一个整数 year。", "输出 28 或 29。",
     ["1900 ≤ year ≤ 2000", "1900 ≤ year ≤ 2100", "1600 ≤ year ≤ 2400"], gen_feb_days),
    # ---------- 数论 ----------
    ("is_coprime", "判断互质", "数学", "数论", "给定两个正整数 a 和 b，判断它们是否互质（最大公约数为 1）。",
     "一行两个正整数 a 和 b。", "互质输出 YES，否则输出 NO。",
     ["1 ≤ a, b ≤ 50", "1 ≤ a, b ≤ 500", "1 ≤ a, b ≤ 10^6"], gen_is_coprime),
    ("next_prime", "下一个素数", "数学", "数论", "给定一个不小于 2 的整数 n，求严格大于 n 的最小素数。",
     "一行一个整数 n。", "输出一个整数，表示严格大于 n 的最小素数。",
     ["2 ≤ n ≤ 50", "2 ≤ n ≤ 1000", "2 ≤ n ≤ 10^6"], gen_next_prime),
    ("sum_primes_range", "区间内素数之和", "数学", "数论", "给定两个整数 l 和 r（2 ≤ l ≤ r），求区间 [l, r] 内所有素数之和。",
     "一行两个整数 l 和 r。", "输出一个整数，表示区间内素数之和。",
     ["2 ≤ l ≤ r ≤ 100", "2 ≤ l ≤ r ≤ 1000", "2 ≤ l ≤ r ≤ 10^4"], gen_sum_primes_range),
    # ---------- 进制与位运算 ----------
    ("lowest_bit", "最低位的 1", "数学", "进制与位运算", "给定一个正整数 n，求它二进制表示中最低位的 1 所代表的数值。",
     "一行一个整数 n。", "输出一个整数，表示最低位 1 对应的数值。",
     ["1 ≤ n ≤ 255", "1 ≤ n ≤ 10^6", "1 ≤ n ≤ 10^9"], gen_lowest_bit),
    # ---------- 排序 ----------
    ("kth_largest", "第 k 大的元素", "基础算法", "排序", "给定一个整数数组和一个整数 k，求数组中第 k 大的元素（相同元素分别计数）。",
     "第一行两个整数 n 和 k；第二行 n 个整数。", "输出一个整数，表示第 k 大的元素。",
     ["1 ≤ n ≤ 10", "1 ≤ n ≤ 30", "1 ≤ n ≤ 100"], gen_kth_largest),
]


COMPLEXITY = {
    "num_triangle": "O(n^2)",
    "hourglass": "O(n^2)",
    "parallelogram": "O(n^2)",
    "checkerboard": "O(n^2)",
    "derangement": "O(n)",
    "tile_ways": "O(n)",
    "step_ways_mod": "O(n)",
    "hanoi_steps": "O(2^n)",
    "recursive_max": "O(n)",
    "prefix_output": "O(n)",
    "range_add_point_query": "O(n + m + q)",
    "knapsack_min_weight": "O(n·V)",
    "unbounded_ways": "O(n·C)",
    "connected8": "O(n^2)",
    "climb_paths": "O(2^n·n)",
    "bfs_order": "O(n + m)",
    "shortest_path_count": "O(n·m)",
    "coprime_pairs": "O(n^2·log A)",
    "triangle_triples": "O(n^3)",
    "list_add_two": "O(max(n, m))",
    "list_swap_pairs": "O(n)",
    "list_unique_keep": "O(n)",
    "echo_string": "O(L)",
    "int_and_string": "O(L)",
    "capitalize_words": "O(L)",
    "remove_spaces": "O(L)",
    "run_length_decode": "O(L)",
    "is_subsequence": "O(L)",
    "caesar_cipher": "O(L)",
    "search_range": "O(log n)",
    "tree_max_value": "O(n)",
    "tree_depth_sum": "O(n·log n)",
    "array_median": "O(n log n)",
    "array_span": "O(n)",
    "count_negative": "O(n)",
    "second_min": "O(n)",
    "square_sum": "O(n)",
    "max_index": "O(n)",
    "count_greater": "O(n)",
    "abs_sum": "O(n)",
    "adjacent_diff_sum": "O(n)",
    "odd_sum": "O(n)",
    "product_digits": "O(log n)",
    "multiples_sum": "O(n)",
    "print_1_to_n": "O(n)",
    "compare_two": "O(1)",
    "max_of_four": "O(1)",
    "sign_function": "O(1)",
    "feb_days": "O(1)",
    "is_coprime": "O(log min(a, b))",
    "next_prime": "O(g·√n)，g 为素数间隔",
    "sum_primes_range": "O(r log log r)",
    "lowest_bit": "O(1)",
    "kth_largest": "O(n log n)",
}


def write_problem(output: Path, slug: str, payload):
    directory = output / slug
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "meta.json").write_text(
        json.dumps(payload["meta"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (directory / "statement.md").write_text(payload["statement"], encoding="utf-8")
    tests_dir = directory / "tests"
    tests_dir.mkdir(exist_ok=True)
    for old in tests_dir.iterdir():
        if old.is_file():
            old.unlink()
    for index, (test_input, test_output) in enumerate(payload["tests"], start=1):
        (tests_dir / f"{index:03d}.in").write_text(test_input, encoding="utf-8")
        (tests_dir / f"{index:03d}.out").write_text(test_output, encoding="utf-8")


def build_tests(gen, level, key):
    seed = zlib.crc32(f"{key}-{level}".encode("utf-8"))
    rng = random.Random(seed)
    tests = []
    seen = set()
    attempts = 0
    while len(tests) < TEST_COUNT and attempts < TEST_COUNT * 20:
        attempts += 1
        text, answer = gen(level, rng)
        if text in seen:
            continue
        seen.add(text)
        tests.append((text, answer))
    # 参数组合较少的题型（如只输入一个 n）允许重复用例补足数量
    base = list(tests)
    while len(tests) < TEST_COUNT and base:
        tests.append(base[len(tests) % len(base)])
    return tests


def main():
    parser = argparse.ArgumentParser(description="生成自建中文基础题")
    parser.add_argument("--output", default="data/problems-basic-186")
    parser.add_argument("--start", type=int, default=300001)
    parser.add_argument("--keys", default="", help="只生成指定题型，逗号分隔的 key")
    args = parser.parse_args()

    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)

    families = FAMILIES
    if args.keys.strip():
        wanted = {key.strip() for key in args.keys.split(",") if key.strip()}
        families = [family for family in FAMILIES if family[0] in wanted]
        missing = wanted - {family[0] for family in families}
        if missing:
            raise RuntimeError(f"未知题型: {', '.join(sorted(missing))}")

    count = 0
    for family in families:
        key, title, category, subcategory, desc, input_format, output_format, constraints, gen = family
        for level in range(3):
            tests = build_tests(gen, level, key)
            if len(tests) < TEST_COUNT:
                raise RuntimeError(f"{key} 第 {level} 级测试数据不足：{len(tests)}")
            problem_no = args.start + count
            samples = [
                {"input": text, "output": answer, "explanation": ""}
                for text, answer in tests[:3]
            ]
            meta = {
                "problemNo": problem_no,
                "title": f"{title}（{LEVEL_NAMES[level]}）",
                "difficulty": LEVEL_DIFFICULTY[level],
                "category": category,
                "subcategory": subcategory,
                "inputFormat": input_format,
                "outputFormat": output_format,
                "constraints": constraints[level],
                "expectedComplexity": COMPLEXITY.get(key),
                "status": "PUBLISHED",
                "timeLimitMs": 1000,
                "memoryLimitMb": 256,
                "source": "自制基础题库",
                "license": "CC BY-SA 4.0",
                "sourceUrl": None,
                "tags": [area for area in (category, subcategory) if area] + ["基础题"],
                "samples": samples,
                "templates": TEMPLATES,
                "testCount": len(tests),
            }
            statement = f"{desc}\n"
            write_problem(output, f"basic-{problem_no}", {"meta": meta, "statement": statement, "tests": tests})
            count += 1
        print(f"{title}: 3 道完成")

    print(f"完成：共生成 {count} 道题，输出目录 {output.resolve()}")


if __name__ == "__main__":
    main()
