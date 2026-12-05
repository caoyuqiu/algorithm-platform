"""题库批量生成 A 组题型：图论 / 贪心 / 二分 / 位运算 / 排序 / 回溯 / 堆 / 栈队列。"""


def _ints(text):
    return [int(x) for x in text.split()]


def T(key, title, cat, sub, diff, desc, ifmt, ofmt, gen, solve):
    return {
        "key": key, "title": title, "category": cat, "subcategory": sub,
        "difficulty": diff, "desc": desc, "input_format": ifmt,
        "output_format": ofmt, "gen": gen, "solve": solve,
    }


# ---------------- 图论 ----------------
def _components_gen(rng, s):
    n = rng.randint(2, max(3, s))
    m = rng.randint(n - 1, min(n * 2, n - 1 + s))
    edges = []
    for i in range(2, n + 1):
        if rng.random() < 0.7:
            edges.append((rng.randint(1, i - 1), i))
    while len(edges) < m:
        edges.append((rng.randint(1, n), rng.randint(1, n)))
    rng.shuffle(edges)
    return f"{n} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges)


def _components_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it)
    p = list(range(n + 1))

    def find(x):
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    for _ in range(m):
        u = next(it); v = next(it)
        a, b = find(u), find(v)
        if a != b:
            p[a] = b
    return str(len({find(i) for i in range(1, n + 1)}))


def _dijkstra_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 600)))
    m = rng.randint(n - 1, min(n * 3, n - 1 + s))
    edges = [(rng.randint(1, i - 1), i, rng.randint(1, 100)) for i in range(2, n + 1)]
    while len(edges) < m:
        u = rng.randint(1, n); v = rng.randint(1, n)
        if u != v:
            edges.append((u, v, rng.randint(1, 100)))
    rng.shuffle(edges)
    return f"{n} {len(edges)} 1\n" + "\n".join(f"{u} {v} {w}" for u, v, w in edges)


def _dijkstra_solve(text):
    import heapq
    it = iter(_ints(text))
    n = next(it); m = next(it); s = next(it)
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = next(it); v = next(it); w = next(it)
        adj[u].append((v, w)); adj[v].append((u, w))
    INF = float("inf")
    dist = [INF] * (n + 1)
    dist[s] = 0
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if d > dist[u]:
            continue
        for v, w in adj[u]:
            nd = d + w
            if nd < dist[v]:
                dist[v] = nd
                heapq.heappush(pq, (nd, v))
    return " ".join(str(dist[i]) if dist[i] != INF else "-1" for i in range(1, n + 1))


def _topo_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 800)))
    edges = [(i, rng.randint(i + 1, n)) for i in range(1, n) if rng.random() < 0.85]
    for _ in range(rng.randint(0, n)):
        u = rng.randint(1, n); v = rng.randint(1, n)
        if u < v:
            edges.append((u, v))
    rng.shuffle(edges)
    return f"{n} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges)


def _topo_solve(text):
    import heapq
    it = iter(_ints(text))
    n = next(it); m = next(it)
    adj = [[] for _ in range(n + 1)]
    indeg = [0] * (n + 1)
    for _ in range(m):
        u = next(it); v = next(it)
        adj[u].append(v); indeg[v] += 1
    heap = [i for i in range(1, n + 1) if indeg[i] == 0]
    heapq.heapify(heap)
    order = []
    while heap:
        u = heapq.heappop(heap)
        order.append(u)
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                heapq.heappush(heap, v)
    return " ".join(map(str, order)) if len(order) == n else "-1"


def _mst_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 500)))
    edges = [(i, rng.randint(1, i - 1), rng.randint(1, 1000)) for i in range(2, n + 1)]
    extra = rng.randint(0, n)
    for _ in range(extra):
        u = rng.randint(1, n); v = rng.randint(1, n)
        if u != v:
            edges.append((u, v, rng.randint(1, 1000)))
    rng.shuffle(edges)
    return f"{n} {len(edges)}\n" + "\n".join(f"{u} {v} {w}" for u, v, w in edges)


