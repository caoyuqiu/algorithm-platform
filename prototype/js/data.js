/* ============================================================
   算法刷题网站（AlgoJudge）· 原型模拟数据
   仅用于交互演示，正式数据由后端 / APPS 导入脚本提供
   ============================================================ */
(function () {
  "use strict";

  const languages = [
    { code: "C", label: "C17", file: "Main.c" },
    { code: "CPP", label: "C++17", file: "Main.cpp" },
    { code: "JAVA", label: "Java 17", file: "Main.java" },
    { code: "PYTHON", label: "Python 3.12", file: "Main.py" }
  ];

  const problems = [
    {
      no: 1001,
      title: "A + B Problem",
      difficulty: "EASY",
      tags: ["数学", "入门"],
      status: "SOLVED",
      passRate: 82.4,
      source: "APPS · introductory",
      timeLimitMs: 1000,
      memoryLimitMb: 256,
      description:
        "<p>给定两个整数 <code>a</code> 和 <code>b</code>，输出它们的和。</p>" +
        "<p>这是一道用来验证判题链路的入门题：读取输入、计算、输出。建议先用它跑通「提交 → 判题 → 结果」的完整流程。</p>",
      inputFormat: "一行两个整数 a 和 b，以空格分隔。",
      outputFormat: "输出一个整数，表示 a + b。",
      constraints: "-10^9 ≤ a, b ≤ 10^9",
      samples: [{ input: "1 2\n", output: "3\n", explanation: "1 + 2 = 3" }],
      templates: {
        C: [
          "#include <stdio.h>",
          "",
          "int main(void) {",
          "    long long a, b;",
          '    scanf("%lld %lld", &a, &b);',
          '    printf("%lld\\n", a + b);',
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "",
          "int main() {",
          "    long long a, b;",
          "    cin >> a >> b;",
          "    cout << a + b << '\\n';",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        long a = sc.nextLong();",
          "        long b = sc.nextLong();",
          "        System.out.println(a + b);",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: ["a, b = map(int, input().split())", "print(a + b)", ""].join("\n")
      }
    },
    {
      no: 1002,
      title: "Maximum of Three Numbers",
      difficulty: "EASY",
      tags: ["模拟", "入门"],
      status: "SOLVED",
      passRate: 76.1,
      source: "APPS · introductory",
      timeLimitMs: 1000,
      memoryLimitMb: 256,
      description:
        "<p>输入三个整数，输出其中的最大值。</p>" +
        "<p>考察基本的条件判断与最值函数的使用。</p>",
      inputFormat: "一行三个整数 a、b、c，以空格分隔。",
      outputFormat: "输出一个整数，表示三个数中的最大值。",
      constraints: "-10^9 ≤ a, b, c ≤ 10^9",
      samples: [{ input: "3 9 4\n", output: "9\n", explanation: "9 是三个数中最大的" }],
      templates: {
        C: [
          "#include <stdio.h>",
          "",
          "int main(void) {",
          "    long long a, b, c;",
          '    scanf("%lld %lld %lld", &a, &b, &c);',
          "    // TODO: 输出三个数中的最大值",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "",
          "int main() {",
          "    long long a, b, c;",
          "    cin >> a >> b >> c;",
          "    // TODO: 输出三个数中的最大值",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        long a = sc.nextLong(), b = sc.nextLong(), c = sc.nextLong();",
          "        // TODO: 输出三个数中的最大值",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: ["a, b, c = map(int, input().split())", "# TODO: 输出三个数中的最大值", ""].join("\n")
      }
    },
    {
      no: 1003,
      title: "Reverse a String",
      difficulty: "EASY",
      tags: ["字符串", "入门"],
      status: "ATTEMPTED",
      passRate: 68.5,
      source: "APPS · introductory",
      timeLimitMs: 1000,
      memoryLimitMb: 256,
      description:
        "<p>读取一行字符串，输出它的反转结果。</p>" +
        "<p>注意字符串中可能包含空格，请读取整行输入。</p>",
      inputFormat: "一行字符串，长度不超过 1000。",
      outputFormat: "输出反转后的字符串。",
      constraints: "1 ≤ 字符串长度 ≤ 1000",
      samples: [{ input: "hello\n", output: "olleh\n", explanation: null }],
      templates: {
        C: [
          "#include <stdio.h>",
          "#include <string.h>",
          "",
          "int main(void) {",
          "    char s[1005];",
          "    fgets(s, sizeof(s), stdin);",
          "    // TODO: 去掉行尾换行并反转输出",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "",
          "int main() {",
          "    string s;",
          "    getline(cin, s);",
          "    // TODO: 反转并输出 s",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        String s = sc.nextLine();",
          "        // TODO: 反转并输出 s",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: ["s = input()", "# TODO: 输出反转后的字符串", ""].join("\n")
      }
    },
    {
      no: 1004,
      title: "Count Vowels",
      difficulty: "EASY",
      tags: ["字符串"],
      status: "NONE",
      passRate: 71.2,
      source: "APPS · introductory",
      timeLimitMs: 1000,
      memoryLimitMb: 256,
      description:
        "<p>统计一行字符串中元音字母（<code>a e i o u</code>，不区分大小写）的数量。</p>",
      inputFormat: "一行字符串，可能包含空格。",
      outputFormat: "输出元音字母的个数。",
      constraints: "1 ≤ 字符串长度 ≤ 1000",
      samples: [{ input: "Hello World\n", output: "3\n", explanation: "e、o、o 共 3 个元音" }],
      templates: {
        C: [
          "#include <stdio.h>",
          "#include <ctype.h>",
          "",
          "int main(void) {",
          "    char s[1005];",
          "    fgets(s, sizeof(s), stdin);",
          "    // TODO: 统计 a/e/i/o/u 的数量（不区分大小写）",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "",
          "int main() {",
          "    string s;",
          "    getline(cin, s);",
          "    // TODO: 统计 a/e/i/o/u 的数量（不区分大小写）",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        String s = sc.nextLine().toLowerCase();",
          "        // TODO: 统计 a/e/i/o/u 的数量",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: ["s = input().lower()", "# TODO: 统计 a/e/i/o/u 的数量", ""].join("\n")
      }
    },
    {
      no: 1005,
      title: "Binary Search",
      difficulty: "MEDIUM",
      tags: ["二分", "数组"],
      status: "ATTEMPTED",
      passRate: 44.8,
      source: "APPS · interview",
      timeLimitMs: 2000,
      memoryLimitMb: 256,
      description:
        "<p>给定一个升序数组和目标值 <code>target</code>，返回目标值在数组中的下标；不存在则输出 <code>-1</code>。</p>" +
        "<p>要求使用 O(log n) 的二分查找，直接线性扫描会在大数据用例上超时。</p>",
      inputFormat: "第一行两个整数 n 和 target；第二行 n 个升序整数。",
      outputFormat: "目标值的下标（从 0 开始），不存在输出 -1。",
      constraints: "1 ≤ n ≤ 10^5，-10^9 ≤ 元素, target ≤ 10^9",
      samples: [
        { input: "5 3\n1 2 3 4 5\n", output: "2\n", explanation: "3 在下标 2" },
        { input: "5 6\n1 2 3 4 5\n", output: "-1\n", explanation: "6 不存在" }
      ],
      templates: {
        C: [
          "#include <stdio.h>",
          "",
          "int a[100005];",
          "",
          "int main(void) {",
          "    int n, target;",
          '    scanf("%d %d", &n, &target);',
          '    for (int i = 0; i < n; i++) scanf("%d", &a[i]);',
          "    // TODO: 二分查找 target，输出下标或 -1",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "",
          "int main() {",
          "    int n, target;",
          "    cin >> n >> target;",
          "    vector<int> a(n);",
          "    for (int &x : a) cin >> x;",
          "    // TODO: 二分查找 target，输出下标或 -1",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        int n = sc.nextInt(), target = sc.nextInt();",
          "        int[] a = new int[n];",
          "        for (int i = 0; i < n; i++) a[i] = sc.nextInt();",
          "        // TODO: 二分查找 target，输出下标或 -1",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: [
          "import sys",
          "",
          "def main():",
          "    input = sys.stdin.readline",
          "    n, target = map(int, input().split())",
          "    a = list(map(int, input().split()))",
          "    # TODO: 二分查找 target，输出下标或 -1",
          "",
          "if __name__ == '__main__':",
          "    main()",
          ""
        ].join("\n")
      }
    },
    {
      no: 1006,
      title: "Shortest Path",
      difficulty: "HARD",
      tags: ["图论", "最短路"],
      status: "NONE",
      passRate: 23.6,
      source: "APPS · competition",
      timeLimitMs: 2000,
      memoryLimitMb: 512,
      description:
        "<p>给定 n 个点和 m 条有向边，每条边有非负权值，求从点 1 到点 n 的最短路径长度。</p>" +
        "<p>如果无法到达，输出 <code>-1</code>。推荐使用 Dijkstra + 优先队列。</p>",
      inputFormat: "第一行 n m；接下来 m 行，每行 u v w，表示 u 到 v 有一条权值为 w 的边。",
      outputFormat: "输出 1 到 n 的最短距离，无法到达输出 -1。",
      constraints: "1 ≤ n ≤ 10^5，0 ≤ m ≤ 2×10^5，0 ≤ w ≤ 10^9",
      samples: [
        {
          input: "4 4\n1 2 2\n2 4 3\n1 3 10\n3 4 1\n",
          output: "5\n",
          explanation: "路径 1 → 2 → 4，总权值 2 + 3 = 5"
        }
      ],
      templates: {
        C: [
          "#include <stdio.h>",
          "#include <stdlib.h>",
          "",
          "int main(void) {",
          "    int n, m;",
          '    scanf("%d %d", &n, &m);',
          "    // TODO: 建图并运行 Dijkstra，输出 1 到 n 的最短路",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        CPP: [
          "#include <bits/stdc++.h>",
          "using namespace std;",
          "using ll = long long;",
          "",
          "int main() {",
          "    int n, m;",
          "    cin >> n >> m;",
          "    vector<vector<pair<int, ll>>> g(n + 1);",
          "    for (int i = 0; i < m; i++) {",
          "        int u, v; ll w;",
          "        cin >> u >> v >> w;",
          "        g[u].push_back({v, w});",
          "    }",
          "    // TODO: Dijkstra，输出 1 到 n 的最短路",
          "    return 0;",
          "}",
          ""
        ].join("\n"),
        JAVA: [
          "import java.util.*;",
          "",
          "public class Main {",
          "    public static void main(String[] args) {",
          "        Scanner sc = new Scanner(System.in);",
          "        int n = sc.nextInt(), m = sc.nextInt();",
          "        List<List<long[]>> g = new ArrayList<>();",
          "        for (int i = 0; i <= n; i++) g.add(new ArrayList<>());",
          "        for (int i = 0; i < m; i++) {",
          "            int u = sc.nextInt(), v = sc.nextInt();",
          "            long w = sc.nextLong();",
          "            g.get(u).add(new long[]{v, w});",
          "        }",
          "        // TODO: Dijkstra，输出 1 到 n 的最短路",
          "    }",
          "}",
          ""
        ].join("\n"),
        PYTHON: [
          "import sys",
          "import heapq",
          "",
          "def main():",
          "    input = sys.stdin.readline",
          "    n, m = map(int, input().split())",
          "    g = [[] for _ in range(n + 1)]",
          "    for _ in range(m):",
          "        u, v, w = map(int, input().split())",
          "        g[u].append((v, w))",
          "    # TODO: Dijkstra，输出 1 到 n 的最短路",
          "",
          "if __name__ == '__main__':",
          "    main()",
          ""
        ].join("\n")
      }
    }
  ];

  const submissions = [
    {
      id: 9527,
      problemNo: 1001,
      status: "ACCEPTED",
      language: "CPP",
      timeUsedMs: 42,
      memoryUsedKb: 36864,
      score: 100,
      compileMessage: null,
      createdAt: "2026-12-02T08:12:00Z",
      sourceCode: problems[0].templates.CPP,
      cases: [
        { testcaseId: 11, status: "ACCEPTED", timeUsedMs: 31, memoryUsedKb: 35840, message: null },
        { testcaseId: 12, status: "ACCEPTED", timeUsedMs: 42, memoryUsedKb: 36864, message: null },
        { testcaseId: 13, status: "ACCEPTED", timeUsedMs: 28, memoryUsedKb: 35432, message: null }
      ]
    },
    {
      id: 9526,
      problemNo: 1005,
      status: "WRONG_ANSWER",
      language: "JAVA",
      timeUsedMs: 61,
      memoryUsedKb: 40120,
      score: 40,
      compileMessage: null,
      createdAt: "2026-12-02T08:05:00Z",
      sourceCode: [
        "import java.util.*;",
        "",
        "public class Main {",
        "    public static void main(String[] args) {",
        "        Scanner sc = new Scanner(System.in);",
        "        int n = sc.nextInt(), target = sc.nextInt();",
        "        int[] a = new int[n];",
        "        for (int i = 0; i < n; i++) a[i] = sc.nextInt();",
        "        // 线性扫描：大数据用例会超时",
        "        for (int i = 0; i < n; i++) {",
        "            if (a[i] == target) { System.out.println(i); return; }",
        "        }",
        "        System.out.println(-1);",
        "    }",
        "}",
        ""
      ].join("\n"),
      cases: [
        { testcaseId: 41, status: "ACCEPTED", timeUsedMs: 22, memoryUsedKb: 38912, message: null },
        { testcaseId: 42, status: "WRONG_ANSWER", timeUsedMs: 61, memoryUsedKb: 40120, message: "第 1 行输出不匹配：期望 2，实际 -1" }
      ]
    },
    {
      id: 9525,
      problemNo: 1003,
      status: "COMPILE_ERROR",
      language: "C",
      timeUsedMs: null,
      memoryUsedKb: null,
      score: 0,
      compileMessage:
        "Main.c:5:5: error: expected ';' before 'return'\n    5 |     return 0;\n      |     ^~~~~~\n1 error generated.",
      createdAt: "2026-12-01T21:40:00Z",
      sourceCode: [
        "#include <stdio.h>",
        "",
        "int main(void) {",
        "    int a = 1",
        "    return 0;",
        "}",
        ""
      ].join("\n"),
      cases: []
    },
    {
      id: 9524,
      problemNo: 1001,
      status: "ACCEPTED",
      language: "JAVA",
      timeUsedMs: 38,
      memoryUsedKb: 36020,
      score: 100,
      compileMessage: null,
      createdAt: "2026-12-01T20:15:00Z",
      sourceCode: problems[0].templates.JAVA,
      cases: [
        { testcaseId: 11, status: "ACCEPTED", timeUsedMs: 30, memoryUsedKb: 35600, message: null },
        { testcaseId: 12, status: "ACCEPTED", timeUsedMs: 38, memoryUsedKb: 36020, message: null },
        { testcaseId: 13, status: "ACCEPTED", timeUsedMs: 27, memoryUsedKb: 35120, message: null }
      ]
    },
    {
      id: 9518,
      problemNo: 1002,
      status: "ACCEPTED",
      language: "PYTHON",
      timeUsedMs: 35,
      memoryUsedKb: 35512,
      score: 100,
      compileMessage: null,
      createdAt: "2026-12-01T19:02:00Z",
      sourceCode: ["a, b, c = map(int, input().split())", "print(max(a, b, c))", ""].join("\n"),
      cases: [
        { testcaseId: 21, status: "ACCEPTED", timeUsedMs: 35, memoryUsedKb: 35512, message: null },
        { testcaseId: 22, status: "ACCEPTED", timeUsedMs: 26, memoryUsedKb: 34980, message: null }
      ]
    },
    {
      id: 9510,
      problemNo: 1005,
      status: "TIME_LIMIT_EXCEEDED",
      language: "CPP",
      timeUsedMs: 2000,
      memoryUsedKb: 42880,
      score: 60,
      compileMessage: null,
      createdAt: "2026-11-30T22:31:00Z",
      sourceCode: [
        "#include <bits/stdc++.h>",
        "using namespace std;",
        "",
        "int main() {",
        "    long long s = 0;",
        "    while (true) { s++; }",
        "    return 0;",
        "}",
        ""
      ].join("\n"),
      cases: [
        { testcaseId: 41, status: "ACCEPTED", timeUsedMs: 40, memoryUsedKb: 39000, message: null },
        { testcaseId: 42, status: "TIME_LIMIT_EXCEEDED", timeUsedMs: 2000, memoryUsedKb: 42880, message: "超过 2000ms 时限" }
      ]
    },
    {
      id: 9502,
      problemNo: 1004,
      status: "WRONG_ANSWER",
      language: "C",
      timeUsedMs: 44,
      memoryUsedKb: 37210,
      score: 66,
      compileMessage: null,
      createdAt: "2026-11-30T21:10:00Z",
      sourceCode: [
        "#include <stdio.h>",
        "#include <ctype.h>",
        "",
        "int main(void) {",
        "    char s[1005];",
        "    fgets(s, sizeof(s), stdin);",
        "    int count = 0;",
        "    for (char *p = s; *p; p++) {",
        "        char c = tolower((unsigned char) *p);",
        "        if (c == 'a' || c == 'e' || c == 'i' || c == 'o') count++; // 漏了 u",
        "    }",
        '    printf("%d\\n", count);',
        "    return 0;",
        "}",
        ""
      ].join("\n"),
      cases: [
        { testcaseId: 31, status: "ACCEPTED", timeUsedMs: 33, memoryUsedKb: 36800, message: null },
        { testcaseId: 32, status: "WRONG_ANSWER", timeUsedMs: 44, memoryUsedKb: 37210, message: "第 1 行输出不匹配：期望 3，实际 2" }
      ]
    },
    {
      id: 9499,
      problemNo: 1006,
      status: "RUNTIME_ERROR",
      language: "JAVA",
      timeUsedMs: 58,
      memoryUsedKb: 38600,
      score: 50,
      compileMessage: null,
      createdAt: "2026-11-29T20:45:00Z",
      sourceCode: [
        "import java.util.*;",
        "",
        "public class Main {",
        "    public static void main(String[] args) {",
        "        int[] a = new int[1];",
        "        System.out.println(a[9]);",
        "    }",
        "}",
        ""
      ].join("\n"),
      cases: [
        { testcaseId: 51, status: "ACCEPTED", timeUsedMs: 35, memoryUsedKb: 38000, message: null },
        { testcaseId: 52, status: "RUNTIME_ERROR", timeUsedMs: 58, memoryUsedKb: 38600, message: "Exception in thread \"main\" java.lang.ArrayIndexOutOfBoundsException" }
      ]
    }
  ];

  /* ---------- 多用户 / 排名 / 比赛 / 公告 ---------- */
  const users = [
    { id: 1, nickname: "曹同学", username: "caoyu", solved: 2, weekSolved: 1, monthSolved: 2, rating: 1482, streak: 6, school: "软件工程 2024 级", joinedAt: "2026-11-12", color: "#2563eb" },
    { id: 2, nickname: "林深见鹿", username: "linshen", solved: 128, weekSolved: 9, monthSolved: 23, rating: 2106, streak: 41, school: "计算机科学与技术", joinedAt: "2026-09-03", color: "#0f766e" },
    { id: 3, nickname: "一只小码农", username: "codemon", solved: 116, weekSolved: 12, monthSolved: 27, rating: 1988, streak: 33, school: "软件工程", joinedAt: "2026-09-08", color: "#b45309" },
    { id: 4, nickname: "晚风", username: "wanfeng", solved: 104, weekSolved: 5, monthSolved: 18, rating: 1924, streak: 18, school: "人工智能", joinedAt: "2026-09-15", color: "#7c3aed" },
    { id: 5, nickname: "递归不收敛", username: "recursion", solved: 98, weekSolved: 11, monthSolved: 24, rating: 1876, streak: 27, school: "计算机科学与技术", joinedAt: "2026-09-02", color: "#be123c" },
    { id: 6, nickname: "段错误", username: "segfault", solved: 92, weekSolved: 7, monthSolved: 16, rating: 1812, streak: 12, school: "网络工程", joinedAt: "2026-09-11", color: "#0369a1" },
    { id: 7, nickname: "N 皇后", username: "nqueen", solved: 87, weekSolved: 8, monthSolved: 19, rating: 1765, streak: 22, school: "数据科学", joinedAt: "2026-09-19", color: "#a21caf" },
    { id: 8, nickname: "夜航星", username: "nightstar", solved: 81, weekSolved: 3, monthSolved: 12, rating: 1708, streak: 9, school: "软件工程", joinedAt: "2026-09-21", color: "#0e7490" },
    { id: 9, nickname: "二分查找", username: "binary", solved: 76, weekSolved: 6, monthSolved: 15, rating: 1662, streak: 14, school: "计算机科学与技术", joinedAt: "2026-09-26", color: "#4d7c0f" },
    { id: 10, nickname: "青柠", username: "lime", solved: 68, weekSolved: 4, monthSolved: 11, rating: 1601, streak: 8, school: "数字媒体技术", joinedAt: "2026-10-01", color: "#c2410c" },
    { id: 11, nickname: "栈溢出", username: "stackover", solved: 61, weekSolved: 2, monthSolved: 9, rating: 1568, streak: 5, school: "网络工程", joinedAt: "2026-10-06", color: "#1d4ed8" },
    { id: 12, nickname: "橘子汽水", username: "orange", solved: 55, weekSolved: 5, monthSolved: 13, rating: 1523, streak: 11, school: "人工智能", joinedAt: "2026-10-09", color: "#92400e" },
    { id: 13, nickname: "环状链表", username: "cycle", solved: 47, weekSolved: 1, monthSolved: 7, rating: 1476, streak: 4, school: "软件工程", joinedAt: "2026-10-14", color: "#374151" },
    { id: 14, nickname: "小满", username: "xiaoman", solved: 39, weekSolved: 3, monthSolved: 8, rating: 1421, streak: 7, school: "数据科学", joinedAt: "2026-10-18", color: "#9d174d" },
    { id: 15, nickname: "动态规划", username: "dp", solved: 32, weekSolved: 0, monthSolved: 4, rating: 1388, streak: 2, school: "计算机科学与技术", joinedAt: "2026-10-23", color: "#115e59" },
    { id: 16, nickname: "一只咸鱼", username: "saltfish", solved: 21, weekSolved: 2, monthSolved: 6, rating: 1320, streak: 3, school: "网络工程", joinedAt: "2026-10-28", color: "#6d28d9" },
    { id: 17, nickname: "初雪", username: "snow", solved: 14, weekSolved: 1, monthSolved: 3, rating: 1264, streak: 2, school: "数字媒体技术", joinedAt: "2026-11-02", color: "#0891b2" },
    { id: 18, nickname: "新手上路", username: "newbie", solved: 6, weekSolved: 1, monthSolved: 2, rating: 1182, streak: 1, school: "软件工程", joinedAt: "2026-11-20", color: "#64748b" }
  ];

  const contests = [
    {
      id: "weekly-12",
      title: "AlgoJudge 周赛 #12",
      status: "ONGOING",
      mode: "ACM",
      startAt: "2026-12-02T19:00:00+08:00",
      endAt: "2026-12-02T21:00:00+08:00",
      durationMin: 120,
      participants: 328,
      registered: 512,
      description:
        "每周固定场次，面向全站用户的算法竞赛。采用 ACM 赛制，按通过题数与罚时排名，比赛期间可以实时查看榜单。",
      problems: [
        { label: "A", no: 1001, title: "A + B Problem", solved: 211 },
        { label: "B", no: 1002, title: "Maximum of Three Numbers", solved: 186 },
        { label: "C", no: 1003, title: "Reverse a String", solved: 142 },
        { label: "D", no: 1004, title: "Count Vowels", solved: 96 },
        { label: "E", no: 1005, title: "Binary Search", solved: 54 },
        { label: "F", no: 1006, title: "Shortest Path", solved: 23 }
      ],
      standings: [
        { userId: 2, solved: 6, penalty: 214, score: 600 },
        { userId: 5, solved: 6, penalty: 268, score: 600 },
        { userId: 3, solved: 5, penalty: 187, score: 500 },
        { userId: 7, solved: 5, penalty: 233, score: 500 },
        { userId: 4, solved: 4, penalty: 156, score: 400 },
        { userId: 9, solved: 4, penalty: 201, score: 400 },
        { userId: 12, solved: 3, penalty: 122, score: 300 },
        { userId: 1, solved: 2, penalty: 96, score: 200 }
      ]
    },
    {
      id: "lanqiao-tryout",
      title: "蓝桥杯校内选拔赛",
      status: "UPCOMING",
      mode: "IOI",
      startAt: "2026-12-06T14:00:00+08:00",
      endAt: "2026-12-06T17:00:00+08:00",
      durationMin: 180,
      participants: 186,
      registered: 241,
      description:
        "面向校内学生的选拔赛，采用 IOI 赛制，按题目得分排名。题目难度覆盖入门到提高，赛后开放题解与补题。",
      problems: [
        { label: "A", no: 1001, title: "A + B Problem", solved: 0 },
        { label: "B", no: 1003, title: "Reverse a String", solved: 0 },
        { label: "C", no: 1005, title: "Binary Search", solved: 0 },
        { label: "D", no: 1006, title: "Shortest Path", solved: 0 }
      ],
      standings: []
    },
    {
      id: "winter-warmup",
      title: "寒假热身赛",
      status: "UPCOMING",
      mode: "ACM",
      startAt: "2026-12-13T19:00:00+08:00",
      endAt: "2026-12-13T22:00:00+08:00",
      durationMin: 180,
      participants: 94,
      registered: 167,
      description: "寒假集训前的热身场，题目以基础数据结构与模拟为主，适合刚接触竞赛的同学。",
      problems: [
        { label: "A", no: 1002, title: "Maximum of Three Numbers", solved: 0 },
        { label: "B", no: 1004, title: "Count Vowels", solved: 0 },
        { label: "C", no: 1005, title: "Binary Search", solved: 0 }
      ],
      standings: []
    },
    {
      id: "monthly-11",
      title: "11 月月赛",
      status: "ENDED",
      mode: "ACM",
      startAt: "2026-11-28T19:00:00+08:00",
      endAt: "2026-11-28T22:00:00+08:00",
      durationMin: 180,
      participants: 402,
      registered: 468,
      description: "11 月月赛已结束，题目与题解已开放，可前往题目页继续补题。",
      problems: [
        { label: "A", no: 1001, title: "A + B Problem", solved: 388 },
        { label: "B", no: 1002, title: "Maximum of Three Numbers", solved: 312 },
        { label: "C", no: 1003, title: "Reverse a String", solved: 244 },
        { label: "D", no: 1004, title: "Count Vowels", solved: 178 },
        { label: "E", no: 1005, title: "Binary Search", solved: 91 }
      ],
      standings: [
        { userId: 3, solved: 5, penalty: 188, score: 500 },
        { userId: 2, solved: 5, penalty: 206, score: 500 },
        { userId: 6, solved: 4, penalty: 164, score: 400 },
        { userId: 8, solved: 4, penalty: 219, score: 400 },
        { userId: 10, solved: 3, penalty: 131, score: 300 },
        { userId: 14, solved: 2, penalty: 88, score: 200 }
      ]
    },
    {
      id: "newbie-3",
      title: "新手入门赛 #3",
      status: "ENDED",
      mode: "IOI",
      startAt: "2026-11-22T14:00:00+08:00",
      endAt: "2026-11-22T17:00:00+08:00",
      durationMin: 180,
      participants: 216,
      registered: 259,
      description: "面向零基础同学的入门赛，赛后保留题目与题解，适合按题单顺序补题。",
      problems: [
        { label: "A", no: 1001, title: "A + B Problem", solved: 201 },
        { label: "B", no: 1002, title: "Maximum of Three Numbers", solved: 167 },
        { label: "C", no: 1004, title: "Count Vowels", solved: 112 }
      ],
      standings: [
        { userId: 17, solved: 3, penalty: 0, score: 300 },
        { userId: 13, solved: 3, penalty: 0, score: 300 },
        { userId: 16, solved: 2, penalty: 0, score: 200 },
        { userId: 18, solved: 2, penalty: 0, score: 200 }
      ]
    }
  ];

  const announcements = [
    { id: 1, tag: "比赛", date: "2026-12-01", title: "12 月月赛报名开启，本周日 19:00 开赛", body: "采用 ACM 赛制，共 6 道题，赛后可补题。" },
    { id: 2, tag: "系统", date: "2026-11-29", title: "判题机升级：Java 17 与 Python 3.12 已上线", body: "编译参数与运行时版本同步更新，历史提交不受影响。" },
    { id: 3, tag: "题库", date: "2026-11-26", title: "题库新增图论专题 24 题", body: "覆盖最短路、拓扑排序与并查集，可在题单页按顺序练习。" },
    { id: 4, tag: "社区", date: "2026-11-24", title: "题解发布规范与社区公约", body: "鼓励原创思路，禁止直接粘贴他人代码。" }
  ];

  /* ---------- 社区：题解 / 讨论 / 消息 / 动态 ---------- */
  const topics = [
    {
      id: 101, problemNo: 1005, type: "solution", authorId: 2, votes: 42,
      title: "二分查找的两种边界写法",
      createdAt: "2026-12-01T20:14:00+08:00",
      content: "二分最容易错的是边界。我的习惯是统一用左闭右开区间 [l, r)，循环条件写 l < r，这样区间长度每次严格减小，不会死循环。查找第一个大于等于 x 的位置时，mid 落在左半区就 l = mid + 1，否则 r = mid，最后检查 l 是否越界。",
      comments: [
        { userId: 7, text: "左闭右开确实比闭区间好写，少一个 +1。", createdAt: "2026-12-01T21:02:00+08:00" },
        { userId: 12, text: "补充一点：答案可能不存在时，最后要判断 l 是否等于 n。", createdAt: "2026-12-02T09:31:00+08:00" }
      ]
    },
    {
      id: 102, problemNo: 1005, type: "discussion", authorId: 10, votes: 6,
      title: "为什么我的 mid 会死循环？",
      createdAt: "2026-12-02T10:12:00+08:00",
      content: "我写的是 while (l <= r)，mid = (l + r) / 2，然后 r = mid。小数据能过，数据一大就卡住。是不是区间没有缩小？",
      comments: [
        { userId: 3, text: "r = mid 时如果 mid 等于 r，区间就没变化。要写 r = mid - 1，或者改成左闭右开。", createdAt: "2026-12-02T10:28:00+08:00" }
      ]
    },
    {
      id: 103, problemNo: 1001, type: "solution", authorId: 9, votes: 18,
      title: "A+B 也要注意读入和溢出",
      createdAt: "2026-11-30T16:40:00+08:00",
      content: "C++ 用 long long 接收，Python 不用担心溢出。输入可能有多余空格，用 cin >> 会自动跳过空白。输出记得换行。",
      comments: []
    },
    {
      id: 104, problemNo: 1001, type: "discussion", authorId: 18, votes: 3,
      title: "为什么这题要开 long long？",
      createdAt: "2026-11-29T19:05:00+08:00",
      content: "题目范围写着 -10^9 到 10^9，两个数相加最大 2×10^9，int 的最大值大约是 2.1×10^9，看起来刚好够，为什么题解还是建议 long long？",
      comments: [
        { userId: 5, text: "刚好够不代表安全，边界比较接近时建议直接用 long long，成本很低。", createdAt: "2026-11-29T19:22:00+08:00" }
      ]
    },
    {
      id: 105, problemNo: 1003, type: "solution", authorId: 3, votes: 25,
      title: "字符串反转的三种实现",
      createdAt: "2026-11-27T14:26:00+08:00",
      content: "C++ 可以直接 reverse(s.begin(), s.end())；Java 用 StringBuilder.reverse()；Python 用切片 s[::-1]。面试里如果要求原地修改，就双指针交换。",
      comments: []
    },
    {
      id: 106, problemNo: 1006, type: "solution", authorId: 5, votes: 37,
      title: "Dijkstra 堆优化模板与常见坑",
      createdAt: "2026-11-25T21:10:00+08:00",
      content: "存图用邻接表，距离数组初始化为 INF，起点为 0。优先队列里存 (dist, u)，弹出时如果 dist 已经过期就跳过。注意无向图要加两条边。",
      comments: [
        { userId: 6, text: "过期判断这一步很容易漏，漏了也能过样例但会变慢。", createdAt: "2026-11-25T21:44:00+08:00" }
      ]
    },
    {
      id: 107, problemNo: 1002, type: "discussion", authorId: 16, votes: 2,
      title: "三个数比大小，除了嵌套 if 还有别的写法吗？",
      createdAt: "2026-11-24T11:08:00+08:00",
      content: "我写了三层 if，感觉太啰嗦。有没有更简洁、又不容易写错的写法？",
      comments: [
        { userId: 2, text: "C++ 用 max({a, b, c})，Java 用 Math.max(Math.max(a, b), c)。", createdAt: "2026-11-24T11:20:00+08:00" }
      ]
    },
    {
      id: 108, problemNo: 1004, type: "solution", authorId: 7, votes: 14,
      title: "元音判断别漏大小写",
      createdAt: "2026-11-22T09:35:00+08:00",
      content: "把字符统一转成小写再判断，或者写一个包含 aeiou 的字符串做 find。注意输入可能带空格，按行读入。",
      comments: []
    },
    {
      id: 109, problemNo: 1005, type: "solution", authorId: 12, votes: 11,
      title: "分享一份 Java 二分模板",
      createdAt: "2026-11-21T18:50:00+08:00",
      content: "int l = 0, r = n; while (l < r) { int mid = l + (r - l) / 2; if (a[mid] < target) l = mid + 1; else r = mid; } 这样写不会溢出，也不需要额外判断。",
      comments: []
    },
    {
      id: 110, problemNo: 1006, type: "discussion", authorId: 15, votes: 4,
      title: "图论入门应该先刷哪些题？",
      createdAt: "2026-11-20T15:22:00+08:00",
      content: "刚学完存图，想按顺序练。除了最短路，还需要先补并查集和拓扑排序吗？",
      comments: [
        { userId: 2, text: "建议顺序：存图 → BFS/DFS → 拓扑排序 → 并查集 → 最短路。", createdAt: "2026-11-20T15:40:00+08:00" }
      ]
    }
  ];

  const messages = [
    { id: 1, type: "reply", title: "林深见鹿 回复了你的讨论", body: "r = mid 时如果 mid 等于 r，区间就没变化，建议改成左闭右开。", createdAt: "2026-12-02T10:28:00+08:00", read: false, link: "#/problems/1005?tab=discussions" },
    { id: 2, type: "like", title: "你的题解获得了 5 个赞", body: "「二分查找的两种边界写法」收到新的点赞。", createdAt: "2026-12-02T09:12:00+08:00", read: false, link: "#/problems/1005?tab=solutions" },
    { id: 3, type: "contest", title: "蓝桥杯校内选拔赛将在明天开赛", body: "12 月 6 日 14:00 开始，已报名的同学请提前 10 分钟进入比赛页面。", createdAt: "2026-12-02T08:30:00+08:00", read: false, link: "#/contests/lanqiao-tryout" },
    { id: 4, type: "reply", title: "一只小码农 评论了你的题解", body: "补充一点：答案可能不存在时，最后要判断 l 是否等于 n。", createdAt: "2026-12-01T21:02:00+08:00", read: true, link: "#/problems/1005?tab=solutions" },
    { id: 5, type: "system", title: "判题机升级完成", body: "Java 17 与 Python 3.12 已上线，历史提交不受影响。", createdAt: "2026-11-29T18:00:00+08:00", read: true, link: "" },
    { id: 6, type: "contest", title: "11 月月赛成绩已公布", body: "你参加了 11 月月赛，最终排名第 8，Rating +24。", createdAt: "2026-11-29T12:00:00+08:00", read: true, link: "#/contests/monthly-11?tab=standings" }
  ];

  const activities = [
    { id: 1, userId: 2, type: "AC", problemNo: 1006, createdAt: "2026-12-02T11:02:00+08:00", text: "通过了「Shortest Path」" },
    { id: 2, userId: 3, type: "solution", problemNo: 1003, createdAt: "2026-12-02T10:35:00+08:00", text: "发布了题解「字符串反转的三种实现」" },
    { id: 3, userId: 5, type: "AC", problemNo: 1005, createdAt: "2026-12-02T09:48:00+08:00", text: "通过了「Binary Search」" },
    { id: 4, userId: 9, type: "solution", problemNo: 1001, createdAt: "2026-12-02T09:05:00+08:00", text: "发布了题解「A+B 也要注意读入和溢出」" },
    { id: 5, userId: 7, type: "badge", problemNo: null, createdAt: "2026-12-01T22:20:00+08:00", text: "获得了成就「连续 30 天」" },
    { id: 6, userId: 3, type: "contest", problemNo: null, createdAt: "2026-12-01T20:00:00+08:00", text: "报名了「蓝桥杯校内选拔赛」" },
    { id: 7, userId: 2, type: "solution", problemNo: 1005, createdAt: "2026-12-01T20:14:00+08:00", text: "发布了题解「二分查找的两种边界写法」" },
    { id: 8, userId: 12, type: "AC", problemNo: 1004, createdAt: "2026-12-01T18:40:00+08:00", text: "通过了「Count Vowels」" },
    { id: 9, userId: 10, type: "discussion", problemNo: 1005, createdAt: "2026-12-01T17:26:00+08:00", text: "发起了讨论「为什么我的 mid 会死循环？」" },
    { id: 10, userId: 6, type: "AC", problemNo: 1006, createdAt: "2026-12-01T15:12:00+08:00", text: "通过了「Shortest Path」" }
  ];

  window.DB = {
    user: {
      id: 1,
      nickname: "曹同学",
      username: "caoyu",
      email: "2039274380@qq.com",
      role: "USER",
      joinedAt: "2026-11-12",
      bio: "正在从第一道 A+B 开始刷题。"
    },
    languages: languages,
    tags: ["数学", "模拟", "字符串", "二分", "数组", "图论", "入门"],
    problems: problems,
    submissions: submissions,
    favorites: [1001, 1005],
    users: users,
    contests: contests,
    announcements: announcements,
    dailyProblemNo: 1005,
    topics: topics,
    messages: messages,
    activities: activities
  };
})();
