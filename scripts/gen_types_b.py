"""题库批量生成 B 组题型：哈希 / 双指针 / 前缀和 / 高级数据结构 / 数学 / 字符串 / 动态规划 / 树 / 模拟 / 链表。"""

from gen_types_a import T, _ints


# ---------------- 哈希表 ----------------
def _twosum_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 600)))
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    target = rng.randint(-1000, 1000)
    return f"{n} {target}\n" + " ".join(map(str, arr))


def _twosum_solve(text):
    it = iter(_ints(text))
    n = next(it); target = next(it)
    seen = set()
    for _ in range(n):
        x = next(it)
        if target - x in seen:
            return "YES"
        seen.add(x)
    return "NO"


def _consecutive_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = [rng.randint(1, 10 ** 6) for _ in range(n)]
    if rng.random() < 0.5:
        base = rng.randint(1, 1000)
        arr += [base + i for i in range(rng.randint(2, 20))]
    rng.shuffle(arr)
    return f"{len(arr)}\n" + " ".join(map(str, arr))


def _consecutive_solve(text):
    it = iter(_ints(text))
    n = next(it)
    nums = set(next(it) for _ in range(n))
    best = 0
    for x in nums:
        if x - 1 in nums:
            continue
        y = x
        while y + 1 in nums:
            y += 1
        best = max(best, y - x + 1)
    return str(best)


def _anagram_gen(rng, s):
    words = []
    for _ in range(rng.randint(2, max(3, min(s, 200)))):
        base = "".join(rng.choice("abcde") for _ in range(rng.randint(2, 5)))
        w = list(base)
        rng.shuffle(w)
        words.append("".join(w))
    return f"{len(words)}\n" + "\n".join(words)


def _anagram_solve(text):
    lines = text.strip().split("\n")
    n = int(lines[0])
    groups = set()
    for i in range(1, n + 1):
        groups.add("".join(sorted(lines[i].strip())))
    return str(len(groups))


# ---------------- 双指针 ----------------
def _dedup_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = sorted(rng.randint(1, 100) for _ in range(n))
    return f"{n}\n" + " ".join(map(str, arr))


def _dedup_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    res = []
    for x in arr:
        if not res or res[-1] != x:
            res.append(x)
    return f"{len(res)}\n" + " ".join(map(str, res))