def _mst_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it)
    edges = []
    for _ in range(m):
        u = next(it); v = next(it); w = next(it)
        edges.append((w, u, v))
    edges.sort()
    p = list(range(n + 1))

    def find(x):
        while p[x] != x:
            p[x] = p[p[x]]
            x = p[x]
        return x

    total = 0; used = 0
    for w, u, v in edges:
        a, b = find(u), find(v)
        if a != b:
            p[a] = b
            total += w; used += 1
    return str(total) if used == n - 1 else "-1"


def _cycle_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 400)))
    edges = [(rng.randint(1, n), rng.randint(1, n)) for _ in range(rng.randint(1, n * 2))]
    if rng.random() < 0.5 and n >= 3:
        cyc = list(range(1, n + 1))
        edges += [(cyc[i], cyc[(i + 1) % len(cyc)]) for i in range(len(cyc))]
    rng.shuffle(edges)
    return f"{n} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges)


def _cycle_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it)
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = next(it); v = next(it)
        adj[u].append(v)
    color = [0] * (n + 1)

    def dfs(u):
        color[u] = 1
        for v in adj[u]:
            if color[v] == 1:
                return True
            if color[v] == 0 and dfs(v):
                return True
        color[u] = 2
        return False

    for i in range(1, n + 1):
        if color[i] == 0 and dfs(i):
            return "YES"
    return "NO"


def _bipartite_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 400)))
    edges = []
    for _ in range(rng.randint(1, n * 2)):
        u = rng.randint(1, n); v = rng.randint(1, n)
        if u != v:
            edges.append((u, v))
    return f"{n} {len(edges)}\n" + "\n".join(f"{u} {v}" for u, v in edges)


def _bipartite_solve(text):
    it = iter(_ints(text))
    n = next(it); m = next(it)
    adj = [[] for _ in range(n + 1)]
    for _ in range(m):
        u = next(it); v = next(it)
        adj[u].append(v); adj[v].append(u)
    color = [-1] * (n + 1)
    for i in range(1, n + 1):
        if color[i] != -1:
            continue
        color[i] = 0
        stack = [i]
        while stack:
            u = stack.pop()
            for v in adj[u]:
                if color[v] == -1:
                    color[v] = color[u] ^ 1
                    stack.append(v)
                elif color[v] == color[u]:
                    return "NO"
    return "YES"


# ---------------- 贪心 ----------------
def _interval_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    rows = []
    for _ in range(n):
        l = rng.randint(0, s)
        r = l + rng.randint(1, max(2, s // 4))
        rows.append((l, r))
    return f"{n}\n" + "\n".join(f"{l} {r}" for l, r in rows)


def _interval_solve(text):
    it = iter(_ints(text))
    n = next(it)
    segs = [(next(it), next(it)) for _ in range(n)]
    segs.sort(key=lambda x: x[1])
    cnt = 0; last = -1
    for l, r in segs:
        if l >= last:
            cnt += 1; last = r
    return str(cnt)


def _coin_gen(rng, s):
    amount = rng.randint(1, max(2, min(s, 5000)))
    coins = [1, 5, 10, 50, 100]
    return f"{len(coins)} {amount}\n" + " ".join(map(str, coins))


def _coin_solve(text):
    it = iter(_ints(text))
    n = next(it); amount = next(it)
    coins = sorted((next(it) for _ in range(n)), reverse=True)
    used = 0
    for c in coins:
        k = amount // c
        used += k; amount -= k * c
    return str(used) if amount == 0 else "-1"


def _assign_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 500)))
    a = [rng.randint(1, 1000) for _ in range(n)]
    b = [rng.randint(1, 1000) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, a)) + "\n" + " ".join(map(str, b))


def _assign_solve(text):
    it = iter(_ints(text))
    n = next(it)
    a = sorted(next(it) for _ in range(n))
    b = sorted((next(it) for _ in range(n)), reverse=True)
    return str(sum(x * y for x, y in zip(a, b)))


