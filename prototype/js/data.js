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
    favorites: [1001, 1005]
  };
})();