def _threesum_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 200)))
    arr = [rng.randint(-50, 50) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _threesum_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = sorted(next(it) for _ in range(n))
    cnt = 0
    for i in range(n - 2):
        if i > 0 and arr[i] == arr[i - 1]:
            continue
        lo, hi = i + 1, n - 1
        while lo < hi:
            total = arr[i] + arr[lo] + arr[hi]
            if total < 0:
                lo += 1
            elif total > 0:
                hi -= 1
            else:
                cnt += 1
                lo += 1; hi -= 1
                while lo < hi and arr[lo] == arr[lo - 1]:
                    lo += 1
                while lo < hi and arr[hi] == arr[hi + 1]:
                    hi -= 1
    return str(cnt)


def _trap_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = [rng.randint(0, 100) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _trap_solve(text):
    it = iter(_ints(text))
    n = next(it)
    h = [next(it) for _ in range(n)]
    left = [0] * n; right = [0] * n
    cur = 0
    for i in range(n):
        cur = max(cur, h[i]); left[i] = cur
    cur = 0
    for i in range(n - 1, -1, -1):
        cur = max(cur, h[i]); right[i] = cur
    return str(sum(min(left[i], right[i]) - h[i] for i in range(n)))


# ---------------- 前缀和与差分 ----------------
def _rangesum_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    q = rng.randint(1, 10)
    qs = []
    for _ in range(q):
        l = rng.randint(1, n); r = rng.randint(l, n)
        qs.append((l, r))
    return f"{n} {q}\n" + " ".join(map(str, arr)) + "\n" + "\n".join(f"{l} {r}" for l, r in qs)


def _rangesum_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    arr = [0]
    for _ in range(n):
        arr.append(next(it))
    pre = [0] * (n + 1)
    for i in range(1, n + 1):
        pre[i] = pre[i - 1] + arr[i]
    return " ".join(str(pre[next(it)] - pre[next(it) - 1]) for _ in range(q))


def _diff_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    m = rng.randint(1, 10)
    q = rng.randint(1, 8)
    lines = [f"{n} {m} {q}"]
    for _ in range(m):
        l = rng.randint(1, n); r = rng.randint(l, n); v = rng.randint(-100, 100)
        lines.append(f"{l} {r} {v}")
    for _ in range(q):
        lines.append(str(rng.randint(1, n)))
    return "\n".join(lines)


def _diff_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it); q = next(it)
    d = [0] * (n + 2)
    for _ in range(m):
        l = next(it); r = next(it); v = next(it)
        d[l] += v; d[r + 1] -= v
    arr = [0] * (n + 1)
    cur = 0
    for i in range(1, n + 1):
        cur += d[i]; arr[i] = cur
    return " ".join(str(arr[next(it)]) for _ in range(q))


def _prefix2d_gen(rng, s):
    n = rng.randint(1, 6); m = rng.randint(1, 6); q = rng.randint(1, 6)
    lines = [f"{n} {m} {q}"]
    for _ in range(n):
        lines.append(" ".join(str(rng.randint(-50, 50)) for _ in range(m)))
    for _ in range(q):
        x1 = rng.randint(1, n); x2 = rng.randint(x1, n)
        y1 = rng.randint(1, m); y2 = rng.randint(y1, m)
        lines.append(f"{x1} {y1} {x2} {y2}")
    return "\n".join(lines)


def _prefix2d_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it); q = next(it)
    g = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            g[i][j] = next(it)
    pre = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            pre[i][j] = g[i][j] + pre[i - 1][j] + pre[i][j - 1] - pre[i - 1][j - 1]
    out = []
    for _ in range(q):
        x1 = next(it); y1 = next(it); x2 = next(it); y2 = next(it)
        out.append(str(pre[x2][y2] - pre[x1 - 1][y2] - pre[x2][y1 - 1] + pre[x1 - 1][y1 - 1]))
    return " ".join(out)


# ---------------- 线段树 / 树状数组 ----------------
def _bit_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 500)))
    q = rng.randint(1, 20)
    lines = [f"{n} {q}", " ".join(str(rng.randint(-100, 100)) for _ in range(n))]
    for _ in range(q):
        if rng.random() < 0.5:
            lines.append(f"1 {rng.randint(1, n)} {rng.randint(-100, 100)}")
        else:
            l = rng.randint(1, n); r = rng.randint(l, n)
            lines.append(f"2 {l} {r}")
    return "\n".join(lines)


def _bit_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    arr = [0] + [next(it) for _ in range(n)]
    tree = [0] * (n + 1)
    for i in range(1, n + 1):
        j = i
        while j <= n:
            tree[j] += arr[i]
            j += j & -j

    def add(i, v):
        while i <= n:
            tree[i] += v
            i += i & -i

    def pre(i):
        s = 0
        while i > 0:
            s += tree[i]
            i -= i & -i
        return s

    out = []
    for _ in range(q):
        op = next(it)
        if op == 1:
            i = next(it); v = next(it)
            add(i, v - arr[i]); arr[i] = v
        else:
            l = next(it); r = next(it)
            out.append(str(pre(r) - pre(l - 1)))
    return " ".join(out)


def _segmax_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 400)))
    q = rng.randint(1, 20)
    lines = [f"{n} {q}", " ".join(str(rng.randint(-1000, 1000)) for _ in range(n))]
    for _ in range(q):
        if rng.random() < 0.5:
            lines.append(f"1 {rng.randint(1, n)} {rng.randint(-1000, 1000)}")
        else:
            l = rng.randint(1, n); r = rng.randint(l, n)
            lines.append(f"2 {l} {r}")
    return "\n".join(lines)