def _jump_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = [rng.randint(0, 5) for _ in range(n)]
    arr[-1] = max(arr[-1], 1) if n > 1 else 0
    return f"{n}\n" + " ".join(map(str, arr))


def _jump_solve(text):
    it = iter(_ints(text))
    n = next(it)
    a = [next(it) for _ in range(n)]
    if n == 1:
        return "0"
    jumps = 0; cur_end = 0; far = 0
    for i in range(n - 1):
        far = max(far, i + a[i])
        if i == cur_end:
            if far <= i:
                return "-1"
            jumps += 1; cur_end = far
    return str(jumps)


# ---------------- 二分 ----------------
def _lower_bound_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    arr = sorted(rng.randint(1, 100) for _ in range(n))
    q = rng.randint(1, 10)
    qs = [rng.randint(1, 110) for _ in range(q)]
    return f"{n} {q}\n" + " ".join(map(str, arr)) + "\n" + " ".join(map(str, qs))


def _lower_bound_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    arr = [next(it) for _ in range(n)]
    out = []
    for _ in range(q):
        x = next(it)
        lo, hi = 0, n
        while lo < hi:
            mid = (lo + hi) // 2
            if arr[mid] < x:
                lo = mid + 1
            else:
                hi = mid
        out.append(str(lo + 1))
    return " ".join(out)


def _search_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    arr = sorted(rng.randint(1, 200) for _ in range(n))
    q = rng.randint(1, 10)
    qs = [rng.choice(arr) if rng.random() < 0.6 else rng.randint(1, 220) for _ in range(q)]
    return f"{n} {q}\n" + " ".join(map(str, arr)) + "\n" + " ".join(map(str, qs))


def _search_solve(text):
    it = iter(_ints(text))
    n = next(it); q = next(it)
    arr = [next(it) for _ in range(n)]
    out = []
    for _ in range(q):
        x = next(it)
        lo, hi = 0, n - 1
        pos = -1
        while lo <= hi:
            mid = (lo + hi) // 2
            if arr[mid] == x:
                pos = mid + 1; break
            if arr[mid] < x:
                lo = mid + 1
            else:
                hi = mid - 1
        out.append(str(pos))
    return " ".join(out)


def _binans_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    k = rng.randint(1, n)
    arr = [rng.randint(1, 1000) for _ in range(n)]
    return f"{n} {k}\n" + " ".join(map(str, arr))


def _binans_solve(text):
    it = iter(_ints(text))
    n = next(it); k = next(it)
    arr = [next(it) for _ in range(n)]

    def ok(limit):
        parts = 1; cur = 0
        for x in arr:
            if x > limit:
                return False
            if cur + x > limit:
                parts += 1; cur = x
            else:
                cur += x
        return parts <= k

    lo, hi = max(arr), sum(arr)
    while lo < hi:
        mid = (lo + hi) // 2
        if ok(mid):
            hi = mid
        else:
            lo = mid + 1
    return str(lo)


def _rotmin_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = sorted(rng.randint(1, 500) for _ in range(n))
    r = rng.randint(0, n - 1)
    rot = arr[r:] + arr[:r]
    return f"{n}\n" + " ".join(map(str, rot))


def _rotmin_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    lo, hi = 0, n - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if arr[mid] > arr[hi]:
            lo = mid + 1
        else:
            hi = mid
    return str(arr[lo])


# ---------------- 位运算 ----------------
def _single_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 400)))
    vals = [rng.randint(1, 10 ** 6) for _ in range(n)]
    arr = vals + vals
    lone = rng.randint(1, 10 ** 6)
    arr.append(lone)
    rng.shuffle(arr)
    return f"{len(arr)}\n" + " ".join(map(str, arr))


def _single_solve(text):
    it = iter(_ints(text))
    n = next(it)
    x = 0
    for _ in range(n):
        x ^= next(it)
    return str(x)


