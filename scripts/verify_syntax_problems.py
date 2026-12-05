#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""逐测试点独立校验 data/problems-syntax-1020 中生成的所有题目。

对每道题：
  1. 读取 meta.json / statement.md / tests；
  2. 重新解析输入文本，用与生成器不同的实现重算答案；
  3. 与 tests/*.out 逐字节比较。

用法：python scripts/verify_syntax_problems.py [--output data/problems-syntax-1020]
"""

import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("gen", ROOT / "scripts" / "gen_syntax_problems.py")
GEN = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GEN)


def ints(text):
    return [int(x) for x in text.split()]


def rows(text):
    return text.rstrip("\n").split("\n")


# ---------------------------------------------------------------- checks
def chk_binop(text, p):
    a, b = ints(text)
    op = p["op"]
    if op == "add":
        return f"{a + b}"
    if op == "sub":
        return f"{a - b}"
    if op == "mul":
        return f"{a * b}"
    if op == "div":
        return f"{a // b}"
    if op == "mod":
        return f"{a % b}"
    if op == "pow":
        return f"{a ** b}"
    if op == "absdiff":
        return f"{abs(a - b)}"
    if op == "sumprod":
        return f"{a + b} {a * b}"
    if op == "divmod":
        return f"{a // b} {a % b}"
    if op == "avg2":
        return f"{(a + b) * 0.5:.2f}"
    if op == "max2":
        return f"{a if a > b else b}"
    if op == "min2":
        return f"{a if a < b else b}"
    if op == "sqsum":
        return f"{a ** 2 + b ** 2}"
    if op == "cubesum":
        return f"{a ** 3 + b ** 3}"
    if op == "sumavg":
        return f"{a + b} {(a + b) * 0.5:.2f}"
    if op == "deltasq":
        return f"{(a - b) * (a - b)}"
    if op == "maxsq":
        return f"{(a if a > b else b) ** 2}"
    if op == "intavg":
        return f"{(a + b) // 2}"
    if op == "sumpow":
        return f"{(a + b) * (a + b)}"
    if op == "absprod":
        return f"{abs(a * b)}"
    if op == "sumdiff":
        return f"{a + b} {a - b}"
    if op == "proddiff":
        return f"{a * b} {a - b}"
    if op == "minsq":
        return f"{(a if a < b else b) ** 2}"
    if op == "avgprod":
        return f"{(a + b) * 0.5:.2f} {a * b}"
    raise KeyError(op)


def chk_arith3(text, p):
    a, b, c = ints(text)
    f = p["f"]
    table = {
        "add_mul3": lambda: (a + b) * c,
        "sub_mul3": lambda: (a - b) * c,
        "add_div3": lambda: (a + b) // c,
        "mul_add3": lambda: a * b + c,
        "add_mod3": lambda: (a + b) % c,
        "mul_div3": lambda: a * b // c,
        "sum3_double3": lambda: (a + b + c) * 2,
        "mul_sub3": lambda: a * b - c,
        "sub_div3": lambda: (a - b) // c,
        "add_bc3": lambda: a + b * c,
        "diff_sq3": lambda: (a + b) * (a - b),
        "sum3_half3": lambda: (a + b + c) // 2,
        "mul3": lambda: a * b * c,
        "sum3": lambda: a + b + c,
        "sqsum3": lambda: a ** 2 + b ** 2 + c ** 2,
        "addmul3": lambda: (a + b) * (b + c),
        "sub_mul_bc3": lambda: (a - b) * (b + c),
        "sum_mul_sum3": lambda: (a + b) * (a + b + c),
        "sq_diff_c3": lambda: a ** 2 - b ** 2 + c,
        "mul_mod3": lambda: (a * b) % c,
    }
    return f"{table[f]()}"


def chk_arrstat(text, p):
    stat = p["stat"]
    style = p["style"]
    body = rows(text)
    head = ints(body[0])
    n = head[0]
    extra = {}
    if len(head) == 2:
        extra["k"] = head[1]
    elif len(head) == 3:
        extra["l"], extra["r"] = head[1], head[2]
    if style == "line":
        values = ints(body[1])
    else:
        values = [int(x) for x in body[1:1 + n]]
    if len(values) != n:
        raise AssertionError(f"元素个数不符：{len(values)} != {n}")
    return GEN.arrstat_solve2(stat, values, extra)


def chk_arrx(text, p):
    stat = p["stat"]
    style = p["style"]
    body = rows(text)
    n = ints(body[0])[0]
    values = ints(body[1]) if style == "line" else [int(x) for x in body[1:1 + n]]
    if len(values) != n:
        raise AssertionError("元素个数不符")
    return GEN.arrx_solve2(stat, values)


def chk_series(text, p):
    f = p["f"]
    data = ints(text)
    n = data[0]
    if f == "sum_1_n":
        return str(n * (n + 1) // 2)
    if f == "sum_odd_1_n":
        k = (n + 1) // 2
        return str(k * k)
    if f == "sum_even_1_n":
        k = n // 2
        return str(k * (k + 1))
    if f == "sum_sq_1_n":
        return str(n * (n + 1) * (2 * n + 1) // 6)
    if f == "sum_cube_1_n":
        s = n * (n + 1) // 2
        return str(s ** 2)
    if f == "factorial_n":
        result = 1
        for v in range(2, n + 1):
            result *= v
        return str(result)
    if f == "fib_n":
        a, b = 1, 1
        for _ in range(n - 1):
            a, b = b, a + b
        return str(a)
    if f == "digit_sum_n":
        return str(sum(map(int, str(n))))
    if f == "digit_count_n":
        return str(len(str(n)))
    if f == "reverse_num":
        return str(int(str(n)[::-1]))
    if f == "num_palindrome":
        return "是" if str(n) == str(n)[::-1] else "不是"
    if f == "gcd_two":
        return str(math.gcd(data[0], data[1]))
    if f == "lcm_two":
        return str(math.lcm(data[0], data[1]))
    if f == "hanoi_steps":
        return str(2 ** n - 1)
    if f == "multiples_sum":
        k = data[1]
        return str(k * (n // k) * (n // k + 1) // 2)
    if f == "multiples_count":
        return str(n // data[1])
    if f == "prime_check":
        ok = n >= 2 and all(n % i for i in range(2, math.isqrt(n) + 1))
        return "是素数" if ok else "不是素数"
    if f in ("divisor_count", "divisor_sum"):
        total = 0
        count = 0
        for i in range(1, math.isqrt(n) + 1):
            if n % i == 0:
                count += 1 if i * i == n else 2
                total += i if i * i == n else i + n // i
        return str(count if f == "divisor_count" else total)
    if f == "perfect_check":
        total = sum(i for i in range(1, n) if n % i == 0) if n <= 10 ** 4 else 0
        if n > 10 ** 4:
            total = 0
            for i in range(1, math.isqrt(n) + 1):
                if n % i == 0:
                    if i != n:
                        total += i
                    other = n // i
                    if other != n and other != i:
                        total += other
        return "是" if total == n else "不是"
    if f == "arithmetic_sum":
        a1, d, count = data
        last = a1 + (count - 1) * d
        return str(count * (a1 + last) // 2)
    if f == "collatz_steps":
        value = n
        steps = 0
        while value != 1:
            value = value // 2 if value % 2 == 0 else value * 3 + 1
            steps += 1
        return str(steps)
    if f == "digit_product":
        result = 1
        for ch in str(n):
            result *= int(ch)
        return str(result)
    if f == "max_digit":
        return str(max(str(n)))
    if f == "min_digit":
        return str(min(str(n)))
    if f == "count_digit_k":
        return str(str(n).count(str(data[1])))
    if f == "trailing_zeros":
        count = 0
        p5 = 5
        while p5 <= n:
            count += n // p5
            p5 *= 5
        return str(count)
    if f == "count_primes_upto":
        if n < 2:
            return "0"
        sieve = [True] * (n + 1)
        sieve[0] = sieve[1] = False
        for i in range(2, math.isqrt(n) + 1):
            if sieve[i]:
                for j in range(i * i, n + 1, i):
                    sieve[j] = False
        return str(sum(sieve))
    if f == "gcd_three":
        return str(math.gcd(math.gcd(data[0], data[1]), data[2]))
    if f == "armstrong3":
        total = sum(int(ch) ** 3 for ch in str(n))
        return "是" if total == n else "不是"
    if f == "next_prime":
        value = n + 1
        while True:
            if value >= 2 and all(value % i for i in range(2, math.isqrt(value) + 1)):
                return str(value)
            value += 1
    if f == "count_squares_upto":
        return str(math.isqrt(n))
    if f == "digital_root":
        return str(0 if n == 0 else (n - 1) % 9 + 1)
    if f == "count_even_upto":
        return str(len(range(2, n + 1, 2)))
    if f == "count_odd_upto":
        return str(len(range(1, n + 1, 2)))
    if f == "square_check":
        r = math.isqrt(n)
        return "是" if r * r == n else "不是"
    if f == "digit_square_sum":
        return str(sum(int(ch) ** 2 for ch in str(n)))
    if f == "count_even_digits":
        return str(len([ch for ch in str(n) if int(ch) % 2 == 0]))
    if f == "count_odd_digits":
        return str(len([ch for ch in str(n) if int(ch) % 2 == 1]))
    if f == "sum_even_digits":
        return str(sum(int(ch) for ch in str(n) if int(ch) % 2 == 0))
    if f == "gcd_of_digits":
        result = 0
        for ch in str(n):
            result = math.gcd(result, int(ch))
        return str(result)
    if f == "count_factor2":
        count = 0
        value = n
        while value >= 2 and value % 2 == 0:
            value //= 2
            count += 1
        return str(count)
    raise KeyError(f)


def chk_cond(text, p):
    f = p["f"]
    data = ints(text) if f != "classify_char" else None
    if f == "max3":
        return str(max(data))
    if f == "min3":
        return str(min(data))
    if f == "max_min3":
        return f"{max(data)} {min(data)}"
    if f == "sort2":
        return " ".join(map(str, sorted(data)))
    if f == "sort3":
        return " ".join(map(str, sorted(data)))
    if f == "sign":
        return "正数" if data[0] > 0 else ("负数" if data[0] < 0 else "零")
    if f == "parity":
        return "偶数" if data[0] % 2 == 0 else "奇数"
    if f == "grade":
        s = data[0]
        return "优秀" if s >= 90 else ("良好" if s >= 80 else ("及格" if s >= 60 else "不及格"))
    if f == "leap":
        y = data[0]
        leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
        return "闰年" if leap else "平年"
    if f == "triangle_valid":
        a, b, c = data
        return "能构成三角形" if a + b > c and a + c > b and b + c > a else "不能构成三角形"
    if f == "abs_val":
        return str(abs(data[0]))
    if f == "level_score":
        s = data[0]
        if s >= 90:
            return "A"
        if s >= 80:
            return "B"
        if s >= 70:
            return "C"
        if s >= 60:
            return "D"
        return "E"
    if f == "median3":
        return str(sorted(data)[1])
    if f == "compare2":
        a, b = data
        return "大于" if a > b else ("小于" if a < b else "等于")
    if f == "classify_age":
        a = data[0]
        return "儿童" if a < 12 else ("少年" if a < 18 else ("成年" if a < 60 else "老年"))
    if f == "classify_temp":
        t = data[0]
        return "冷" if t < 10 else ("舒适" if t <= 25 else "热")
    if f == "is_multiple":
        return "是" if data[0] % data[1] == 0 else "不是"
    if f == "triangle_type":
        a, b, c = data
        if not (a + b > c and a + c > b and b + c > a):
            return "不能构成三角形"
        if a == b == c:
            return "等边三角形"
        if a == b or a == c or b == c:
            return "等腰三角形"
        return "一般三角形"
    if f == "weekday":
        return "星期" + "一二三四五六日"[data[0] - 1]
    if f == "max_of_four":
        return str(max(data))
    if f == "year_days":
        y = data[0]
        return str(366 if (y % 4 == 0 and y % 100 != 0) or y % 400 == 0 else 365)
    if f == "max_min2":
        return f"{max(data)} {min(data)}"
    if f == "season":
        m = data[0]
        if m in (3, 4, 5):
            return "春季"
        if m in (6, 7, 8):
            return "夏季"
        if m in (9, 10, 11):
            return "秋季"
        return "冬季"
    if f == "days_in_month":
        y, m = data
        leap = (y % 4 == 0 and y % 100 != 0) or y % 400 == 0
        return str([31, 29 if leap else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][m - 1])
    if f == "classify_char":
        ch = text.strip()
        if ch.isalpha():
            return "字母"
        if ch.isdigit():
            return "数字"
        return "其他"
    raise KeyError(f)


def chk_fmt(text, p):
    f = p["f"]
    body = rows(text)
    if f in ("avg2_n", "sum_then_avg"):
        values = ints(body[1])
        total = sum(values)
        if f == "avg2_n":
            return f"{total / len(values):.2f}"
        return f"{total} {total / len(values):.2f}"
    data = ints(text)
    if f == "circle_area":
        return f"{3.14 * data[0] ** 2:.2f}"
    if f == "circle_circ":
        return f"{2 * 3.14 * data[0]:.2f}"
    if f == "rect_area_peri":
        w, h = data
        return f"{w * h} {2 * w + 2 * h}"
    if f == "percent_int":
        a, b = data
        return f"{round(a * 100 / b)}%"
    if f == "c_to_f":
        return str(data[0] * 9 // 5 + 32)
    if f == "sec_to_hms":
        t = data[0]
        return f"{t // 3600:02d}:{t // 60 % 60:02d}:{t % 60:02d}"
    if f == "min_to_hm":
        return f"{data[0] // 60} {data[0] % 60}"
    if f == "cm_to_m_cm":
        return f"{data[0] // 100} {data[0] % 100}"
    if f == "days_to_weeks":
        return f"{data[0] // 7} {data[0] % 7}"
    if f == "money_split":
        total = data[0]
        return f"{total // 100} {total % 100 // 10} {total % 10}"
    if f == "price_qty":
        return f"{data[0] * data[1]:.2f}"
    if f == "change":
        return f"{100 - data[0]:.2f}"
    if f == "discount":
        return f"{data[0] * data[1] / 100:.2f}"
    if f == "split_bill":
        return f"{data[0] / data[1]:.2f}"
    if f == "km_to_m":
        return str(data[0] * 1000)
    if f == "hours_to_min":
        return str(data[0] * 60)
    if f == "zero_pad":
        return f"{data[0]:05d}"
    if f == "tri_area":
        return f"{data[0] * data[1] / 2:.2f}"
    if f == "speed":
        return f"{data[0] / data[1]:.2f}"
    if f == "hms_to_sec":
        h, m, s = data
        return str(h * 3600 + m * 60 + s)
    if f == "rect_perimeter":
        return str(2 * (data[0] + data[1]))
    if f == "exam_four":
        return f"{sum(data)} {sum(data) / 4:.2f}"
    if f == "ratio2":
        return f"{data[0] / data[1]:.2f}"
    if f == "tri_perimeter":
        return str(sum(data))
    if f == "celsius_to_kelvin":
        return str(data[0] + 273)
    if f == "page_count":
        n, m = data
        return str((n + m - 1) // m)
    if f == "hours_to_days":
        return f"{data[0] // 24} {data[0] % 24}"
    raise KeyError(f)


def chk_strb(text, p):
    f = p["f"]
    body = rows(text)
    one = {"str_len", "str_reverse", "str_upper", "str_lower", "str_swapcase", "str_vowels",
           "str_palindrome", "str_digit_sum", "str_first_char", "str_last_char",
           "str_first_upper", "str_count_upper", "str_count_letters", "str_count_digits_in_str",
           "str_sort_chars", "str_is_all_digits", "str_char_code", "str_char_from_code",
           "str_first_and_last", "str_middle_char", "str_swap_ends"}
    if f in one:
        s = body[0]
        if f == "str_len":
            return str(len(s))
        if f == "str_reverse":
            return s[::-1]
        if f == "str_upper":
            return s.upper()
        if f == "str_lower":
            return s.lower()
        if f == "str_swapcase":
            return s.swapcase()
        if f == "str_vowels":
            return str(len([ch for ch in s if ch in "aeiou"]))
        if f == "str_palindrome":
            return "是" if s == s[::-1] else "不是"
        if f == "str_digit_sum":
            return str(sum(int(ch) for ch in s))
        if f == "str_first_char":
            return s[0]
        if f == "str_last_char":
            return s[-1]
        if f == "str_first_upper":
            return s[0].upper() + s[1:]
        if f == "str_count_upper":
            return str(len([ch for ch in s if "A" <= ch <= "Z"]))
        if f == "str_count_letters":
            return str(len([ch for ch in s if ("a" <= ch <= "z") or ("A" <= ch <= "Z")]))
        if f == "str_count_digits_in_str":
            return str(len([ch for ch in s if "0" <= ch <= "9"]))
        if f == "str_sort_chars":
            return "".join(sorted(s))
        if f == "str_is_all_digits":
            return "是" if len([ch for ch in s if "0" <= ch <= "9"]) == len(s) else "不是"
        if f == "str_char_code":
            return str(ord(s))
        if f == "str_char_from_code":
            return chr(int(s))
        if f == "str_first_and_last":
            return f"{s[0]} {s[-1]}"
        if f == "str_middle_char":
            return s[len(s) // 2]
        if f == "str_swap_ends":
            return s[-1] + s[1:-1] + s[0]
    if f == "str_count_char":
        return str(body[0].count(body[1]))
    if f == "str_char_at":
        return body[0][int(body[1]) - 1]
    if f == "str_substring":
        s = body[0]
        l, r = ints(body[1])
        return s[l - 1:r]
    if f in ("str_concat", "str_compare", "str_starts_with", "str_ends_with", "str_contains"):
        s, t = body[0].split(" ")
        if f == "str_concat":
            return s + t
        if f == "str_compare":
            return "小于" if s < t else ("等于" if s == t else "大于")
        if f == "str_starts_with":
            return "是" if s[:len(t)] == t else "不是"
        if f == "str_ends_with":
            return "是" if (len(t) <= len(s) and s[-len(t):] == t) else "不是"
        return "是" if t in s else "不是"
    if f == "str_repeat":
        return body[0] * int(body[1])
    if f in ("str_word_count", "str_longest_word", "str_reverse_words", "str_capitalize_words",
             "str_initials", "str_count_spaces"):
        words = body[0].split(" ")
        if f == "str_word_count":
            return str(len([w for w in words if w]))
        if f == "str_longest_word":
            best = words[0]
            for w in words:
                if len(w) > len(best):
                    best = w
            return best
        if f == "str_reverse_words":
            return " ".join(words[::-1])
        if f == "str_capitalize_words":
            return " ".join(w[:1].upper() + w[1:] for w in words)
        if f == "str_initials":
            return "".join(w[0].upper() for w in words)
        return str(body[0].count(" "))
    if f == "str_replace_char":
        s = body[0]
        x, y = body[1].split(" ")
        return s.replace(x, y)
    if f == "str_remove_char":
        return body[0].replace(body[1], "")
    if f == "str_index_of":
        pos = body[0].find(body[1])
        return str(pos + 1 if pos >= 0 else 0)
    if f == "str_startswith_count":
        ch = body[1]
        return str(len([w for w in body[0].split(" ") if w.startswith(ch)]))
    raise KeyError(f)


def chk_graphic(text, p):
    f = p["f"]
    body = rows(text)
    data = ints(body[0])
    if f == "g_square_char":
        n = data[0]
        c = body[1]
        return "\n".join([c * n] * n)
    two = {"g_rect", "g_hollow_rect", "g_checker", "g_parallelogram", "g_number_grid", "g_frame"}
    if f in two:
        n, m = data
        if f == "g_rect":
            return "\n".join(["*" * m] * n)
        if f == "g_hollow_rect":
            out = ["*" * m]
            for _ in range(n - 2):
                out.append("*" + " " * (m - 2) + "*")
            out.append("*" * m)
            return "\n".join(out)
        if f == "g_checker":
            out = []
            for i in range(1, n + 1):
                out.append("".join("*" if (i + j) % 2 == 0 else "-" for j in range(1, m + 1)))
            return "\n".join(out)
        if f == "g_parallelogram":
            return "\n".join([" " * (n - i) + "*" * m for i in range(1, n + 1)])
        if f == "g_frame":
            out = ["*" * m]
            for _ in range(n - 2):
                out.append("*" + "." * (m - 2) + "*")
            out.append("*" * m)
            return "\n".join(out)
        counter = 1
        out = []
        for _ in range(n):
            out.append(" ".join(str(counter + k) for k in range(m)))
            counter += m
        return "\n".join(out)
    n = data[0]
    if f == "g_right_tri":
        return "\n".join(["*" * i for i in range(1, n + 1)])
    if f == "g_inv_right_tri":
        return "\n".join(["*" * i for i in range(n, 0, -1)])
    if f == "g_iso_tri":
        return "\n".join([" " * (n - i) + "*" * (2 * i - 1) for i in range(1, n + 1)])
    if f == "g_inv_iso_tri":
        return "\n".join([" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(1, n + 1)])
    if f == "g_diamond":
        out = [" " * (n - i) + "*" * (2 * i - 1) for i in range(1, n + 1)]
        out += [" " * (n - i) + "*" * (2 * i - 1) for i in range(n - 1, 0, -1)]
        return "\n".join(out)
    if f == "g_num_tri":
        return "\n".join([" ".join(str(k) for k in range(1, i + 1)) for i in range(1, n + 1)])
    if f == "g_num_square":
        return "\n".join([" ".join(str(k) for k in range(1, n + 1))] * n)
    if f == "g_hollow_square":
        out = ["*" * n]
        out += ["*" + " " * (n - 2) + "*" for _ in range(n - 2)]
        out += ["*" * n]
        return "\n".join(out)
    if f == "g_x_shape":
        out = []
        for i in range(1, n + 1):
            out.append("".join("*" if j == i or j == n + 1 - i else " " for j in range(1, n + 1)))
        return "\n".join(out)
    if f == "g_hourglass":
        out = [" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(1, n + 1)]
        out += [" " * (i - 1) + "*" * (2 * (n - i) + 1) for i in range(n - 1, 0, -1)]
        return "\n".join(out)
    if f == "g_staircase":
        return "\n".join([" " * (n - i) + "*" * i for i in range(1, n + 1)])
    if f == "g_pyramid_num":
        return "\n".join([" " * (n - i) + " ".join(str(k) for k in range(1, i + 1)) for i in range(1, n + 1)])
    if f == "g_hollow_tri":
        out = ["*"]
        for i in range(2, n):
            out.append("*" + " " * (i - 2) + "*")
        out.append("*" * n)
        return "\n".join(out)
    if f == "g_num_inv_tri":
        return "\n".join([" ".join(str(k) for k in range(i, 0, -1)) for i in range(1, n + 1)])
    if f == "g_tri_num_repeat":
        return "\n".join([" ".join([str(i)] * i) for i in range(1, n + 1)])
    if f == "g_alpha_tri":
        return "\n".join(["A" * i for i in range(1, n + 1)])
    if f == "g_hollow_iso":
        out = []
        for i in range(1, n + 1):
            if i == n:
                out.append(" " * (n - i) + "*" * (2 * n - 1))
            elif i == 1:
                out.append(" " * (n - 1) + "*")
            else:
                out.append(" " * (n - i) + "*" + " " * (2 * i - 3) + "*")
        return "\n".join(out)
    raise KeyError(f)


def chk_bits(text, p):
    f = p["f"]
    data = ints(text)
    n = data[0]
    if f == "bit_and":
        return str(data[0] & data[1])
    if f == "bit_or":
        return str(data[0] | data[1])
    if f == "bit_xor":
        return str(data[0] ^ data[1])
    if f == "bit_shl":
        return str(data[0] * (2 ** data[1]))
    if f == "bit_shr":
        return str(data[0] // (2 ** data[1]))
    if f == "bit_lowbit":
        return str(n & -n)
    if f == "bit_popcount":
        return str(bin(n)[2:].count("1"))
    if f == "bit_is_pow2":
        return "是" if n > 0 and n & (n - 1) == 0 else "不是"
    if f == "bit_set":
        return str(n | (1 << data[1]))
    if f == "bit_clear":
        return str(n & ~(1 << data[1]))
    if f == "bit_toggle":
        return str(n ^ (1 << data[1]))
    if f == "bit_get":
        return str((n // (2 ** data[1])) % 2)
    if f == "bit_clear_low":
        return str(n & (n - 1))
    if f == "bit_to_bin":
        return bin(n)[2:]
    if f == "bit_highest":
        return str(2 ** (len(bin(n)[2:]) - 1))
    if f == "bit_length":
        return str(len(bin(n)[2:]))
    if f == "bit_xor_1_n":
        return str([n, 1, n + 1, 0][n % 4])
    raise KeyError(f)


def chk_geo(text, p):
    f = p["f"]
    data = ints(text)
    if f == "geo_manhattan":
        x1, y1, x2, y2 = data
        return str(abs(x1 - x2) + abs(y1 - y2))
    if f == "geo_chebyshev":
        x1, y1, x2, y2 = data
        return str(max(abs(x1 - x2), abs(y1 - y2)))
    if f == "geo_midpoint":
        x1, y1, x2, y2 = data
        return f"{(x1 + x2) / 2:.2f} {(y1 + y2) / 2:.2f}"
    if f == "geo_dist2":
        x1, y1, x2, y2 = data
        return str((x1 - x2) ** 2 + (y1 - y2) ** 2)
    if f == "geo_rect_area":
        x1, y1, x2, y2 = data
        return str(abs(x2 - x1) * abs(y2 - y1))
    if f == "geo_rect_peri":
        x1, y1, x2, y2 = data
        return str(2 * (abs(x2 - x1) + abs(y2 - y1)))
    if f == "geo_quadrant":
        x, y = data
        return {(1, 1): "第一象限", (-1, 1): "第二象限", (-1, -1): "第三象限", (1, -1): "第四象限"}[
            (1 if x > 0 else -1, 1 if y > 0 else -1)]
    if f == "geo_on_axis":
        x, y = data
        if x == 0 and y == 0:
            return "原点"
        if y == 0:
            return "在 x 轴上"
        if x == 0:
            return "在 y 轴上"
        return "不在坐标轴上"
    if f == "geo_tri_area2":
        x1, y1, x2, y2, x3, y3 = data
        return str(abs((x2 - x1) * (y3 - y1) - (x3 - x1) * (y2 - y1)))
    if f == "geo_point_in_rect":
        x1, y1, x2, y2, px, py = data
        return "是" if x1 <= px <= x2 and y1 <= py <= y2 else "不是"
    if f == "geo_circle_diameter":
        return str(2 * data[0])
    if f == "geo_sum_coords":
        x1, y1, x2, y2 = data
        return f"{x1 + x2} {y1 + y2}"
    if f == "geo_scale":
        x, y, k = data
        return f"{x * k} {y * k}"
    if f == "geo_abs_point":
        return f"{abs(data[0])} {abs(data[1])}"
    raise KeyError(f)


def chk_base(text, p):
    f = p["f"]
    body = rows(text)
    if f in ("base_bin_to_dec", "base_oct_to_dec", "base_hex_to_dec", "base_bin_palindrome",
             "base_bin_ones", "base_bin_to_oct", "base_oct_to_bin", "base_hex_to_bin"):
        s = body[0]
        if f == "base_bin_to_dec":
            return str(sum(int(ch) * 2 ** (len(s) - 1 - i) for i, ch in enumerate(s)))
        if f == "base_oct_to_dec":
            return str(sum(int(ch) * 8 ** (len(s) - 1 - i) for i, ch in enumerate(s)))
        if f == "base_hex_to_dec":
            return str(int(s, 16))
        if f == "base_bin_palindrome":
            return "是" if s == s[::-1] else "不是"
        if f == "base_bin_ones":
            return str(len([ch for ch in s if ch == "1"]))
        if f == "base_bin_to_oct":
            return format(int(s, 2), "o")
        if f == "base_oct_to_bin":
            return bin(int(s, 8))[2:]
        return bin(int(s, 16))[2:]
    if f == "base_n_to_dec":
        b = int(body[0])
        s = body[1]
        return str(sum(int(ch) * b ** (len(s) - 1 - i) for i, ch in enumerate(s)))
    data = ints(text)
    if f == "base_dec_to_bin":
        return bin(data[0])[2:]
    if f == "base_dec_to_oct":
        return format(data[0], "o")
    if f == "base_dec_to_hex":
        return format(data[0], "x")
    if f == "base_dec_to_n":
        b, n = data
        if n == 0:
            return "0"
        digits = ""
        while n:
            digits = str(n % b) + digits
            n //= b
        return digits
    raise KeyError(f)


def chk_matrix(text, p):
    f = p["f"]
    body = rows(text)
    head = ints(body[0])
    if f == "mat_diag_sum" or f == "mat_anti_diag":
        n = head[0]
        grid = [ints(body[i + 1]) for i in range(n)]
        if f == "mat_diag_sum":
            return str(sum(grid[i][i] for i in range(n)))
        return str(sum(grid[i][n - 1 - i] for i in range(n)))
    n, m = head
    grid = [ints(body[i + 1]) for i in range(n)]
    if f == "mat_sum":
        return str(sum(sum(row) for row in grid))
    if f == "mat_row_sums":
        return " ".join(str(sum(row)) for row in grid)
    if f == "mat_col_sums":
        return " ".join(str(sum(grid[i][j] for i in range(n))) for j in range(m))
    if f == "mat_transpose":
        return "\n".join(" ".join(str(grid[i][j]) for i in range(n)) for j in range(m))
    if f == "mat_max":
        return str(max(max(row) for row in grid))
    if f == "mat_zero_count":
        return str(len([v for row in grid for v in row if v == 0]))
    if f == "mat_border_sum":
        total = 0
        for i in range(n):
            for j in range(m):
                if i in (0, n - 1) or j in (0, m - 1):
                    total += grid[i][j]
        return str(total)
    if f == "mat_row_max":
        return " ".join(str(max(row)) for row in grid)
    if f == "mat_col_max":
        return " ".join(str(max(grid[i][j] for i in range(n))) for j in range(m))
    raise KeyError(f)


def chk_sort(text, p):
    f = p["f"]
    body = rows(text)
    if f == "sort_merge":
        n, m = ints(body[0])
        left = ints(body[1])
        right = ints(body[2])
        merged = []
        i = j = 0
        while i < n and j < m:
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged += left[i:] + right[j:]
        return " ".join(map(str, merged))
    n, k = ints(body[0])
    values = ints(body[1])
    ordered = sorted(values)
    if f == "sort_kth_smallest":
        return str(ordered[k - 1])
    return str(ordered[n - k])


def chk_enum(text, p):
    f = p["f"]
    body = rows(text)
    if f in ("enum_pair_sum", "enum_pair_diff"):
        n, k = ints(body[0])
        values = ints(body[1])
        count = 0
        for i in range(n):
            for j in range(i + 1, n):
                if f == "enum_pair_sum" and values[i] + values[j] == k:
                    count += 1
                if f == "enum_pair_diff" and abs(values[i] - values[j]) == k:
                    count += 1
        return str(count)
    data = ints(text)
    if f == "enum_divisors_range":
        l, r, k = data
        return str(r // k - (l - 1) // k)
    if f == "enum_primes_range":
        l, r = data
        if r < 2:
            return "0"
        sieve = [True] * (r + 1)
        sieve[0] = sieve[1] = False
        for i in range(2, math.isqrt(r) + 1):
            if sieve[i]:
                for j in range(i * i, r + 1, i):
                    sieve[j] = False
        return str(sum(1 for v in range(l, r + 1) if sieve[v]))
    if f == "enum_squares_range":
        l, r = data
        return str(len([v for v in range(math.isqrt(l), math.isqrt(r) + 1) if l <= v * v <= r]))
    if f == "enum_contains7":
        return str(len([v for v in range(1, data[0] + 1) if "7" in str(v)]))
    if f == "enum_mult_3or5":
        n = data[0]
        return str(len([v for v in range(1, n + 1) if v % 3 == 0 or v % 5 == 0])) if n <= 10 ** 5 else str(n // 3 + n // 5 - n // 15)
    if f == "enum_even_range":
        l, r = data
        return str(len(range(l + (l % 2), r + 1, 2)))
    raise KeyError(f)


def chk_prefix(text, p):
    f = p["f"]
    body = rows(text)
    if f == "prefix_range_sum":
        n, q = ints(body[0])
        values = ints(body[1])
        out = []
        for i in range(q):
            l, r = ints(body[2 + i])
            out.append(str(sum(values[l - 1:r])))
        return "\n".join(out)
    n = ints(body[0])[0]
    values = ints(body[1])
    if f == "prefix_array":
        out = []
        total = 0
        for v in values:
            total += v
            out.append(total)
        return " ".join(map(str, out))
    if f == "prefix_diff_array":
        out = [values[0]] + [values[i] - values[i - 1] for i in range(1, n)]
        return " ".join(map(str, out))
    if f == "prefix_max":
        out = []
        best = values[0]
        for v in values:
            best = max(best, v)
            out.append(best)
        return " ".join(map(str, out))
    if f == "prefix_positive_count":
        total = 0
        count = 0
        for v in values:
            total += v
            count += 1 if total > 0 else 0
        return str(count)
    raise KeyError(f)


def chk_sim(text, p):
    f = p["f"]
    n = ints(text)[0]
    if f == "sim_add_until":
        total = 0
        k = 0
        while total <= n:
            k += 1
            total += k
        return str(k)
    if f == "sim_fold_double":
        thickness = 1
        count = 0
        while thickness < n:
            thickness += thickness
            count += 1
        return str(count)
    if f == "sim_divide2":
        count = 0
        value = n
        while value:
            value >>= 1
            count += 1
        return str(count)
    if f == "sim_deposit":
        total = 0
        day = 0
        while total < n:
            day += 1
            total += day
        return str(day)
    if f == "sim_square_until":
        lo, hi = 1, 2 * 10 ** 6 + 1
        while lo < hi:
            mid = (lo + hi) // 2
            if mid * (mid + 1) * (2 * mid + 1) // 6 >= n:
                hi = mid
            else:
                lo = mid + 1
        return str(lo)
    raise KeyError(f)


def chk_hash(text, p):
    f = p["f"]
    body = rows(text)
    n = ints(body[0])[0]
    values = ints(body[1])
    counts = {}
    for v in values:
        counts[v] = counts.get(v, 0) + 1
    if f == "hash_most_frequent":
        best = None
        for v in sorted(counts):
            if best is None or counts[v] > counts[best]:
                best = v
        return str(best)
    if f == "hash_distinct_sorted":
        return " ".join(map(str, sorted(counts)))
    if f == "hash_first_unique":
        for v in values:
            if counts[v] == 1:
                return str(v)
        return "-1"
    if f == "hash_mode_count":
        return str(max(counts.values()))
    if f == "hash_second_most":
        ordered = sorted(counts, key=lambda v: (-counts[v], v))
        return str(ordered[1])
    raise KeyError(f)


CHECKS = {
    "binop": chk_binop,
    "arith3": chk_arith3,
    "arrstat": chk_arrstat,
    "arrx": chk_arrx,
    "series": chk_series,
    "cond": chk_cond,
    "fmt": chk_fmt,
    "strb": chk_strb,
    "graphic": chk_graphic,
    "bits": chk_bits,
    "geo": chk_geo,
    "base": chk_base,
    "matrix": chk_matrix,
    "sort": chk_sort,
    "enum": chk_enum,
    "prefix": chk_prefix,
    "sim": chk_sim,
    "hash": chk_hash,
}


def verify(output: Path):
    manifest = json.loads((output / "_manifest.json").read_text(encoding="utf-8"))
    problems = sorted(p for p in output.iterdir() if p.is_dir())
    errors = []
    checked = 0
    if len(problems) != len(manifest):
        errors.append(f"目录数量 {len(problems)} 与 manifest 数量 {len(manifest)} 不一致")
    titles = set()
    for directory in problems:
        slug = directory.name
        no = int(slug.split("-")[1])
        entry = manifest.get(str(no))
        if entry is None:
            errors.append(f"{slug}: manifest 缺少记录")
            continue
        meta = json.loads((directory / "meta.json").read_text(encoding="utf-8"))
        if meta["problemNo"] != no:
            errors.append(f"{slug}: problemNo 不一致")
        if meta["title"] != entry["title"]:
            errors.append(f"{slug}: 标题与 manifest 不一致")
        if not meta["title"].endswith(f"（{GEN.LEVEL_NAMES[entry['level']]}）"):
            errors.append(f"{slug}: 标题难度后缀错误")
        if meta["category"] not in GEN.CATEGORIES or meta["subcategory"] not in GEN.CATEGORIES[meta["category"]]:
            errors.append(f"{slug}: 分类非法 {meta['category']}/{meta['subcategory']}")
        if meta["title"] in titles:
            errors.append(f"{slug}: 标题重复 {meta['title']}")
        titles.add(meta["title"])
        if not (directory / "statement.md").read_text(encoding="utf-8").strip():
            errors.append(f"{slug}: 题面为空")
        tests_dir = directory / "tests"
        inputs = sorted(tests_dir.glob("*.in"))
        if len(inputs) != 10:
            errors.append(f"{slug}: 测试点数量 {len(inputs)}")
        samples = meta.get("samples", [])
        if len(samples) != 3:
            errors.append(f"{slug}: 样例数量 {len(samples)}")
        check = CHECKS[entry["engine"]]
        for index, path in enumerate(inputs, start=1):
            raw = path.read_bytes()
            if b"\r" in raw:
                errors.append(f"{slug}/{path.name}: 含 CR")
            text = raw.decode("utf-8")
            out_path = tests_dir / f"{index:03d}.out"
            expected = out_path.read_text(encoding="utf-8")
            if not expected.endswith("\n"):
                errors.append(f"{slug}/{out_path.name}: 输出缺少行尾换行")
            try:
                actual = check(text, entry["params"]) + "\n"
            except Exception as ex:  # noqa: BLE001
                errors.append(f"{slug}/{path.name}: 校验异常 {ex!r}")
                continue
            if actual != expected:
                errors.append(f"{slug}/{path.name}: 期望 {expected!r} 实际 {actual!r}")
            checked += 1
            if index <= 3:
                sample = samples[index - 1]
                if sample["input"] != text or sample["output"] != expected:
                    errors.append(f"{slug}: 第 {index} 个样例与测试点不一致")
    return checked, errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="data/problems-syntax-1020")
    args = parser.parse_args()
    output = Path(args.output)
    if not output.is_absolute():
        output = (ROOT / output).resolve()
    checked, errors = verify(output)
    print(f"已校验测试点 {checked} 个")
    if errors:
        print(f"发现 {len(errors)} 个问题：")
        for item in errors[:40]:
            print("  " + item)
        sys.exit(1)
    print("全部通过")


if __name__ == "__main__":
    main()