def _segmax_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    arr = [0] + [next(it) for _ in range(n)]
    size = 1
    while size < n:
        size *= 2
    seg = [-(10 ** 18)] * (2 * size)
    for i in range(n):
        seg[size + i] = arr[i + 1]
    for i in range(size - 1, 0, -1):
        seg[i] = max(seg[2 * i], seg[2 * i + 1])

    def update(pos, val):
        i = size + pos - 1
        seg[i] = val
        i //= 2
        while i:
            seg[i] = max(seg[2 * i], seg[2 * i + 1])
            i //= 2

    def query(l, r):
        l += size - 1; r += size - 1
        res = -(10 ** 18)
        while l <= r:
            if l % 2 == 1:
                res = max(res, seg[l]); l += 1
            if r % 2 == 0:
                res = max(res, seg[r]); r -= 1
            l //= 2; r //= 2
        return res

    out = []
    for _ in range(q):
        op = next(it)
        if op == 1:
            update(next(it), next(it))
        else:
            out.append(str(query(next(it), next(it))))
    return " ".join(out)


# ---------------- 数学 ----------------
def _gcd_gen(rng, s):
    return f"{rng.randint(1, 10 ** 9)} {rng.randint(1, 10 ** 9)}"


def _gcd_solve(text):
    import math
    a, b = _ints(text)
    g = math.gcd(a, b)
    return f"{g} {a // g * b}"


def _prime_gen(rng, s):
    return str(rng.randint(2, max(3, min(s * 20, 200000))))


def _prime_solve(text):
    n = int(text.strip())
    sieve = bytearray([1]) * (n + 1)
    sieve[0:2] = b"\x00\x00"
    i = 2
    while i * i <= n:
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(sieve[i * i::i]))
        i += 1
    return str(sum(sieve))


def _pow_gen(rng, s):
    return f"{rng.randint(0, 10 ** 6)} {rng.randint(0, 10 ** 6)} {rng.randint(2, 10 ** 9)}"


def _pow_solve(text):
    a, b, m = _ints(text)
    return str(pow(a, b, m))


def _comb_gen(rng, s):
    n = rng.randint(1, 2000)
    k = rng.randint(0, n)
    return f"{n} {k}"


def _comb_solve(text):
    n, k = _ints(text)
    mod = 10 ** 9 + 7
    fact = [1] * (n + 1)
    for i in range(1, n + 1):
        fact[i] = fact[i - 1] * i % mod
    return str(fact[n] * pow(fact[k], mod - 2, mod) % mod * pow(fact[n - k], mod - 2, mod) % mod)


# ---------------- 字符串 ----------------
def _pal_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 300)))
    half = "".join(rng.choice("abcde") for _ in range(n // 2))
    if rng.random() < 0.5:
        return half + (rng.choice("abcde") if n % 2 else "") + half[::-1]
    return "".join(rng.choice("abcde") for _ in range(n))


def _pal_solve(text):
    s = text.strip()
    return "YES" if s == s[::-1] else "NO"


def _kmp_gen(rng, s):
    plen = rng.randint(1, 6)
    pattern = "".join(rng.choice("ab") for _ in range(plen))
    tlen = rng.randint(plen, min(max(plen, s), 4000))
    text = "".join(rng.choice("ab") for _ in range(tlen))
    return f"{text}\n{pattern}"


def _kmp_solve(text):
    lines = text.strip().split("\n")
    t, p = lines[0], lines[1]
    pi = [0] * len(p)
    j = 0
    for i in range(1, len(p)):
        while j and p[i] != p[j]:
            j = pi[j - 1]
        if p[i] == p[j]:
            j += 1
        pi[i] = j
    cnt = 0; j = 0
    for ch in t:
        while j and ch != p[j]:
            j = pi[j - 1]
        if ch == p[j]:
            j += 1
        if j == len(p):
            cnt += 1; j = pi[j - 1]
    return str(cnt)


def _lcp_gen(rng, s):
    n = rng.randint(1, 6)
    prefix = "".join(rng.choice("abc") for _ in range(rng.randint(0, 4)))
    words = []
    for _ in range(n):
        words.append(prefix + "".join(rng.choice("abc") for _ in range(rng.randint(0, 4))))
    return f"{n}\n" + "\n".join(w if w else "x" for w in words)


def _lcp_solve(text):
    lines = text.strip().split("\n")
    n = int(lines[0])
    words = [lines[i].strip() for i in range(1, n + 1)]
    pre = words[0]
    for w in words[1:]:
        i = 0
        while i < len(pre) and i < len(w) and pre[i] == w[i]:
            i += 1
        pre = pre[:i]
    return pre if pre else "EMPTY"


def _charfreq_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 200)))
    return "".join(rng.choice("abcdefg") for _ in range(n))