def _bitcount_gen(rng, s):
    n = rng.randint(1, 10)
    nums = [rng.randint(0, 10 ** 9) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, nums))


def _bitcount_solve(text):
    it = iter(_ints(text))
    n = next(it)
    return " ".join(str(bin(next(it)).count("1")) for _ in range(n))


def _maxxor_gen(rng, s):
    n = rng.randint(2, max(3, min(s, 500)))
    arr = [rng.randint(0, 10 ** 6) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _maxxor_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    best = 0
    root = [None, None]
    for x in arr:
        node = root
        for b in range(19, -1, -1):
            bit = (x >> b) & 1
            if node[bit] is None:
                node[bit] = [None, None]
            node = node[bit]
        node = root
        cur = 0
        for b in range(19, -1, -1):
            bit = (x >> b) & 1
            want = 1 - bit
            if node[want] is not None:
                cur |= 1 << b
                node = node[want]
            else:
                node = node[bit]
        best = max(best, cur)
    return str(best)


def _subxor_gen(rng, s):
    n = rng.randint(1, min(12, max(2, s // 10)))
    arr = [rng.randint(0, 63) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _subxor_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    seen = {0}
    for x in arr:
        seen |= {v ^ x for v in list(seen)}
    return str(len(seen))


# ---------------- 排序 ----------------
def _kth_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 800)))
    k = rng.randint(1, n)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n} {k}\n" + " ".join(map(str, arr))


def _kth_solve(text):
    it = iter(_ints(text))
    n = next(it); k = next(it)
    arr = sorted((next(it) for _ in range(n)), reverse=True)
    return str(arr[k - 1])


def _inv_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = [rng.randint(-10 ** 6, 10 ** 6) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _inv_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    vals = sorted(set(arr))
    idx = {v: i + 1 for i, v in enumerate(vals)}
    tree = [0] * (len(vals) + 1)

    def add(i):
        while i < len(tree):
            tree[i] += 1
            i += i & -i

    def query(i):
        s = 0
        while i > 0:
            s += tree[i]
            i -= i & -i
        return s

    total = 0
    seen = 0
    for x in reversed(arr):
        i = idx[x]
        total += query(i - 1)
        add(i)
        seen += 1
    return str(total)


def _sortstruct_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 300)))
    names = [f"stu{rng.randint(1, 9999):04d}" for _ in range(n)]
    rows = [(names[i], rng.randint(0, 100), rng.randint(15, 25)) for i in range(n)]
    return f"{n}\n" + "\n".join(f"{a} {b} {c}" for a, b, c in rows)


def _sortstruct_solve(text):
    lines = text.strip().split("\n")
    n = int(lines[0])
    rows = []
    for i in range(1, n + 1):
        name, score, age = lines[i].split()
        rows.append((-int(score), int(age), name))
    rows.sort()
    return "\n".join(f"{name} {-score} {age}" for score, age, name in rows)


# ---------------- 回溯 ----------------
def _perm_gen(rng, s):
    return str(rng.randint(1, 8))


def _perm_solve(text):
    n = int(text.strip())
    r = 1
    for i in range(2, n + 1):
        r *= i
    return str(r)


def _combsum_gen(rng, s):
    n = rng.randint(1, 8)
    arr = [rng.randint(1, 12) for _ in range(n)]
    target = rng.randint(1, 30)
    return f"{n} {target}\n" + " ".join(map(str, arr))


def _combsum_solve(text):
    it = iter(_ints(text))
    n = next(it); target = next(it)
    arr = [next(it) for _ in range(n)]
    cnt = 0

    def dfs(i, rest):
        nonlocal cnt
        if rest == 0:
            cnt += 1; return
        if i >= n or rest < 0:
            return
        for j in range(i, n):
            if arr[j] <= rest:
                dfs(j, rest - arr[j])

    dfs(0, target)
    return str(cnt)


def _queens_gen(rng, s):
    return str(rng.randint(1, 8))


