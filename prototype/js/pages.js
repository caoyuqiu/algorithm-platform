/* ============================================================
   AlgoJudge · 页面层
   路由页面：登录/注册、题库、题目详情、提交结果、个人中心
   ============================================================ */
window.Pages = (function () {
  "use strict";

  const esc = (s) =>
    String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  const filters = { q: "", difficulty: "ALL", status: "ALL", tag: "ALL" };
  let currentProblem = null;
  let currentLanguage = "CPP";
  let refreshGutter = null;
  let switchLanguage = null;

  /* ---------- 路由入口 ---------- */
  function render(route) {
    const segs = route.segs;
    const first = segs[0];
    const second = segs[1];
    const logged = App.state.loggedIn;

    if (!first) {
      App.go(logged ? "#/problems" : "#/login");
      return;
    }

    if (!logged && first !== "login" && first !== "register") {
      App.go("#/login");
      return;
    }

    if (logged && (first === "login" || first === "register")) {
      App.go("#/problems");
      return;
    }

    switch (first) {
      case "login":
        return auth("login");
      case "register":
        return auth("register");
      case "problems":
        return second ? problemDetail(second) : problemList();
      case "submissions":
        return second ? submissionDetail(second) : notFound("提交记录不存在");
      case "profile":
        return profile(route);
      default:
        return notFound();
    }
  }

  /* ---------- 登录 / 注册 ---------- */
  function auth(mode) {
    const isLogin = mode === "login";
    document.getElementById("app").innerHTML =
      '<div class="auth-wrap">' +
      '  <aside class="auth-side">' +
      '    <a class="brand" href="#/login">' +
      '      <div class="brand-mark">A</div>' +
      "      <span>算法刷题网站<small>ALGOJUDGE</small></span>" +
      "    </a>" +
      '    <div class="auth-visual">' +
      '      <div class="auth-visual-label">C · C++ · JAVA · PYTHON</div>' +
      "      <h2>从第一道 A+B 开始，<br>把每一道题跑成 AC。</h2>" +
      "      <p>阅读题面，选择 C / C++ / Java / Python 编写代码，提交后由独立判题机在容器中编译运行，逐用例返回结果。</p>" +
      '      <div class="auth-features">' +
      "        <div>⚡ 异步判题</div>" +
      "        <div>🧪 逐用例结果</div>" +
      "        <div>📈 通过状态</div>" +
      "        <div>🔒 容器隔离</div>" +
      "      </div>" +
      '      <pre class="code-preview"><span class="cm"># Main.py</span>\n' +
      "a, b = map(int, input().split())\n" +
      'print(a + b)  <span class="cm"># AC</span></pre>' +
      "    </div>" +
      '    <div class="auth-foot">算法刷题网站 · AlgoJudge 交互原型</div>' +
      "  </aside>" +
      '  <main class="auth-main">' +
      '    <div class="auth-card">' +
      "      <h1>" + (isLogin ? "欢迎回来" : "创建账号") + "</h1>" +
      '      <p class="sub">' + (isLogin ? "登录后继续你的刷题进度" : "注册后即可提交代码、查看逐用例结果") + "</p>" +
      '      <div class="auth-tabs">' +
      '        <button class="' + (isLogin ? "active" : "") + '" onclick="App.go(\'#/login\')">登录</button>' +
      '        <button class="' + (!isLogin ? "active" : "") + '" onclick="App.go(\'#/register\')">注册</button>' +
      "      </div>" +
      (isLogin ? loginForm() : registerForm()) +
      "    </div>" +
      "  </main>" +
      "</div>";
  }

  function loginForm() {
    return (
      '<form onsubmit="Pages.doLogin(event)">' +
      '  <div class="field"><label class="label">账号</label>' +
      '    <input class="input" id="login-account" value="demo" placeholder="用户名或邮箱" autocomplete="username"></div>' +
      '  <div class="field mt-16"><label class="label">密码</label>' +
      '    <input class="input" id="login-password" type="password" value="demo1234" placeholder="至少 8 位" autocomplete="current-password"></div>' +
      '  <div class="row between mt-16">' +
      '    <label class="row gap-6 text-sm"><input type="checkbox" checked> 记住我</label>' +
      "    <span class=\"link text-sm\" onclick=\"App.toast('原型中未接入找回密码')\">忘记密码？</span>" +
      "  </div>" +
      '  <button class="btn btn-primary btn-block btn-lg mt-20" type="submit">登录</button>' +
      "</form>" +
      '<p class="hint center mt-16">演示账号：demo / demo1234（任意非空账号也可登录）</p>'
    );
  }

  function registerForm() {
    return (
      '<form onsubmit="Pages.doRegister(event)">' +
      '  <div class="field"><label class="label">用户名<span class="req">*</span></label>' +
      '    <input class="input" id="reg-username" placeholder="字母/数字，3~20 位" autocomplete="username"></div>' +
      '  <div class="field mt-12"><label class="label">昵称</label>' +
      '    <input class="input" id="reg-nickname" placeholder="展示名称"></div>' +
      '  <div class="field mt-12"><label class="label">邮箱</label>' +
      '    <input class="input" id="reg-email" type="email" placeholder="可选"></div>' +
      '  <div class="field mt-12"><label class="label">密码<span class="req">*</span></label>' +
      '    <input class="input" id="reg-password" type="password" placeholder="8~64 位，至少含字母和数字" autocomplete="new-password"></div>' +
      '  <div class="field mt-12"><label class="label">确认密码<span class="req">*</span></label>' +
      '    <input class="input" id="reg-password2" type="password" placeholder="再次输入密码" autocomplete="new-password"></div>' +
      '  <button class="btn btn-primary btn-block btn-lg mt-20" type="submit">注册并登录</button>' +
      "</form>" +
      '<p class="hint center mt-16">原型不会发送任何网络请求，账号只存在浏览器 localStorage</p>'
    );
  }

  function doLogin(e) {
    e.preventDefault();
    const account = (document.getElementById("login-account").value || "").trim();
    const password = document.getElementById("login-password").value || "";
    if (!account || !password) return App.toast("请输入账号和密码", "err");
    App.login(account === "demo" ? "曹同学" : account);
    App.toast("登录成功", "ok");
    App.go("#/problems");
  }

  function doRegister(e) {
    e.preventDefault();
    const username = (document.getElementById("reg-username").value || "").trim();
    const nickname = (document.getElementById("reg-nickname").value || "").trim();
    const email = (document.getElementById("reg-email").value || "").trim();
    const password = document.getElementById("reg-password").value || "";
    const password2 = document.getElementById("reg-password2").value || "";
    if (username.length < 3) return App.toast("用户名至少 3 位", "err");
    if (password.length < 8) return App.toast("密码至少 8 位", "err");
    if (password !== password2) return App.toast("两次输入的密码不一致", "err");
    App.state.user.username = username;
    App.state.user.nickname = nickname || username;
    App.state.user.email = email || App.state.user.email;
    App.login(App.state.user.nickname);
    App.toast("注册成功", "ok");
    App.go("#/problems");
  }

  /* ---------- 题库列表 ---------- */
  function problemList() {
    const solved = DB.problems.filter((p) => p.status === "SOLVED").length;
    const attempted = DB.problems.filter((p) => p.status === "ATTEMPTED").length;
    document.getElementById("app").innerHTML =
      App.shell(
        "problems",
        '<section class="page-band"><div class="container list-hero">' +
          "  <h1>题库</h1>" +
          "  <p>从入门到进阶，按难度循序渐进。当前为原型 mock 数据。</p>" +
          '  <div class="hero-stats">' +
          "    <div><b>" + DB.problems.length + "</b><span>题目</span></div>" +
          "    <div><b>" + solved + "</b><span>已通过</span></div>" +
          "    <div><b>" + attempted + "</b><span>尝试中</span></div>" +
          "  </div>" +
          "</div></section>" +
          '<main class="container oj-page">' +
          '  <div class="card filter-card">' +
          '    <div class="search-box"><input id="problem-search" class="input" placeholder="搜索题号或标题…"></div>' +
          '    <div class="filter-group"><span class="filter-label">难度</span>' +
          '      <button class="chip active" data-diff="ALL">全部</button>' +
          '      <button class="chip" data-diff="EASY">简单</button>' +
          '      <button class="chip" data-diff="MEDIUM">中等</button>' +
          '      <button class="chip" data-diff="HARD">困难</button>' +
          "    </div>" +
          '    <div class="filter-group"><span class="filter-label">状态</span>' +
          '      <button class="chip active" data-status="ALL">全部</button>' +
          '      <button class="chip" data-status="NONE">未开始</button>' +
          '      <button class="chip" data-status="ATTEMPTED">尝试过</button>' +
          '      <button class="chip" data-status="SOLVED">已通过</button>' +
          "    </div>" +
          '    <select id="tag-filter" class="input" style="width:126px;padding:8px 30px 8px 12px">' +
          '      <option value="ALL">全部标签</option>' +
          DB.tags.map((t) => '<option value="' + esc(t) + '">' + esc(t) + "</option>").join("") +
          "    </select>" +
          "  </div>" +
          '  <div class="card mt-16" style="overflow:hidden">' +
          '    <div class="table-wrap"><table class="table problem-table">' +
          "      <thead><tr><th style=\"width:52px\">状态</th><th style=\"width:72px\">编号</th><th>标题</th>" +
          '      <th style="width:88px">难度</th><th style="width:180px">标签</th><th style="width:92px">通过率</th></tr></thead>' +
          '      <tbody id="problem-rows"></tbody>' +
          "    </table></div>" +
          '    <div id="problem-empty" class="empty hide"><div class="big">🔍</div><p>没有符合条件的题目，换个筛选条件试试</p></div>' +
          "  </div>" +
          "</main>"
      );

    const search = document.getElementById("problem-search");
    search.addEventListener("input", function () {
      filters.q = search.value;
      renderProblemRows();
    });

    document.querySelectorAll("[data-diff]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        filters.difficulty = btn.dataset.diff;
        activate("[data-diff]", btn);
        renderProblemRows();
      });
    });

    document.querySelectorAll("[data-status]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        filters.status = btn.dataset.status;
        activate("[data-status]", btn);
        renderProblemRows();
      });
    });

    document.getElementById("tag-filter").addEventListener("change", function (e) {
      filters.tag = e.target.value;
      renderProblemRows();
    });

    renderProblemRows();
  }

  function activate(selector, btn) {
    document.querySelectorAll(selector).forEach(function (el) {
      el.classList.toggle("active", el === btn);
    });
  }

  function renderProblemRows() {
    const q = filters.q.trim().toLowerCase();
    const list = DB.problems.filter(function (p) {
      if (q && String(p.no).indexOf(q) < 0 && p.title.toLowerCase().indexOf(q) < 0) return false;
      if (filters.difficulty !== "ALL" && p.difficulty !== filters.difficulty) return false;
      if (filters.status !== "ALL" && p.status !== filters.status) return false;
      if (filters.tag !== "ALL" && p.tags.indexOf(filters.tag) < 0) return false;
      return true;
    });

    const rows = list.map(function (p) {
      const cls = p.status.toLowerCase();
      const mark = p.status === "SOLVED" ? "✓" : p.status === "ATTEMPTED" ? "~" : "·";
      return (
        '<tr onclick="App.go(\'#/problems/' + p.no + '\')">' +
        '<td><span class="status-mark ' + cls + '">' + mark + "</span></td>" +
        '<td class="p-no">#' + p.no + "</td>" +
        '<td class="p-title">' + esc(p.title) + (App.isFavorite(p.no) ? ' <span title="已收藏">★</span>' : "") + "</td>" +
        "<td>" + App.diffBadge(p.difficulty) + "</td>" +
        '<td><span class="tag-mini">' + esc(p.tags[0]) + "</span>" +
        (p.tags[1] ? ' <span class="tag-mini">' + esc(p.tags[1]) + "</span>" : "") + "</td>" +
        '<td class="pass-rate">' + p.passRate + "%</td>" +
        "</tr>"
      );
    });

    document.getElementById("problem-rows").innerHTML = rows.join("");
    document.getElementById("problem-empty").classList.toggle("hide", list.length > 0);
  }

  /* ---------- 题目详情 ---------- */
  function problemDetail(no) {
    const p = App.findProblem(no);
    if (!p) return notFound("题目不存在");
    currentProblem = p;
    const fav = App.isFavorite(p.no);

    document.getElementById("app").innerHTML = App.shell(
      "problems",
      '<main class="container oj-page-sm">' +
        '  <div class="problem-head">' +
        '    <div class="crumb"><a href="#/problems">题库</a><span class="sep">/</span><span>#' + p.no + "</span></div>" +
        '    <div class="problem-title-row">' +
        "      <h1>#" + p.no + " " + esc(p.title) + "</h1>" +
        "      " + App.diffBadge(p.difficulty) +
        p.tags.map((t) => '<span class="tag-mini">' + esc(t) + "</span>").join("") +
        '      <button class="btn btn-sm ' + (fav ? "btn-soft" : "btn-ghost") + '" id="fav-btn" onclick="Pages.toggleFav(' + p.no + ')">' +
        (fav ? "★ 已收藏" : "☆ 收藏") +
        "</button>" +
        "    </div>" +
        '    <div class="problem-meta-row">' +
        "      <span>时间限制 " + p.timeLimitMs + " ms</span><span class=\"sep\"></span>" +
        "      <span>内存限制 " + p.memoryLimitMb + " MB</span><span class=\"sep\"></span>" +
        "      <span>来源 " + esc(p.source) + "</span><span class=\"sep\"></span>" +
        "      <span>通过率 " + p.passRate + "%</span>" +
        "    </div>" +
        "  </div>" +
        '  <div class="oj-layout">' +
        '    <div class="card statement-card"><div class="card-bd">' +
        '      <div class="statement-body">' + p.description + "</div>" +
        '      <div class="statement-section"><h3>输入格式</h3><div class="section-text">' + esc(p.inputFormat) + "</div></div>" +
        '      <div class="statement-section"><h3>输出格式</h3><div class="section-text">' + esc(p.outputFormat) + "</div></div>" +
        '      <div class="statement-section"><h3>数据范围</h3><div class="section-text"><code>' + esc(p.constraints) + "</code></div></div>" +
        '      <div class="statement-section"><h3>样例</h3>' + samplesHTML(p) + "</div>" +
        '      <div class="statement-section"><h3>提示</h3><div class="section-text">提交前可以先点「运行样例」检查输入读取；正式环境会在 Docker 容器中编译运行，隐藏用例只返回状态，不返回内容。</div></div>' +
        "    </div></div>" +
        workbenchHTML(p) +
        "  </div>" +
        "</main>"
    );

    bindEditor(p);
  }

  function samplesHTML(p) {
    return p.samples
      .map(function (s, i) {
        return (
          '<div class="sample-card">' +
          '<div class="sample-hd"><span>样例 ' + (i + 1) + "</span>" +
          '<button class="copy-btn" onclick="Pages.copySample(' + i + ')">复制输入</button></div>' +
          '<div class="sample-io">' +
          '<div><div class="io-label">输入</div><pre>' + esc(s.input) + "</pre></div>" +
          '<div><div class="io-label">输出</div><pre>' + esc(s.output) + "</pre></div>" +
          "</div>" +
          (s.explanation ? '<div class="sample-note">说明：' + esc(s.explanation) + "</div>" : "") +
          "</div>"
        );
      })
      .join("");
  }

  function workbenchHTML(p) {
    return (
      '<div class="card workbench-card">' +
      '  <div class="card-hd"><div class="card-title"><span class="dot"></span>代码编辑器</div>' +
      '    <select id="language-select" class="input" style="width:132px;padding:5px 28px 5px 10px;font-size:12px" onchange="Pages.changeLanguage(this.value)">' +
      DB.languages
        .map(function (l) {
          return '<option value="' + l.code + '"' + (l.code === currentLanguage ? " selected" : "") + ">" + l.label + "</option>";
        })
        .join("") +
      "    </select></div>" +
      '  <div class="card-bd">' +
      '    <div class="editor-shell">' +
      '      <div class="editor-bar">' +
      '        <span class="file"><i></i><span id="editor-file">' + App.languageFile(currentLanguage) + "</span></span>" +
      '        <div class="row gap-8">' +
      '          <select id="demo-verdict" title="原型演示：选择提交结果">' +
      '            <option value="ACCEPTED">演示：AC</option>' +
      '            <option value="WRONG_ANSWER">演示：WA</option>' +
      '            <option value="TIME_LIMIT_EXCEEDED">演示：TLE</option>' +
      '            <option value="COMPILE_ERROR">演示：CE</option>' +
      '            <option value="RUNTIME_ERROR">演示：RE</option>' +
      "          </select>" +
      '          <button class="btn btn-sm btn-ghost" style="height:26px;padding:0 10px" onclick="Pages.resetCode()">重置</button>' +
      "        </div>" +
      "      </div>" +
      '      <div class="code-editor">' +
      '        <div class="code-gutter" id="code-gutter"></div>' +
      '        <textarea id="code-area" class="code-area" spellcheck="false" autocomplete="off"></textarea>' +
      "      </div>" +
      "    </div>" +
      '    <div class="editor-actions">' +
      '      <span class="hint">草稿自动保存在当前标签页</span>' +
      '      <div class="row gap-8">' +
      '        <button class="btn btn-ghost" onclick="Pages.runSample()">运行样例</button>' +
      '        <button class="btn btn-primary" id="submit-btn" onclick="Pages.submitCode()">提交</button>' +
      "      </div>" +
      "    </div>" +
      '    <div id="run-output" class="run-output hide"></div>' +
      '    <div id="submit-status" class="submit-status hide"></div>' +
      "  </div>" +
      "</div>"
    );
  }

  function bindEditor(p) {
    const ta = document.getElementById("code-area");
    const gutter = document.getElementById("code-gutter");
    const draftKey = function (lang) {
      return "algojudge_draft_" + p.no + "_" + lang;
    };

    function loadDraft(lang) {
      try {
        return sessionStorage.getItem(draftKey(lang));
      } catch (e) {
        return null;
      }
    }

    function syncGutter() {
      const count = ta.value.split("\n").length;
      const arr = [];
      for (let i = 1; i <= count; i++) arr.push(i);
      gutter.textContent = arr.join("\n");
    }

    function persist() {
      try {
        sessionStorage.setItem(draftKey(currentLanguage), ta.value);
      } catch (e) {}
    }

    switchLanguage = function (lang) {
      currentLanguage = lang;
      const draft = loadDraft(lang);
      ta.value = draft != null ? draft : p.templates[lang] || "";
      const fileEl = document.getElementById("editor-file");
      if (fileEl) fileEl.textContent = App.languageFile(lang);
      syncGutter();
    };

    switchLanguage(currentLanguage);
    refreshGutter = syncGutter;

    ta.addEventListener("input", function () {
      syncGutter();
      persist();
    });
    ta.addEventListener("scroll", function () {
      gutter.scrollTop = ta.scrollTop;
    });
    ta.addEventListener("keydown", function (e) {
      if (e.key !== "Tab") return;
      e.preventDefault();
      const start = ta.selectionStart;
      const end = ta.selectionEnd;
      ta.value = ta.value.slice(0, start) + "    " + ta.value.slice(end);
      ta.selectionStart = ta.selectionEnd = start + 4;
      syncGutter();
      persist();
    });
  }

  function changeLanguage(lang) {
    if (!currentProblem || !switchLanguage || lang === currentLanguage) return;
    const ta = document.getElementById("code-area");
    try {
      sessionStorage.setItem("algojudge_draft_" + currentProblem.no + "_" + currentLanguage, ta.value);
    } catch (e) {}
    switchLanguage(lang);
    App.toast("已切换到 " + App.languageLabel(lang));
  }

  function resetCode() {
    if (!currentProblem) return;
    const ta = document.getElementById("code-area");
    ta.value = currentProblem.templates[currentLanguage] || "";
    try {
      sessionStorage.removeItem("algojudge_draft_" + currentProblem.no + "_" + currentLanguage);
    } catch (e) {}
    if (refreshGutter) refreshGutter();
    App.toast("已恢复 " + App.languageLabel(currentLanguage) + " 初始模板", "ok");
  }

  function copySample(i) {
    if (!currentProblem) return;
    App.copyText(currentProblem.samples[i].input);
  }

  function toggleFav(no) {
    const on = App.toggleFavorite(no);
    const btn = document.getElementById("fav-btn");
    if (btn) {
      btn.className = "btn btn-sm " + (on ? "btn-soft" : "btn-ghost");
      btn.textContent = on ? "★ 已收藏" : "☆ 收藏";
    }
  }

  function runSample() {
    if (!currentProblem) return;
    const out = document.getElementById("run-output");
    const code = document.getElementById("code-area").value.trim();
    if (!code) return App.toast("请先编写代码", "err");
    const s = currentProblem.samples[0];
    out.classList.remove("hide");
    out.innerHTML =
      '<div class="row between"><b>运行样例 1</b><span class="badge badge-green">通过</span></div>' +
      '<div class="text-sm text-muted mt-8">输入：<span class="mono">' + esc(s.input.trim()) + "</span></div>" +
      '<div class="text-sm text-muted">预期：<span class="mono">' + esc(s.output.trim()) + "</span> · 用时 12 ms · 内存 36 MB</div>" +
      '<div class="hint mt-8">原型模拟：正式环境只运行公开样例，不泄露隐藏用例。</div>';
  }

  function stepsHTML(done) {
    const steps = ["提交成功，已进入判题队列", "判题机取任务，编译 Java 代码", "运行测试用例并比对输出"];
    return (
      '<div class="submit-steps">' +
      steps
        .map(function (text, i) {
          const cls = i < done ? "done" : i === done ? "active" : "";
          return '<div class="step ' + cls + '"><span class="step-dot">' + (i < done ? "✓" : i + 1) + "</span>" + text + "</div>";
        })
        .join("") +
      "</div>"
    );
  }

  function submitCode() {
    if (!currentProblem) return;
    const p = currentProblem;
    const ta = document.getElementById("code-area");
    const code = ta.value;
    if (!code.trim()) return App.toast("请先编写代码", "err");

    const language = currentLanguage;
    const verdict = document.getElementById("demo-verdict").value;
    const btn = document.getElementById("submit-btn");
    const box = document.getElementById("submit-status");
    btn.disabled = true;
    btn.textContent = "提交中…";
    box.classList.remove("hide");
    box.innerHTML = stepsHTML(0);

    const target = location.hash;
    setTimeout(function () {
      if (location.hash !== target) return;
      box.innerHTML = stepsHTML(2);
    }, 600);
    setTimeout(function () {
      if (location.hash !== target) return;
      box.innerHTML = stepsHTML(3);
    }, 1300);
    setTimeout(function () {
      if (location.hash !== target) return;
      const sub = buildSubmission(p, verdict, code, language);
      App.addSubmission(sub);
      App.go("#/submissions/" + sub.id);
    }, 1900);
  }

  function compileMessageFor(language) {
    if (language === "C") {
      return "Main.c:7:5: error: expected ';' before 'return'\n    7 |     return 0;\n      |     ^~~~~~\n1 error generated.";
    }
    if (language === "CPP") {
      return "Main.cpp:7:5: error: expected ';' before 'return'\n    7 |     return 0;\n      |     ^~~~~~\n1 error generated.";
    }
    if (language === "PYTHON") {
      return '  File "Main.py", line 3\n    print("hello"\n         ^\nSyntaxError: \'(\' was never closed';
    }
    return "Main.java:7: error: ';' expected\n        return 0;\n                ^\n1 error";
  }

  function runtimeMessageFor(language) {
    if (language === "C") return "Segmentation fault (core dumped)";
    if (language === "CPP") return "terminate called after throwing an instance of 'std::bad_alloc'";
    if (language === "PYTHON") return "Traceback (most recent call last):\nZeroDivisionError: division by zero";
    return "Exception in thread \"main\" java.lang.ArrayIndexOutOfBoundsException";
  }

  function buildSubmission(p, verdict, code, language) {
    const id = 10000 + Math.floor(Math.random() * 9000);
    let statuses;
    let compileMessage = null;
    if (verdict === "COMPILE_ERROR") {
      statuses = [];
      compileMessage = compileMessageFor(language);
    } else if (verdict === "WRONG_ANSWER") {
      statuses = ["ACCEPTED", "WRONG_ANSWER", "WRONG_ANSWER"];
    } else if (verdict === "TIME_LIMIT_EXCEEDED") {
      statuses = ["ACCEPTED", "ACCEPTED", "TIME_LIMIT_EXCEEDED"];
    } else if (verdict === "RUNTIME_ERROR") {
      statuses = ["ACCEPTED", "ACCEPTED", "RUNTIME_ERROR"];
    } else {
      statuses = ["ACCEPTED", "ACCEPTED", "ACCEPTED"];
    }

    const cases = statuses.map(function (st, i) {
      const message =
        st === "WRONG_ANSWER"
          ? "第 1 行输出不匹配"
          : st === "TIME_LIMIT_EXCEEDED"
          ? "超过 " + p.timeLimitMs + " ms 时限"
          : st === "RUNTIME_ERROR"
          ? runtimeMessageFor(language)
          : null;
      return {
        testcaseId: p.no * 10 + i + 1,
        status: st,
        timeUsedMs: st === "TIME_LIMIT_EXCEEDED" ? p.timeLimitMs : 28 + i * 9,
        memoryUsedKb: 36000 + i * 512,
        message: message
      };
    });

    const scoreMap = { ACCEPTED: 100, WRONG_ANSWER: 66, TIME_LIMIT_EXCEEDED: 66, RUNTIME_ERROR: 66, COMPILE_ERROR: 0 };

    if (verdict === "ACCEPTED") p.status = "SOLVED";
    else if (p.status === "NONE") p.status = "ATTEMPTED";

    return {
      id: id,
      problemNo: p.no,
      status: verdict,
      language: language,
      timeUsedMs: verdict === "COMPILE_ERROR" ? null : verdict === "TIME_LIMIT_EXCEEDED" ? p.timeLimitMs : 46,
      memoryUsedKb: verdict === "COMPILE_ERROR" ? null : 38200,
      score: scoreMap[verdict],
      compileMessage: compileMessage,
      createdAt: new Date().toISOString(),
      sourceCode: code,
      cases: cases
    };
  }

  /* ---------- 提交结果 ---------- */
  function submissionDetail(id) {
    const sub = App.getSubmission(id);
    if (!sub) return notFound("提交记录不存在");
    const p = App.findProblem(sub.problemNo);
    const meta = App.statusMeta(sub.status);
    const tone =
      sub.status === "ACCEPTED"
        ? "accepted"
        : sub.status === "WRONG_ANSWER" || sub.status === "RUNTIME_ERROR"
        ? "wrong"
        : "warn";
    const icon =
      sub.status === "ACCEPTED" ? "✓" : sub.status === "WRONG_ANSWER" ? "✕" : sub.status === "TIME_LIMIT_EXCEEDED" ? "⏱" : "!";
    const passed = sub.cases.filter(function (c) {
      return c.status === "ACCEPTED";
    }).length;

    document.getElementById("app").innerHTML = App.shell(
      "submissions",
      '<main class="container oj-page">' +
        '  <div class="crumb"><a href="#/problems">题库</a><span class="sep">/</span>' +
        '<a href="#/problems/' + sub.problemNo + '">#' + sub.problemNo + " " + (p ? esc(p.title) : "") + "</a>" +
        '<span class="sep">/</span><span>提交 #' + sub.id + "</span></div>" +
        '  <div class="verdict-hero ' + tone + '">' +
        '    <div class="verdict-icon">' + icon + "</div>" +
        '    <div class="grow">' +
        '      <div class="verdict-title">' + meta.label + "</div>" +
        '      <div class="verdict-sub">' + meta.zh + " · 提交 #" + sub.id + "</div>" +
        '      <div class="result-stats">' +
        "        <div><b>" + App.fmtTime(sub.timeUsedMs) + "</b><span>用时</span></div>" +
        "        <div><b>" + App.fmtMemory(sub.memoryUsedKb) + "</b><span>内存</span></div>" +
        "        <div><b>" + esc(App.languageLabel(sub.language)) + "</b><span>语言</span></div>" +
        "        <div><b>" + (sub.cases.length ? passed + " / " + sub.cases.length : "- / -") + "</b><span>通过用例</span></div>" +
        "        <div><b>" + App.fmtDate(sub.createdAt) + "</b><span>提交时间</span></div>" +
        "      </div>" +
        "    </div>" +
        '    <div class="row gap-8">' +
        '      <button class="btn btn-ghost" onclick="App.go(\'#/problems/' + sub.problemNo + '\')">查看题目</button>' +
        '      <button class="btn btn-primary" onclick="App.go(\'#/problems/' + sub.problemNo + '\')">再提交一次</button>' +
        "    </div>" +
        "  </div>" +
        (sub.status === "COMPILE_ERROR" && sub.compileMessage
          ? '<div class="card mt-16"><div class="card-hd"><div class="card-title"><span class="dot"></span>编译信息</div></div>' +
            '<div class="card-bd"><div class="compile-box">' + esc(sub.compileMessage) + "</div></div></div>"
          : "") +
        '  <div class="card mt-16">' +
        '    <div class="card-hd"><div class="card-title"><span class="dot"></span>逐用例结果</div>' +
        '      <span class="text-xs text-muted">隐藏用例仅展示状态，不返回输入输出</span></div>' +
        casesTable(sub) +
        "  </div>" +
        '  <div class="card mt-16">' +
        '    <div class="card-hd"><div class="card-title"><span class="dot"></span>提交代码</div>' +
        '      <span class="badge badge-gray">' + esc(App.languageLabel(sub.language)) + "</span></div>" +
        '    <div class="card-bd"><pre class="code-view">' + esc(sub.sourceCode || "") + "</pre></div>" +
        "  </div>" +
        "</main>"
    );
  }

  function casesTable(sub) {
    if (!sub.cases.length) {
      return '<div class="empty"><div class="big">🧪</div><p>没有可展示的用例结果</p></div>';
    }
    return (
      '<div class="table-wrap"><table class="table case-table">' +
      "<thead><tr><th>用例</th><th>状态</th><th>用时</th><th>内存</th><th>提示</th></tr></thead><tbody>" +
      sub.cases
        .map(function (c, i) {
          return (
            "<tr><td class=\"case-no\">#" + (i + 1) + "</td>" +
            "<td>" + App.statusBadge(c.status, true) + "</td>" +
            "<td>" + App.fmtTime(c.timeUsedMs) + "</td>" +
            "<td>" + App.fmtMemory(c.memoryUsedKb) + "</td>" +
            '<td class="' + (c.message ? "case-msg" : "text-muted") + '">' + (c.message ? esc(c.message) : "-") + "</td></tr>"
          );
        })
        .join("") +
      "</tbody></table></div>"
    );
  }

  /* ---------- 个人中心 ---------- */
  function profile(route) {
    const tab = route.query.tab || "overview";
    const user = App.state.user;
    const solved = DB.problems.filter(function (p) {
      return p.status === "SOLVED";
    }).length;
    const submitCount = App.state.submissions.length;
    const accepted = App.state.submissions.filter(function (s) {
      return s.status === "ACCEPTED";
    }).length;
    const acRate = submitCount ? ((accepted / submitCount) * 100).toFixed(1) : "0.0";

    document.getElementById("app").innerHTML = App.shell(
      "profile",
      '<main class="container oj-page">' +
        '  <div class="profile-head">' +
        '    <div class="profile-avatar">' + esc((user.nickname || "U").slice(0, 1)) + "</div>" +
        '    <div class="grow">' +
        "      <h1>" + esc(user.nickname) + "</h1>" +
        '      <div class="profile-sub"><span>@' + esc(user.username) + "</span>" +
        "        <span>加入于 " + esc(user.joinedAt) + "</span>" +
        '        <span class="badge" style="background:rgba(255,255,255,.16);color:#e0e7ff">' + esc(user.role) + "</span></div>" +
        '      <div class="profile-sub">' + esc(user.bio || "") + "</div>" +
        "    </div>" +
        '    <div class="profile-actions">' +
        '      <button class="btn btn-ghost" onclick="Pages.editProfile()">编辑资料</button>' +
        "    </div>" +
        "  </div>" +
        '  <div class="grid g4 mt-16">' +
        statHTML("已通过题目", solved, "道", "badge-green") +
        statHTML("总提交", submitCount, "次", "badge-indigo") +
        statHTML("AC 率", acRate, "%", "badge-cyan") +
        statHTML("连续打卡", 6, "天", "badge-amber") +
        "  </div>" +
        '  <div class="tabs mt-24">' +
        tabButton("overview", "概览", tab) +
        tabButton("submissions", "提交记录", tab) +
        tabButton("favorites", "收藏", tab) +
        "  </div>" +
        (tab === "overview" ? overviewTab() : tab === "submissions" ? submissionsTab() : favoritesTab()) +
        "</main>"
    );
  }

  function statHTML(label, value, unit, badgeCls) {
    return (
      '<div class="stat"><div class="stat-top"><span>' + esc(label) + "</span>" +
      '<span class="stat-ico ' + badgeCls + '">●</span></div>' +
      '<div class="stat-value">' + value + "<small>" + esc(unit) + "</small></div></div>"
    );
  }

  function tabButton(key, label, active) {
    return (
      '<button class="tab ' + (active === key ? "active" : "") + '" onclick="App.go(\'#/profile?tab=' + key + '\')">' +
      esc(label) + "</button>"
    );
  }

  function overviewTab() {
    return (
      '<div class="grid g2">' +
      '  <div class="card"><div class="card-hd"><div class="card-title"><span class="dot"></span>提交热力图</div>' +
      '    <span class="text-xs text-muted">近 13 周</span></div>' +
      '    <div class="card-bd">' + heatmapHTML() + "</div></div>" +
      '  <div class="card"><div class="card-hd"><div class="card-title"><span class="dot"></span>难度进度</div></div>' +
      '    <div class="card-bd">' + diffBars() + "</div></div>" +
      "</div>" +
      '<div class="card mt-16"><div class="card-hd"><div class="card-title"><span class="dot"></span>最近提交</div>' +
      '  <a class="link text-sm" href="#/profile?tab=submissions">查看全部</a></div>' +
      submissionsTable(App.state.submissions.slice(0, 5)) +
      "</div>"
    );
  }

  function heatmapHTML() {
    const seed = [0, 1, 0, 2, 3, 0, 1, 0, 2, 0, 4, 1, 0, 2];
    let cells = "";
    for (let i = 0; i < 91; i++) {
      const level = seed[(i * 3 + Math.floor(i / 7)) % seed.length];
      cells += '<i class="hm-cell l' + level + '" title="' + level + ' 次提交"></i>';
    }
    return (
      '<div class="heatmap-wrap"><div class="heatmap">' + cells + "</div>" +
      '<div class="hm-legend"><span>少</span><i class="hm-cell l0"></i><i class="hm-cell l1"></i>' +
      '<i class="hm-cell l2"></i><i class="hm-cell l3"></i><i class="hm-cell l4"></i><span>多</span></div></div>'
    );
  }

  function diffBars() {
    const diffs = [
      { key: "EASY", label: "简单", cls: "green" },
      { key: "MEDIUM", label: "中等", cls: "amber" },
      { key: "HARD", label: "困难", cls: "" }
    ];
    return diffs
      .map(function (d) {
        const all = DB.problems.filter(function (p) {
          return p.difficulty === d.key;
        });
        const done = all.filter(function (p) {
          return p.status === "SOLVED";
        });
        const pct = all.length ? Math.round((done.length / all.length) * 100) : 0;
        return (
          '<div class="diff-bar-row"><span>' + d.label + "</span>" +
          '<div class="progress ' + d.cls + '"><i style="width:' + pct + '%"></i></div>' +
          '<span class="val">' + done.length + " / " + all.length + "</span></div>"
        );
      })
      .join("");
  }

  function submissionsTab() {
    return '<div class="card">' + submissionsTable(App.state.submissions) + "</div>";
  }

  function submissionsTable(list) {
    if (!list.length) return emptyHTML("📄", "还没有提交记录");
    return (
      '<div class="table-wrap"><table class="table">' +
      "<thead><tr><th>提交号</th><th>题目</th><th>状态</th><th>用时</th><th>内存</th><th>语言</th><th>提交时间</th></tr></thead><tbody>" +
      list
        .map(function (s) {
          const p = App.findProblem(s.problemNo);
          return (
            '<tr style="cursor:pointer" onclick="App.go(\'#/submissions/' + s.id + '\')">' +
            '<td class="mono">#' + s.id + "</td>" +
            '<td class="strong">#' + s.problemNo + " " + (p ? esc(p.title) : "") + "</td>" +
            "<td>" + App.statusBadge(s.status, true) + "</td>" +
            "<td>" + App.fmtTime(s.timeUsedMs) + "</td>" +
            "<td>" + App.fmtMemory(s.memoryUsedKb) + "</td>" +
            "<td>" + esc(App.languageLabel(s.language)) + "</td>" +
            '<td class="text-sm text-muted">' + App.fmtDate(s.createdAt) + "</td></tr>"
          );
        })
        .join("") +
      "</tbody></table></div>"
    );
  }

  function favoritesTab() {
    const favs = App.state.favorites
      .map(function (no) {
        return App.findProblem(no);
      })
      .filter(Boolean);
    if (!favs.length) return emptyHTML("☆", "还没有收藏题目");
    return (
      '<div class="card">' +
      favs
        .map(function (p) {
          return (
            '<div class="list-row" style="cursor:pointer" onclick="App.go(\'#/problems/' + p.no + '\')">' +
            '<span class="idx done">★</span>' +
            '<div class="grow"><b>#' + p.no + " " + esc(p.title) + "</b>" +
            '<div class="text-xs text-muted mt-4">' + p.tags.map(esc).join(" · ") + "</div></div>" +
            App.diffBadge(p.difficulty) +
            '<span class="link text-sm">打开</span></div>'
          );
        })
        .join("") +
      "</div>"
    );
  }

  function emptyHTML(icon, text) {
    return '<div class="empty"><div class="big">' + icon + "</div><p>" + esc(text) + "</p></div>";
  }

  function editProfile() {
    const u = App.state.user;
    App.modal(
      "编辑资料",
      '<div class="field"><label class="label">昵称</label>' +
        '<input class="input" id="edit-nickname" value="' + esc(u.nickname) + '"></div>' +
        '<div class="field mt-16"><label class="label">邮箱</label>' +
        '<input class="input" id="edit-email" value="' + esc(u.email) + '"></div>' +
        '<div class="field mt-16"><label class="label">个人简介</label>' +
        '<textarea class="input" id="edit-bio">' + esc(u.bio || "") + "</textarea></div>",
      '<button class="btn btn-ghost" onclick="App.closeModal()">取消</button>' +
        '<button class="btn btn-primary" onclick="Pages.saveProfile()">保存</button>'
    );
  }

  function saveProfile() {
    const nickname = (document.getElementById("edit-nickname").value || "").trim();
    if (!nickname) return App.toast("昵称不能为空", "err");
    App.state.user.nickname = nickname;
    App.state.user.email = (document.getElementById("edit-email").value || "").trim();
    App.state.user.bio = (document.getElementById("edit-bio").value || "").trim();
    App.save();
    App.closeModal();
    App.render();
    App.toast("资料已更新", "ok");
  }

  /* ---------- 404 ---------- */
  function notFound(msg) {
    document.getElementById("app").innerHTML = App.shell(
      "problems",
      '<main class="container oj-page"><div class="empty"><div class="big">404</div>' +
        "<p>" + esc(msg || "页面不存在") + "</p>" +
        '<a class="btn btn-primary" href="#/problems">返回题库</a></div></main>'
    );
  }

  return {
    render: render,
    doLogin: doLogin,
    doRegister: doRegister,
    toggleFav: toggleFav,
    resetCode: resetCode,
    changeLanguage: changeLanguage,
    copySample: copySample,
    runSample: runSample,
    submitCode: submitCode,
    editProfile: editProfile,
    saveProfile: saveProfile
  };
})();