def _charfreq_solve(text):
    s = text.strip()
    cnt = {}
    for ch in s:
        cnt[ch] = cnt.get(ch, 0) + 1
    items = sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))
    return " ".join(ch for ch, _ in items)


# ---------------- 动态规划 ----------------
def _knapsack_gen(rng, s):
    n = rng.randint(1, min(max(2, s // 2), 200))
    W = rng.randint(1, max(2, min(s, 2000)))
    lines = [f"{n} {W}"]
    for _ in range(n):
        lines.append(f"{rng.randint(1, W)} {rng.randint(1, 1000)}")
    return "\n".join(lines)


def _knapsack_solve(text):
    it = iter(_ints(text))
    n = next(it); W = next(it)
    dp = [0] * (W + 1)
    for _ in range(n):
        w = next(it); v = next(it)
        for j in range(W, w - 1, -1):
            if dp[j - w] + v > dp[j]:
                dp[j] = dp[j - w] + v
    return str(max(dp))


def _lis_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _lis_solve(text):
    import bisect
    it = iter(_ints(text))
    n = next(it)
    tails = []
    for _ in range(n):
        x = next(it)
        i = bisect.bisect_left(tails, x)
        if i == len(tails):
            tails.append(x)
        else:
            tails[i] = x
    return str(len(tails))


def _lcs_gen(rng, s):
    n = rng.randint(1, min(max(2, s // 4), 200))
    a = "".join(rng.choice("abc") for _ in range(n))
    b = "".join(rng.choice("abc") for _ in range(n))
    return f"{a}\n{b}"


def _lcs_solve(text):
    a, b = text.strip().split("\n")
    dp = [0] * (len(b) + 1)
    for ch in a:
        prev = 0
        for j in range(1, len(b) + 1):
            cur = dp[j]
            if ch == b[j - 1]:
                dp[j] = prev + 1
            elif dp[j - 1] > dp[j]:
                dp[j] = dp[j - 1]
            prev = cur
    return str(dp[-1])


def _edit_gen(rng, s):
    n = rng.randint(1, min(max(2, s // 8), 120))
    a = "".join(rng.choice("abcd") for _ in range(n))
    b = "".join(rng.choice("abcd") for _ in range(n))
    return f"{a}\n{b}"


def _edit_solve(text):
    a, b = text.strip().split("\n")
    m, n = len(a), len(b)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            cur = dp[j]
            if a[i - 1] == b[j - 1]:
                dp[j] = prev
            else:
                dp[j] = min(prev, dp[j], dp[j - 1]) + 1
            prev = cur
    return str(dp[n])


# ---------------- 二叉树 ----------------
def _tree_height_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 500)))
    parents = [rng.randint(1, i - 1) for i in range(2, n + 1)]
    return f"{n}\n" + " ".join(map(str, parents))


def _tree_height_solve(text):
    it = iter(_ints(text))
    n = next(it)
    depth = [0] * (n + 1)
    best = 1
    for i in range(2, n + 1):
        p = next(it)
        depth[i] = depth[p] + 1
        best = max(best, depth[i] + 1)
    return str(best)


def _tree_bfs_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 400)))
    parents = [rng.randint(1, i - 1) for i in range(2, n + 1)]
    return f"{n}\n" + " ".join(map(str, parents))


def _tree_bfs_solve(text):
    it = iter(_ints(text))
    n = next(it)
    children = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        children[next(it)].append(i)
    order = []
    queue = [1]
    while queue:
        u = queue.pop(0)
        order.append(u)
        queue.extend(children[u])
    return " ".join(map(str, order))


def _lca_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 300)))
    parents = [rng.randint(1, i - 1) for i in range(2, n + 1)]
    q = rng.randint(1, 8)
    pairs = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(q)]
    lines = [f"{n} {q}", " ".join(map(str, parents))]
    lines += [f"{u} {v}" for u, v in pairs]
    return "\n".join(lines)