def _queens_solve(text):
    n = int(text.strip())
    cols = set(); d1 = set(); d2 = set()
    cnt = 0

    def dfs(r):
        nonlocal cnt
        if r == n:
            cnt += 1; return
        for c in range(n):
            if c in cols or (r + c) in d1 or (r - c) in d2:
                continue
            cols.add(c); d1.add(r + c); d2.add(r - c)
            dfs(r + 1)
            cols.remove(c); d1.remove(r + c); d2.remove(r - c)

    dfs(0)
    return str(cnt)


def _subsets_gen(rng, s):
    n = rng.randint(1, 10)
    arr = [rng.randint(1, 100) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _subsets_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    seen = {0}
    for x in arr:
        seen |= {v + x for v in list(seen)}
    return str(len(seen))


# ---------------- 堆 ----------------
def _ksmall_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    k = rng.randint(1, n)
    arr = [rng.randint(-10 ** 6, 10 ** 6) for _ in range(n)]
    return f"{n} {k}\n" + " ".join(map(str, arr))


def _ksmall_solve(text):
    it = iter(_ints(text))
    n = next(it); k = next(it)
    arr = sorted(next(it) for _ in range(n))
    return " ".join(map(str, arr[:k]))


def _mergek_gen(rng, s):
    k = rng.randint(1, 5)
    lines = [str(k)]
    for _ in range(k):
        m = rng.randint(0, max(1, min(s, 60)))
        arr = sorted(rng.randint(-100, 100) for _ in range(m))
        lines.append(" ".join([str(m)] + list(map(str, arr))))
    return "\n".join(lines)


def _mergek_solve(text):
    lines = text.strip().split("\n")
    k = int(lines[0])
    allv = []
    for i in range(1, k + 1):
        parts = list(map(int, lines[i].split()))
        allv.extend(parts[1:])
    allv.sort()
    return " ".join(map(str, allv))


def _median_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 400)))
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _median_solve(text):
    import heapq
    it = iter(_ints(text))
    n = next(it)
    low = []  # max-heap
    high = []  # min-heap
    out = []
    for _ in range(n):
        x = next(it)
        heapq.heappush(low, -x)
        if high and -low[0] > high[0]:
            heapq.heappush(high, -heapq.heappop(low))
        if len(low) > len(high) + 1:
            heapq.heappush(high, -heapq.heappop(low))
        if len(high) > len(low):
            heapq.heappush(low, -heapq.heappop(high))
        if len(low) > len(high):
            out.append(f"{-low[0]:.1f}")
        else:
            out.append(f"{(-low[0] + high[0]) / 2:.1f}")
    return " ".join(out)


# ---------------- 栈与队列 ----------------
def _bracket_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 200)))
    chars = "()[]{}"
    return "".join(rng.choice(chars) for _ in range(n))


def _bracket_solve(text):
    s = text.strip()
    pairs = {")": "(", "]": "[", "}": "{"}
    st = []
    for ch in s:
        if ch in "([{":
            st.append(ch)
        elif ch in pairs:
            if not st or st[-1] != pairs[ch]:
                return "NO"
            st.pop()
    return "YES" if not st else "NO"


def _nextgreater_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    arr = [rng.randint(1, 1000) for _ in range(n)]
    return f"{n}\n" + " ".join(map(str, arr))


def _nextgreater_solve(text):
    it = iter(_ints(text))
    n = next(it)
    arr = [next(it) for _ in range(n)]
    res = [-1] * n
    st = []
    for i, x in enumerate(arr):
        while st and arr[st[-1]] < x:
            res[st.pop()] = x
        st.append(i)
    return " ".join(map(str, res))


def _slidemax_gen(rng, s):
    n = rng.randint(1, max(2, min(s, 600)))
    k = rng.randint(1, n)
    arr = [rng.randint(-1000, 1000) for _ in range(n)]
    return f"{n} {k}\n" + " ".join(map(str, arr))