def _lca_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    parent = [0] * (n + 1)
    depth = [0] * (n + 1)
    for i in range(2, n + 1):
        p = next(it)
        parent[i] = p; depth[i] = depth[p] + 1
    out = []
    for _ in range(q):
        u = next(it); v = next(it)
        while depth[u] > depth[v]:
            u = parent[u]
        while depth[v] > depth[u]:
            v = parent[v]
        while u != v:
            u = parent[u]; v = parent[v]
        out.append(str(u))
    return " ".join(out)


def _maxpath_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 300)))
    vals = [rng.randint(-100, 100) for _ in range(n)]
    parents = [rng.randint(1, i - 1) for i in range(2, n + 1)]
    return f"{n}\n" + " ".join(map(str, vals)) + "\n" + " ".join(map(str, parents))


def _maxpath_solve(text):
    it = iter(_ints(text))
    n = next(it)
    val = [0] + [next(it) for _ in range(n)]
    children = [[] for _ in range(n + 1)]
    for i in range(2, n + 1):
        children[next(it)].append(i)
    best = [-(10 ** 18)]

    def dfs(u):
        top = val[u]
        for v in children[u]:
            child = dfs(v)
            best[0] = max(best[0], top + child)
            top = max(top, val[u] + child)
        best[0] = max(best[0], top)
        return top

    dfs(1)
    return str(best[0])


# ---------------- 模拟 ----------------
def _spiral_gen(rng, s):
    n = rng.randint(1, 6); m = rng.randint(1, 6)
    lines = [f"{n} {m}"]
    for _ in range(n):
        lines.append(" ".join(str(rng.randint(1, 99)) for _ in range(m)))
    return "\n".join(lines)


def _spiral_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it)
    g = [[next(it) for _ in range(m)] for _ in range(n)]
    out = []
    top, bottom, left, right = 0, n - 1, 0, m - 1
    while top <= bottom and left <= right:
        for j in range(left, right + 1):
            out.append(g[top][j])
        top += 1
        for i in range(top, bottom + 1):
            out.append(g[i][right])
        right -= 1
        if top <= bottom:
            for j in range(right, left - 1, -1):
                out.append(g[bottom][j])
            bottom -= 1
        if left <= right:
            for i in range(bottom, top - 1, -1):
                out.append(g[i][left])
            left += 1
    return " ".join(map(str, out))


def _datediff_gen(rng, s):
    import datetime
    d1 = datetime.date(2000, 1, 1) + datetime.timedelta(days=rng.randint(0, 9000))
    d2 = d1 + datetime.timedelta(days=rng.randint(0, 3000))
    return f"{d1.isoformat()}\n{d2.isoformat()}"


def _datediff_solve(text):
    import datetime
    a, b = text.strip().split("\n")
    d1 = datetime.date.fromisoformat(a)
    d2 = datetime.date.fromisoformat(b)
    return str(abs((d2 - d1).days))


def _rotate_gen(rng, s):
    n = rng.randint(1, 6)
    lines = [str(n)]
    for _ in range(n):
        lines.append(" ".join(str(rng.randint(1, 99)) for _ in range(n)))
    return "\n".join(lines)


def _rotate_solve(text):
    it = iter(_ints(text))
    n = next(it)
    g = [[next(it) for _ in range(n)] for _ in range(n)]
    return "\n".join(" ".join(str(g[n - 1 - i][j]) for i in range(n)) for j in range(n))


# ---------------- 链表 ----------------
def _linked_reverse_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 300)))
    return f"{n}\n" + " ".join(str(rng.randint(-1000, 1000)) for _ in range(n))


def _linked_reverse_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    return " ".join(map(str, reversed(arr)))


def _linked_cycle_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 300)))
    nxt = [i + 1 for i in range(n)]
    if rng.random() < 0.5 and n >= 2:
        nxt[-1] = rng.randint(1, n)
    else:
        nxt[-1] = 0
    return f"{n}\n" + " ".join(map(str, nxt))


def _linked_cycle_solve(text):
    it = iter(_ints(text))
    n = next(it)
    nxt = [0] + [next(it) for _ in range(n)]
    slow = fast = 1
    while fast and nxt[fast]:
        slow = nxt[slow]
        fast = nxt[nxt[fast]]
        if slow == fast:
            return "YES"
    return "NO"


TYPES_B = [
    T("two-sum", "两数之和", "数据结构", "哈希表", "EASY",
      "给定数组和目标值，判断是否存在两个数之和等于目标值。",
      "第一行两个整数 n target；第二行 n 个整数。",
      "存在输出 YES，否则输出 NO。", _twosum_gen, _twosum_solve),
    T("longest-consecutive", "最长连续序列", "数据结构", "哈希表", "MEDIUM",
      "给定一个无序整数数组，求最长连续整数序列的长度。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出最长连续序列的长度。", _consecutive_gen, _consecutive_solve),
    T("group-anagrams", "异位词组数", "数据结构", "哈希表", "MEDIUM",
      "给定 n 个单词，字母相同但顺序不同的单词属于同一组，求组数。",
      "第一行一个整数 n；接下来 n 行每行一个单词。",
      "输出异位词组的数量。", _anagram_gen, _anagram_solve),
    T("dedup-sorted", "有序数组去重", "基础算法", "双指针", "EASY",
      "给定升序数组，原地去重后输出结果。",
      "第一行一个整数 n；第二行 n 个升序整数。",
      "第一行输出去重后长度，第二行输出去重后的数组。", _dedup_gen, _dedup_solve),
    T("three-sum", "三数之和计数", "基础算法", "双指针", "MEDIUM",
      "给定数组，统计和为 0 的不重复三元组个数。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出满足条件的三元组个数。", _threesum_gen, _threesum_solve),
    T("trap-water", "接雨水", "基础算法", "双指针", "HARD",
      "给定柱状图高度数组，求下雨后能接住的雨水总量。",
      "第一行一个整数 n；第二行 n 个非负整数表示高度。",
      "输出能接住的雨水总量。", _trap_gen, _trap_solve),
    T("range-sum-query", "区间和查询", "基础算法", "前缀和与差分", "EASY",
      "给定数组和若干区间查询，求每个区间的元素和。",
      "第一行两个整数 n q；第二行 n 个整数；接下来 q 行每行两个整数 l r。",
      "输出 q 个区间和，空格分隔。", _rangesum_gen, _rangesum_solve),
    T("diff-array", "区间加法与查询", "基础算法", "前缀和与差分", "MEDIUM",
      "给定数组的若干次区间加法操作，最后查询若干位置的值。",
      "第一行三个整数 n m q；接下来 m 行每行 l r v 表示区间加 v；最后 q 行每行一个位置。",
      "输出 q 个查询位置的值。", _diff_gen, _diff_solve),
    T("prefix-2d", "二维前缀和", "基础算法", "前缀和与差分", "MEDIUM",
      "给定矩阵和若干子矩阵查询，求每个子矩阵的元素和。",
      "第一行三个整数 n m q；接下来 n 行 m 列矩阵；最后 q 行每行 x1 y1 x2 y2。",
      "输出 q 个子矩阵和。", _prefix2d_gen, _prefix2d_solve),
    T("bit-indexed-tree", "树状数组", "数据结构", "线段树与树状数组", "HARD",
      "维护一个数组，支持单点修改和区间和查询。",
      "第一行两个整数 n q；第二行 n 个整数；接下来 q 行，1 i v 表示修改，2 l r 表示查询区间和。",
      "对每个查询输出区间和。", _bit_gen, _bit_solve),
    T("segment-tree-max", "线段树区间最大值", "数据结构", "线段树与树状数组", "HARD",
      "维护一个数组，支持单点修改和区间最大值查询。",
      "第一行两个整数 n q；第二行 n 个整数；接下来 q 行，1 i v 表示修改，2 l r 表示查询区间最大值。",
      "对每个查询输出区间最大值。", _segmax_gen, _segmax_solve),
    T("gcd-lcm", "最大公约数与最小公倍数", "数学", "数论", "EASY",
      "给定两个正整数，求它们的最大公约数和最小公倍数。",
      "一行两个正整数 a b。",
      "输出两个整数，分别表示最大公约数和最小公倍数。", _gcd_gen, _gcd_solve),
    T("prime-count", "素数个数", "数学", "数论", "MEDIUM",
      "给定正整数 n，求不超过 n 的素数个数。",
      "一行一个正整数 n。",
      "输出不超过 n 的素数个数。", _prime_gen, _prime_solve),
    T("fast-pow", "快速幂取模", "数学", "数论", "MEDIUM",
      "给定 a b m，求 a 的 b 次方对 m 取模的结果。",
      "一行三个整数 a b m。",
      "输出 a^b mod m 的值。", _pow_gen, _pow_solve),
    T("combination-mod", "组合数取模", "数学", "组合数学", "HARD",
      "给定 n k，求组合数 C(n, k) 对 1e9+7 取模的结果。",
      "一行两个整数 n k。",
      "输出 C(n, k) mod 1000000007。", _comb_gen, _comb_solve),
    T("palindrome", "回文串判断", "字符串算法", "字符串处理", "EASY",
      "给定一个字符串，判断它是否为回文串。",
      "一行一个由小写字母组成的字符串。",
      "是回文串输出 YES，否则输出 NO。", _pal_gen, _pal_solve),
    T("kmp-count", "模式串出现次数", "字符串算法", "字符串匹配", "HARD",
      "给定文本串和模式串，求模式串在文本串中出现的次数（可重叠）。",
      "第一行一个文本串；第二行一个模式串。",
      "输出模式串出现的次数。", _kmp_gen, _kmp_solve),
    T("longest-common-prefix", "最长公共前缀", "字符串算法", "字符串处理", "EASY",
      "给定 n 个字符串，求它们的最长公共前缀。",
      "第一行一个整数 n；接下来 n 行每行一个字符串。",
      "输出最长公共前缀；不存在则输出 EMPTY。", _lcp_gen, _lcp_solve),
    T("char-frequency", "字符频率排序", "字符串算法", "字符串处理", "MEDIUM",
      "给定字符串，按字符出现频率降序输出字符，频率相同按字典序升序。",
      "一行一个由小写字母组成的字符串。",
      "输出排序后的字符序列，空格分隔。", _charfreq_gen, _charfreq_solve),
    T("knapsack", "01 背包", "动态规划", "背包问题", "MEDIUM",
      "给定 n 件物品和背包容量 W，每件物品有重量和价值，每件最多取一次，求最大价值。",
      "第一行两个整数 n W；接下来 n 行每行两个整数 w v。",
      "输出能获得的最大价值。", _knapsack_gen, _knapsack_solve),
    T("lis", "最长上升子序列", "动态规划", "线性动态规划", "MEDIUM",
      "给定整数序列，求最长严格上升子序列的长度。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出最长上升子序列长度。", _lis_gen, _lis_solve),
    T("lcs", "最长公共子序列", "动态规划", "线性动态规划", "MEDIUM",
      "给定两个字符串，求它们最长公共子序列的长度。",
      "第一行一个字符串；第二行一个字符串。",
      "输出最长公共子序列长度。", _lcs_gen, _lcs_solve),
    T("edit-distance", "编辑距离", "动态规划", "线性动态规划", "HARD",
      "给定两个字符串，求把第一个变成第二个所需的最少编辑次数（插入、删除、替换）。",
      "第一行一个字符串；第二行一个字符串。",
      "输出最少编辑次数。", _edit_gen, _edit_solve),
    T("tree-height", "树的高度", "数据结构", "二叉树", "EASY",
      "给定一棵以 1 为根的树，求它的高度（节点数）。",
      "第一行一个整数 n；第二行 n-1 个整数，第 i 个数表示节点 i+1 的父节点。",
      "输出树的高度。", _tree_height_gen, _tree_height_solve),
    T("tree-bfs", "树的层序遍历", "数据结构", "二叉树", "MEDIUM",
      "给定一棵以 1 为根的树，输出它的层序遍历。",
      "第一行一个整数 n；第二行 n-1 个整数，第 i 个数表示节点 i+1 的父节点。",
      "输出层序遍历的节点编号。", _tree_bfs_gen, _tree_bfs_solve),
    T("lca", "最近公共祖先", "数据结构", "二叉树", "MEDIUM",
      "给定一棵以 1 为根的树和若干查询，求每对节点的最近公共祖先。",
      "第一行两个整数 n q；第二行 n-1 个整数表示父节点；接下来 q 行每行两个整数 u v。",
      "输出 q 个最近公共祖先编号。", _lca_gen, _lca_solve),
    T("max-path-sum", "树的最大路径和", "数据结构", "二叉树", "HARD",
      "给定一棵带点权的树，求任意两点间路径的最大权值和。",
      "第一行一个整数 n；第二行 n 个整数表示点权；第三行 n-1 个整数表示父节点。",
      "输出最大路径和。", _maxpath_gen, _maxpath_solve),
    T("spiral-matrix", "螺旋矩阵遍历", "程序设计入门", "模拟", "MEDIUM",
      "给定 n×m 矩阵，按顺时针螺旋顺序输出所有元素。",
      "第一行两个整数 n m；接下来 n 行每行 m 个整数。",
      "输出螺旋遍历得到的序列。", _spiral_gen, _spiral_solve),
    T("date-diff", "日期相差天数", "程序设计入门", "模拟", "EASY",
      "给定两个日期（格式 YYYY-MM-DD），求它们相差的天数。",
      "第一行一个日期；第二行一个日期。",
      "输出两个日期相差的天数（绝对值）。", _datediff_gen, _datediff_solve),
    T("matrix-rotate", "矩阵顺时针旋转", "程序设计入门", "模拟", "EASY",
      "给定 n×n 矩阵，将它顺时针旋转 90 度后输出。",
      "第一行一个整数 n；接下来 n 行每行 n 个整数。",
      "输出旋转后的矩阵，每行 n 个整数。", _rotate_gen, _rotate_solve),
    T("linked-reverse", "反转链表", "数据结构", "链表", "EASY",
      "给定一个链表的节点值序列，输出反转后的序列。",
      "第一行一个整数 n；第二行 n 个整数表示链表节点值。",
      "输出反转后的节点值序列。", _linked_reverse_gen, _linked_reverse_solve),
    T("linked-cycle", "链表环检测", "数据结构", "链表", "MEDIUM",
      "给定链表每个节点的下一个节点编号（0 表示空），判断链表中是否存在环。",
      "第一行一个整数 n；第二行 n 个整数，第 i 个数表示节点 i 的下一个节点编号。",
      "存在环输出 YES，否则输出 NO。", _linked_cycle_gen, _linked_cycle_solve),
]