def _slidemax_solve(text):
    from collections import deque
    it = iter(_ints(text))
    n = next(it); k = next(it)
    arr = [next(it) for _ in range(n)]
    dq = deque()
    out = []
    for i, x in enumerate(arr):
        while dq and arr[dq[-1]] <= x:
            dq.pop()
        dq.append(i)
        if dq[0] <= i - k:
            dq.popleft()
        if i >= k - 1:
            out.append(str(arr[dq[0]]))
    return " ".join(out)


def _simplify_gen(rng, s):
    parts = []
    for _ in range(rng.randint(1, 8)):
        parts.append(rng.choice(["a", "b", "c", ".", ".."]))
    return "/" + "/".join(parts)


def _simplify_solve(text):
    st = []
    for part in text.strip().split("/"):
        if part in ("", "."):
            continue
        if part == "..":
            if st:
                st.pop()
        else:
            st.append(part)
    return "/" + "/".join(st)


TYPES_A = [
    T("graph-components", "连通块计数", "基础算法", "图论", "EASY",
      "给定一张无向图，求图中连通块的数量。",
      "第一行两个整数 n m，表示点数和边数；接下来 m 行每行两个整数 u v，表示一条无向边。",
      "输出一个整数，表示连通块数量。", _components_gen, _components_solve),
    T("dijkstra", "单源最短路", "基础算法", "最短路径", "MEDIUM",
      "给定一张带正权无向图和一个起点 s，求 s 到每个点的最短距离。",
      "第一行三个整数 n m s；接下来 m 行每行三个整数 u v w，表示一条权值为 w 的无向边。",
      "输出 n 个整数，表示起点到各点的最短距离，不可达输出 -1。", _dijkstra_gen, _dijkstra_solve),
    T("topo-sort", "拓扑排序", "基础算法", "拓扑排序", "MEDIUM",
      "给定一张有向无环图，求字典序最小的拓扑序。",
      "第一行两个整数 n m；接下来 m 行每行两个整数 u v，表示一条 u 到 v 的有向边。",
      "输出字典序最小的拓扑序；若图中有环输出 -1。", _topo_gen, _topo_solve),
    T("mst", "最小生成树", "基础算法", "最小生成树", "MEDIUM",
      "给定一张无向连通图，求最小生成树的边权和。",
      "第一行两个整数 n m；接下来 m 行每行三个整数 u v w，表示一条权值为 w 的边。",
      "输出最小生成树的权值和；图不连通输出 -1。", _mst_gen, _mst_solve),
    T("cycle-detect", "有向图环检测", "基础算法", "图论", "HARD",
      "给定一张有向图，判断图中是否存在环。",
      "第一行两个整数 n m；接下来 m 行每行两个整数 u v，表示一条 u 到 v 的有向边。",
      "存在环输出 YES，否则输出 NO。", _cycle_gen, _cycle_solve),
    T("bipartite", "二分图判定", "基础算法", "图论", "MEDIUM",
      "给定一张无向图，判断它是否为二分图。",
      "第一行两个整数 n m；接下来 m 行每行两个整数 u v，表示一条无向边。",
      "是二分图输出 YES，否则输出 NO。", _bipartite_gen, _bipartite_solve),
    T("interval-schedule", "区间调度", "基础算法", "贪心", "MEDIUM",
      "给定 n 个闭区间，选择尽可能多的互不重叠区间。",
      "第一行一个整数 n；接下来 n 行每行两个整数 l r，表示区间 [l, r]。",
      "输出最多能选出的区间数量。", _interval_gen, _interval_solve),
    T("coin-change", "最少硬币数", "基础算法", "贪心", "MEDIUM",
      "给定若干种面额（保证贪心最优），求凑出指定金额所需的最少硬币数。",
      "第一行两个整数 n amount，表示面额种数与目标金额；第二行 n 个整数表示面额。",
      "输出最少硬币数；无法凑出输出 -1。", _coin_gen, _coin_solve),
    T("task-assign", "任务分配", "基础算法", "贪心", "EASY",
      "有两组各 n 个整数，将它们一一配对，使乘积之和最小。",
      "第一行一个整数 n；第二行 n 个整数；第三行 n 个整数。",
      "输出最小的乘积之和。", _assign_gen, _assign_solve),
    T("jump-game", "跳跃游戏", "基础算法", "贪心", "MEDIUM",
      "给定数组 a，从下标 0 出发，每次最多跳 a[i] 步，求到达末尾的最少跳跃次数。",
      "第一行一个整数 n；第二行 n 个整数表示数组 a。",
      "输出最少跳跃次数；无法到达输出 -1。", _jump_gen, _jump_solve),
    T("lower-bound", "第一个大于等于", "基础算法", "二分查找", "EASY",
      "给定升序数组和若干查询，求每个查询值第一个大于等于它的位置（从 1 开始）。",
      "第一行两个整数 n q；第二行 n 个升序整数；第三行 q 个查询整数。",
      "输出 q 个整数，表示位置；不存在时输出 n+1。", _lower_bound_gen, _lower_bound_solve),
    T("binary-search-index", "有序数组查找", "基础算法", "二分查找", "EASY",
      "给定升序数组和若干查询，求查询值在数组中的下标（从 1 开始）。",
      "第一行两个整数 n q；第二行 n 个升序整数；第三行 q 个查询整数。",
      "输出 q 个整数，表示下标；不存在输出 -1。", _search_gen, _search_solve),
    T("binary-answer", "分割数组最小化最大值", "基础算法", "二分查找", "HARD",
      "把数组分成连续的 k 段，使各段和的最大值最小，输出这个最小值。",
      "第一行两个整数 n k；第二行 n 个正整数。",
      "输出最小的最大段和。", _binans_gen, _binans_solve),
    T("rotate-min", "旋转数组最小值", "基础算法", "二分查找", "MEDIUM",
      "一个升序数组被旋转若干位，求其中的最小值。",
      "第一行一个整数 n；第二行 n 个整数，表示旋转后的数组。",
      "输出数组中的最小值。", _rotmin_gen, _rotmin_solve),
    T("single-number", "只出现一次的数字", "基础算法", "进制与位运算", "EASY",
      "给定 2n+1 个整数，其中 n 个数出现两次，1 个数出现一次，求这个数。",
      "第一行一个整数 m（奇数）；第二行 m 个整数。",
      "输出只出现一次的那个整数。", _single_gen, _single_solve),
    T("bit-count", "二进制中 1 的个数", "基础算法", "进制与位运算", "EASY",
      "给定 n 个非负整数，分别求它们二进制表示中 1 的个数。",
      "第一行一个整数 n；第二行 n 个非负整数。",
      "输出 n 个整数，表示每个数的二进制 1 的个数。", _bitcount_gen, _bitcount_solve),
    T("max-xor", "最大异或对", "基础算法", "进制与位运算", "HARD",
      "给定 n 个非负整数，任选两个数求异或，输出能得到的最大值。",
      "第一行一个整数 n；第二行 n 个非负整数。",
      "输出最大的异或值。", _maxxor_gen, _maxxor_solve),
    T("subset-xor", "不同子集异或值", "基础算法", "进制与位运算", "MEDIUM",
      "给定 n 个整数，求所有子集（含空集）异或值中不同值的个数。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出不同异或值的个数。", _subxor_gen, _subxor_solve),
    T("kth-largest", "第 k 大元素", "基础算法", "排序", "MEDIUM",
      "给定 n 个整数，求其中第 k 大的元素。",
      "第一行两个整数 n k；第二行 n 个整数。",
      "输出第 k 大的整数。", _kth_gen, _kth_solve),
    T("inversion-count", "逆序对数量", "基础算法", "排序", "HARD",
      "给定一个整数序列，求其中逆序对的数量。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出逆序对数量。", _inv_gen, _inv_solve),
    T("multi-key-sort", "多关键字排序", "程序设计入门", "排序", "EASY",
      "给定 n 条学生记录，按成绩降序、年龄升序、姓名升序排序后输出。",
      "第一行一个整数 n；接下来 n 行每行一个姓名、成绩、年龄。",
      "按规则输出排序后的 n 行记录，格式与原输入一致。", _sortstruct_gen, _sortstruct_solve),
    T("permutation-count", "全排列个数", "基础算法", "回溯", "MEDIUM",
      "求 1 到 n 的所有全排列的个数。",
      "一行一个整数 n。",
      "输出 n! 的值。", _perm_gen, _perm_solve),
    T("combination-sum", "组合总和计数", "基础算法", "回溯", "MEDIUM",
      "给定正整数数组和目标值，每个数可重复选取，求和为目标的组合个数。",
      "第一行两个整数 n target；第二行 n 个正整数。",
      "输出满足条件的组合数量。", _combsum_gen, _combsum_solve),
    T("n-queens", "N 皇后方案数", "基础算法", "回溯", "HARD",
      "在 n×n 的棋盘上放置 n 个皇后，使它们互不攻击，求方案数。",
      "一行一个整数 n（1≤n≤8）。",
      "输出合法方案的数量。", _queens_gen, _queens_solve),
    T("subset-sum-count", "子集和种类", "基础算法", "回溯", "EASY",
      "给定 n 个正整数，求所有子集和（含空集）中不同值的个数。",
      "第一行一个整数 n；第二行 n 个正整数。",
      "输出不同子集和的个数。", _subsets_gen, _subsets_solve),
    T("k-smallest", "最小的 k 个数", "数据结构", "堆与优先队列", "EASY",
      "给定 n 个整数，输出其中最小的 k 个数（升序）。",
      "第一行两个整数 n k；第二行 n 个整数。",
      "输出 k 个整数，按升序排列。", _ksmall_gen, _ksmall_solve),
    T("merge-k-arrays", "合并 k 个有序数组", "数据结构", "堆与优先队列", "MEDIUM",
      "给定 k 个有序数组，将它们合并成一个有序数组。",
      "第一行一个整数 k；接下来 k 行，每行第一个整数为长度，后面为该行有序数组。",
      "输出合并后的有序数组，空格分隔。", _mergek_gen, _mergek_solve),
    T("median-stream", "数据流中位数", "数据结构", "堆与优先队列", "HARD",
      "依次读入 n 个数，求每读入一个数后当前序列的中位数。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出 n 个数，表示每一步的中位数，保留 1 位小数。", _median_gen, _median_solve),
    T("brackets", "括号匹配", "数据结构", "栈与队列", "EASY",
      "给定一个只包含 ()[]{} 的字符串，判断括号是否合法匹配。",
      "一行一个字符串。",
      "合法输出 YES，否则输出 NO。", _bracket_gen, _bracket_solve),
    T("next-greater", "下一个更大元素", "数据结构", "单调栈", "MEDIUM",
      "给定数组，求每个元素右侧第一个比它大的元素，不存在则为 -1。",
      "第一行一个整数 n；第二行 n 个整数。",
      "输出 n 个整数，表示每个位置的下一个更大元素。", _nextgreater_gen, _nextgreater_solve),
    T("sliding-window-max", "滑动窗口最大值", "数据结构", "单调队列", "HARD",
      "给定数组和窗口大小 k，求每个滑动窗口中的最大值。",
      "第一行两个整数 n k；第二行 n 个整数。",
      "输出每个窗口的最大值，空格分隔。", _slidemax_gen, _slidemax_solve),
    T("simplify-path", "简化路径", "数据结构", "栈与队列", "MEDIUM",
      "给定一个 Unix 风格路径，将其简化为规范路径。",
      "一行一个路径字符串。",
      "输出简化后的规范路径，必须以 / 开头且不含多余斜杠。", _simplify_gen, _simplify_solve),
]
