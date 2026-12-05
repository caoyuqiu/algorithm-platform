/* ============================================================
   AlgoJudge · 页面层
   路由页面：登录/注册、首页、题库、做题工作台、比赛、排名、
   社区、消息中心、公开主页、提交结果、个人中心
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
    document.title = "算法刷题网站 · AlgoJudge 交互原型";

    if (!first) {
      App.go(logged ? "#/home" : "#/login");
      return;
    }

    if (!logged && first !== "login" && first !== "register") {
      App.go("#/login");
      return;
    }

    if (logged && (first === "login" || first === "register")) {
      App.go("#/home");
      return;
    }

    switch (first) {
      case "login":
        return auth("login");
      case "register":
        return auth("register");
      case "home":
        return home();
      case "problems":
        return second ? problemDetail(second, route) : problemList();
      case "contests":
        return second ? contestDetail(second, route) : contestList(route);
      case "ranking":
        return ranking(route);
      case "community":
        return community(route);
      case "messages":
        return messagesPage(route);
      case "users":
        return second ? userProfile(second) : notFound("用户不存在");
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
      '<div class="auth-page">' +
      '  <header class="auth-top">' +
      '    <a class="brand" href="#/login"><span class="brand-mark">A</span><span>AlgoJudge<small>算法在线评测</small></span></a>' +
      '    <span class="auth-top-note">C · C++ · Java · Python</span>' +
      "  </header>" +
      '  <main class="auth-main">' +
      '    <div class="auth-card">' +
      '      <div class="auth-head"><h1>' + (isLogin ? "登录" : "注册账号") + "</h1>" +
      '        <p>' + (isLogin ? "登录后继续你的刷题进度" : "创建账号，开始提交第一道题") + "</p></div>" +
      '      <div class="auth-tabs">' +
      '        <button class="' + (isLogin ? "active" : "") + '" onclick="App.go(\'#/login\')">登录</button>' +
      '        <button class="' + (!isLogin ? "active" : "") + '" onclick="App.go(\'#/register\')">注册</button>' +
      "      </div>" +
      (isLogin ? loginForm() : registerForm()) +
      "    </div>" +
      '    <p class="auth-foot-note">AlgoJudge 交互原型 · 数据保存在浏览器本地</p>' +
      "  </main>" +
      "</div>";
  }

  function loginForm() {
    return (
      '<form onsubmit="Pages.doLogin(event)">' +
      '  <div class="field"><label class="label">用户名或邮箱</label>' +
      '    <input class="input" id="login-account" value="demo" placeholder="请输入用户名或邮箱" autocomplete="username"></div>' +
      '  <div class="field mt-14"><label class="label">密码</label>' +
      '    <input class="input" id="login-password" type="password" value="demo1234" placeholder="请输入密码" autocomplete="current-password"></div>' +
      '  <div class="row between mt-14 auth-options">' +
      '    <label class="auth-check"><input type="checkbox" checked> 记住我</label>' +
      "    <a class=\"auth-forgot\" onclick=\"App.toast('原型中未接入找回密码')\">忘记密码？</a>" +
      "  </div>" +
      '  <button class="btn btn-primary btn-block auth-submit" type="submit">登录</button>' +
      "</form>" +
      '  <div class="auth-demo"><span>演示账号</span><code>demo</code><code>demo1234</code></div>' +
      '<p class="auth-hint">任意非空账号也可登录</p>'
    );
  }

  function registerForm() {
    return (
      '<form onsubmit="Pages.doRegister(event)">' +
      '  <div class="field"><label class="label">用户名<span class="req">*</span></label>' +
      '    <input class="input" id="reg-username" placeholder="字母或数字，3~20 位" autocomplete="username"></div>' +
      '  <div class="field mt-12"><label class="label">昵称</label>' +
      '    <input class="input" id="reg-nickname" placeholder="展示名称，可稍后修改"></div>' +
      '  <div class="field mt-12"><label class="label">邮箱</label>' +
      '    <input class="input" id="reg-email" type="email" placeholder="可选，用于找回密码"></div>' +
      '  <div class="field mt-12"><label class="label">密码<span class="req">*</span></label>' +
      '    <input class="input" id="reg-password" type="password" placeholder="8~64 位，至少含字母和数字" autocomplete="new-password"></div>' +
      '  <div class="field mt-12"><label class="label">确认密码<span class="req">*</span></label>' +
      '    <input class="input" id="reg-password2" type="password" placeholder="再次输入密码" autocomplete="new-password"></div>' +
      '  <label class="auth-agree mt-16"><input type="checkbox" checked> 我已阅读并同意《用户协议》和《隐私政策》</label>' +
      '  <button class="btn btn-primary btn-block auth-submit" type="submit">注册并登录</button>' +
      "</form>" +
      '<p class="auth-hint">注册后可直接使用当前浏览器登录</p>'
    );
  }

  function doLogin(e) {
    e.preventDefault();
    const account = (document.getElementById("login-account").value || "").trim();
    const password = document.getElementById("login-password").value || "";
    if (!account || !password) return App.toast("请输入账号和密码", "err");
    App.login(account === "demo" ? "曹同学" : account);
    App.toast("登录成功", "ok");
    App.go("#/home");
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
    App.go("#/home");
  }

  /* ---------- 题库列表 ---------- */
  function problemList() {
    const solved = DB.problems.filter((p) => p.status === "SOLVED").length;
    const attempted = DB.problems.filter((p) => p.status === "ATTEMPTED").length;
    document.getElementById("app").innerHTML =
      App.shell(
        "problems",
        '<main class="container list-page">' +
          '  <div class="list-head">' +
          '    <div><h1>题库</h1><p>共 ' + DB.problems.length + ' 道题目，按难度、状态和标签筛选练习。</p></div>' +
          '    <div class="list-stats">' +
          '      <span><b>' + DB.problems.length + '</b>题目</span>' +
          '      <span><b>' + solved + '</b>已通过</span>' +
          '      <span><b>' + attempted + '</b>尝试中</span>' +
          '    </div>' +
          '  </div>' +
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
          '    <div id="problem-empty" class="empty hide"><p>没有符合条件的题目，试试调整筛选条件。</p></div>' +
          '    <div class="list-foot"><span id="problem-count">共 0 题</span>' +
          '      <span class="list-pager"><button class="page-btn" disabled>上一页</button><b>1</b><button class="page-btn" disabled>下一页</button></span></div>' +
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
    const countEl = document.getElementById("problem-count");
    if (countEl) countEl.textContent = "共 " + list.length + " 题";
  }

  /* ---------- 首页 ---------- */
  function home() {
    const me = App.currentUser();
    const sorted = allUsers().sort(function (a, b) { return b.solved - a.solved || b.rating - a.rating; });
    const myRank = sorted.findIndex(function (u) { return String(u.id) === String(me.id); }) + 1;
    const daily = App.findProblem(DB.dailyProblemNo);
    const live = DB.contests.filter(function (c) { return c.status === "ONGOING" || c.status === "UPCOMING"; }).slice(0, 2);
    const recent = App.state.submissions.slice(0, 5);
    const hour = new Date().getHours();
    const greet = hour < 6 ? "夜深了" : hour < 12 ? "早上好" : hour < 18 ? "下午好" : "晚上好";

    document.getElementById("app").innerHTML = App.shell(
      "home",
      '<main class="container home-page">' +
      '  <section class="home-top">' +
      '    <div class="home-top-copy">' +
      "      <h1>" + greet + "，" + esc(me.nickname) + "</h1>" +
      "      <p>连续打卡 <b>" + me.streak + "</b> 天，当前全站解题排名 <b>#" + myRank + "</b>。" + (daily.status === "SOLVED" ? "今天的每日一题已完成。" : "今天还有 1 道每日一题等你完成。") + "</p>" +
      '      <div class="home-top-actions">' +
      '        <a class="btn btn-primary" href="#/problems/' + daily.no + '">去做每日一题</a>' +
      '        <a class="btn btn-ghost" href="#/problems">浏览题库</a>' +
      "      </div>" +
      "    </div>" +
      '    <div class="home-stats">' +
      "      <div><b>" + me.solved + "</b><span>已通过</span></div>" +
      "      <div><b>#" + myRank + "</b><span>解题排名</span></div>" +
      "      <div><b>" + me.rating + "</b><span>Rating</span></div>" +
      "      <div><b>" + me.streak + "</b><span>连续天数</span></div>" +
      "    </div>" +
      "  </section>" +
      '  <div class="home-grid">' +
      '    <div class="home-col">' +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>公告</h2><span>全部 ' + DB.announcements.length + ' 条</span></div>' +
      '        <div class="notice-list">' +
      DB.announcements.map(function (a) {
        return '<div class="notice-row">' +
          '<span class="notice-tag">' + esc(a.tag) + "</span>" +
          '<span class="notice-title">' + esc(a.title) + "</span>" +
          '<span class="notice-date">' + esc(a.date) + "</span>" +
          "</div>";
      }).join("") +
      "        </div>" +
      "      </section>" +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>每日一题</h2><span>' + esc(daily.source) + "</span></div>" +
      '        <div class="daily-card">' +
      '          <div class="daily-info">' +
      '            <div class="daily-title"><span class="mono">#' + daily.no + "</span>" + esc(daily.title) + App.diffBadge(daily.difficulty) + "</div>" +
      '            <p>' + esc(daily.description.replace(/<[^>]+>/g, "").slice(0, 78)) + "…</p>" +
      '            <div class="daily-meta">通过率 ' + daily.passRate + "% · 时限 " + daily.timeLimitMs + " ms · 内存 " + daily.memoryLimitMb + " MB</div>" +
      "          </div>" +
      '          <a class="btn btn-primary" href="#/problems/' + daily.no + '">' + (daily.status === "SOLVED" ? "已完成" : "去完成") + "</a>" +
      "        </div>" +
      "      </section>" +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>比赛</h2><a href="#/contests">查看全部</a></div>' +
      '        <div class="home-contests">' +
      live.map(function (c) {
        const st = contestStatus(c.status);
        return '<a class="home-contest" href="#/contests/' + c.id + '">' +
          '<span class="contest-state ' + st.cls + '">' + st.label + "</span>" +
          '<div class="home-contest-main"><b>' + esc(c.title) + "</b>" +
          "<span>" + fmtContestTime(c.startAt) + " · " + c.mode + " 赛制 · " + c.participants + " 人参与</span></div>" +
          '<span class="home-contest-go">' + (c.status === "ONGOING" ? "进入" : "报名") + " →</span></a>";
      }).join("") +
      "        </div>" +
      "      </section>" +
      "    </div>" +
      '    <aside class="home-col home-side">' +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>解题榜 Top 5</h2><a href="#/ranking">完整榜单</a></div>' +
      '        <div class="mini-rank">' +
      sorted.slice(0, 5).map(function (u, i) {
        return '<a class="mini-rank-row" href="#/users/' + u.id + '">' +
          '<span class="mini-rank-no' + (i < 3 ? " top" : "") + '">' + (i + 1) + "</span>" +
          avatarHTML(u, "sm") +
          '<span class="mini-rank-name">' + esc(u.nickname) + "</span>" +
          '<b class="mini-rank-val">' + u.solved + "</b></a>";
      }).join("") +
      '        <a class="mini-rank-me" href="#/users/' + me.id + '"><span>我的排名</span><b>#' + myRank + "</b></a>" +
      "        </div>" +
      "      </section>" +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>最近提交</h2><a href="#/profile?tab=submissions">提交记录</a></div>' +
      '        <div class="recent-list">' +
      (recent.length
        ? recent.map(function (s) {
            const p = App.findProblem(s.problemNo);
            return '<a class="recent-row" href="#/submissions/' + s.id + '">' +
              App.statusBadge(s.status) +
              '<span class="recent-title">' + esc(p ? p.title : "#" + s.problemNo) + "</span>" +
              '<span class="recent-meta">' + esc(App.languageLabel(s.language)) + "</span></a>";
          }).join("")
        : '<div class="home-empty">还没有提交记录</div>') +
      "        </div>" +
      "      </section>" +
      "    </aside>" +
      "  </div>" +
      "</main>"
    );
  }

  /* ---------- 比赛状态 / 时间 ---------- */
  function contestStatus(status) {
    if (status === "ONGOING") return { label: "进行中", cls: "live" };
    if (status === "UPCOMING") return { label: "报名中", cls: "upcoming" };
    return { label: "已结束", cls: "ended" };
  }

  function fmtContestTime(iso) {
    const m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
    return m ? m[2] + "-" + m[3] + " " + m[4] + ":" + m[5] : iso;
  }

  function contestDateParts(iso) {
    const m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
    return m ? { month: m[2], day: m[3], time: m[4] + ":" + m[5] } : { month: "--", day: "--", time: "" };
  }

  function allUsers() {
    return DB.users.map(function (u) { return App.findUser(u.id) || u; });
  }

  function avatarHTML(u, size) {
    const cls = "user-avatar" + (size ? " " + size : "");
    return '<span class="' + cls + '" style="background:' + (u.color || "#2563eb") + '">' +
      esc((u.nickname || u.username || "U").slice(0, 1)) + "</span>";
  }

  /* ---------- 排名 ---------- */
  const RANK_MODES = [
    { key: "solved", label: "解题总榜", metric: "solved", unit: "题" },
    { key: "week", label: "本周榜", metric: "weekSolved", unit: "题" },
    { key: "month", label: "本月榜", metric: "monthSolved", unit: "题" },
    { key: "rating", label: "比赛 Rating", metric: "rating", unit: "" }
  ];

  function ranking(route) {
    const modeKey = route.query.mode || "solved";
    const mode = RANK_MODES.find(function (m) { return m.key === modeKey; }) || RANK_MODES[0];
    const list = allUsers().sort(function (a, b) {
      return b[mode.metric] - a[mode.metric] || b.rating - a.rating;
    });
    const me = App.currentUser();
    const myRank = list.findIndex(function (u) { return String(u.id) === String(me.id); }) + 1;

    document.getElementById("app").innerHTML = App.shell(
      "ranking",
      '<main class="container oj-page">' +
      '  <div class="page-hd"><h1>排名</h1><p>按解题数量和比赛 Rating 查看全站用户，点击用户名可进入公开主页。</p></div>' +
      '  <div class="rank-tabs">' +
      RANK_MODES.map(function (m) {
        return '<a class="rank-tab' + (m.key === mode.key ? " active" : "") + '" href="#/ranking?mode=' + m.key + '">' + m.label + "</a>";
      }).join("") +
      "  </div>" +
      podiumHTML(list, mode) +
      '  <div class="card rank-table-card">' +
      '    <div class="rank-table-hd"><h2>' + mode.label + "</h2><span>共 " + list.length + " 位用户 · 我的排名 #" + myRank + "</span></div>" +
      '    <div class="table-wrap"><table class="table rank-table">' +
      "      <thead><tr><th>排名</th><th>用户</th><th>通过题数</th><th>本周</th><th>Rating</th><th>连续天数</th></tr></thead><tbody>" +
      list.map(function (u, i) {
        const isMe = String(u.id) === String(me.id);
        return '<tr class="' + (isMe ? "is-me" : "") + '" onclick="App.go(\'#/users/' + u.id + '\')">' +
          '<td class="rank-no">' + (i + 1) + "</td>" +
          '<td><div class="rank-user">' + avatarHTML(u, "sm") + '<div><b>' + esc(u.nickname) + (isMe ? ' <span class="badge badge-indigo">我</span>' : "") + "</b>" +
          '<small>' + esc(u.school) + "</small></div></div></td>" +
          '<td class="' + (mode.key === "solved" ? "rank-strong" : "") + '">' + u.solved + "</td>" +
          '<td class="' + (mode.key === "week" ? "rank-strong" : "") + '">' + u.weekSolved + "</td>" +
          '<td class="' + (mode.key === "rating" ? "rank-strong" : "") + '">' + u.rating + "</td>" +
          "<td>" + u.streak + " 天</td>" +
          "</tr>";
      }).join("") +
      "      </tbody></table></div>" +
      "  </div>" +
      "</main>"
    );
  }

  function podiumHTML(list, mode) {
    return '<div class="rank-podium">' +
      [1, 0, 2].map(function (i) {
        const u = list[i];
        if (!u) return "";
        return '<a class="podium p' + (i + 1) + '" href="#/users/' + u.id + '">' +
          '<span class="podium-place">' + (i + 1) + "</span>" +
          avatarHTML(u, "lg") +
          "<b>" + esc(u.nickname) + "</b>" +
          '<span class="podium-school">' + esc(u.school) + "</span>" +
          '<span class="podium-score">' + u[mode.metric] + (mode.unit ? " " + mode.unit : "") + "</span></a>";
      }).join("") +
      "</div>";
  }

  /* ---------- 比赛 ---------- */
  function contestList(route) {
    const filter = route.query.status || "ALL";
    const labels = { ALL: "全部", ONGOING: "进行中", UPCOMING: "报名中", ENDED: "已结束" };
    const list = DB.contests.filter(function (c) { return filter === "ALL" || c.status === filter; });

    document.getElementById("app").innerHTML = App.shell(
      "contests",
      '<main class="container oj-page">' +
      '  <div class="page-hd"><h1>比赛</h1><p>报名参赛、查看赛程与赛内榜单。比赛以周赛、月赛和专题选拔赛为主。</p></div>' +
      '  <div class="chip-row contest-filters">' +
      Object.keys(labels).map(function (key) {
        return '<a class="chip' + (filter === key ? " active" : "") + '" href="#/contests' + (key === "ALL" ? "" : "?status=" + key) + '">' + labels[key] + "</a>";
      }).join("") +
      "  </div>" +
      '  <div class="contest-list">' +
      list.map(function (c) {
        const st = contestStatus(c.status);
        const d = contestDateParts(c.startAt);
        const registered = App.isRegistered(c.id);
        const action = c.status === "ENDED" ? "查看结果" : c.status === "ONGOING" ? "进入比赛" : registered ? "已报名" : "立即报名";
        return '<a class="contest-row" href="#/contests/' + c.id + '">' +
          '<div class="contest-date"><b>' + d.day + "</b><span>" + d.month + " 月 · " + d.time + "</span></div>" +
          '<div class="contest-row-main">' +
          '<div class="contest-row-title"><span class="contest-state ' + st.cls + '">' + st.label + "</span><b>" + esc(c.title) + "</b></div>" +
          "<p>" + esc(c.description) + "</p>" +
          '<div class="contest-row-meta"><span>' + c.mode + " 赛制</span><span>" + c.durationMin + " 分钟</span><span>" + c.participants + " 人参与</span><span>" + c.problems.length + " 道题</span></div>" +
          "</div>" +
          '<span class="contest-row-action">' + action + " →</span></a>";
      }).join("") +
      (list.length ? "" : '<div class="card home-empty" style="padding:46px">该分类下暂无比赛</div>') +
      "  </div>" +
      "</main>"
    );
  }

  function contestDetail(id, route) {
    const c = DB.contests.find(function (x) { return String(x.id) === String(id); });
    if (!c) return notFound("比赛不存在");
    const st = contestStatus(c.status);
    const tab = route.query.tab === "standings" ? "standings" : "overview";
    const registered = App.isRegistered(c.id);
    const firstProblem = c.problems[0];
    const canOpenProblems = c.status !== "UPCOMING";

    document.getElementById("app").innerHTML = App.shell(
      "contests",
      '<main class="container oj-page">' +
      '  <div class="crumb"><a href="#/contests">比赛</a><span class="sep">/</span><span>' + esc(c.title) + "</span></div>" +
      '  <section class="contest-hero">' +
      '    <div class="contest-hero-main">' +
      '      <div class="contest-hero-kicker"><span class="contest-state ' + st.cls + '">' + st.label + '</span><span class="mono">' + c.id + "</span></div>" +
      "      <h1>" + esc(c.title) + "</h1>" +
      "      <p>" + esc(c.description) + "</p>" +
      '      <div class="contest-hero-meta">' +
      "        <span><b>" + fmtContestTime(c.startAt) + "</b> 开赛</span>" +
      "        <span><b>" + c.durationMin + "</b> 分钟</span>" +
      "        <span><b>" + c.mode + "</b> 赛制</span>" +
      "        <span><b>" + c.participants + "</b> 人参与</span>" +
      "      </div>" +
      "    </div>" +
      '    <div class="contest-hero-actions">' +
      (c.status === "UPCOMING"
        ? (registered
            ? '<button class="btn btn-ghost" disabled>已报名</button>'
            : '<button class="btn btn-primary" onclick="Pages.joinContest(\'' + c.id + '\')">报名参赛</button>')
        : c.status === "ONGOING"
        ? '<a class="btn btn-primary" href="#/problems/' + (firstProblem ? firstProblem.no : 1001) + '">进入比赛</a>'
        : '<a class="btn btn-ghost" href="#/contests/' + c.id + '?tab=standings">查看榜单</a>') +
      '      <a class="btn btn-ghost" href="#/contests/' + c.id + '?tab=standings">赛内榜单</a>' +
      "    </div>" +
      "  </section>" +
      '  <div class="tabs contest-tabs">' +
      '    <a class="tab' + (tab === "overview" ? " active" : "") + '" href="#/contests/' + c.id + '">比赛详情</a>' +
      '    <a class="tab' + (tab === "standings" ? " active" : "") + '" href="#/contests/' + c.id + '?tab=standings">赛内榜单</a>' +
      "  </div>" +
      (tab === "standings" ? contestStandingsHTML(c) : contestOverviewHTML(c, canOpenProblems)) +
      "</main>"
    );
  }

  function contestOverviewHTML(c, canOpen) {
    return (
      '<div class="contest-layout">' +
      '  <div class="contest-main">' +
      '    <section class="card contest-panel">' +
      '      <div class="home-panel-hd"><h2>赛题</h2><span>' + c.problems.length + " 道 · " + c.mode + " 赛制</span></div>" +
      '      <table class="table contest-problems"><thead><tr><th>题号</th><th>题目</th><th>通过人数</th><th></th></tr></thead><tbody>' +
      c.problems.map(function (p) {
        const solved = c.status === "UPCOMING" ? "-" : p.solved;
        return "<tr>" +
          '<td class="contest-label">' + p.label + "</td>" +
          "<td>" + (canOpen ? '<a class="link" href="#/problems/' + p.no + '">' + esc(p.title) + "</a>" : '<span class="text-muted">' + esc(p.title) + "</span>") + "</td>" +
          '<td class="text-muted">' + solved + "</td>" +
          "<td>" + (canOpen
            ? '<a class="text-sm link" href="#/problems/' + p.no + '">' + (c.status === "ENDED" ? "补题" : "作答") + " →</a>"
            : '<span class="text-xs text-muted">开赛后开放</span>') + "</td></tr>";
      }).join("") +
      "      </tbody></table>" +
      "    </section>" +
      '    <section class="card contest-panel">' +
      '      <div class="home-panel-hd"><h2>比赛说明</h2><span>规则</span></div>' +
      '      <div class="contest-rules">' +
      "        <p>1. 比赛开始后题目才会开放，进行中提交按赛制实时判题。</p>" +
      "        <p>2. " + (c.mode === "ACM" ? "ACM 赛制：按通过题数排名，通过题数相同时按罚时排序。" : "IOI 赛制：按题目得分排名，部分分按测试点计算。") + "</p>" +
      "        <p>3. 禁止讨论赛题、共享代码，违规成绩将被取消。</p>" +
      "        <p>4. 比赛结束后仍可进入题目补题，补题不计入比赛成绩。</p>" +
      "      </div>" +
      "    </section>" +
      "  </div>" +
      '  <aside class="contest-side">' +
      '    <section class="card contest-side-card">' +
      '      <div class="home-panel-hd"><h2>报名信息</h2></div>' +
      '      <div class="contest-side-rows">' +
      "        <div><span>报名人数</span><b>" + c.registered + "</b></div>" +
      "        <div><span>实际参与</span><b>" + c.participants + "</b></div>" +
      "        <div><span>赛制</span><b>" + c.mode + "</b></div>" +
      "        <div><span>时长</span><b>" + c.durationMin + " 分钟</b></div>" +
      "      </div>" +
      (canOpen ? '<a class="btn btn-ghost btn-block mt-12" href="#/contests/' + c.id + '?tab=standings">查看赛内榜单</a>' : "") +
      "    </section>" +
      "  </aside>" +
      "</div>"
    );
  }

  function contestStandingsHTML(c) {
    if (!c.standings.length) {
      return '<div class="card home-empty" style="padding:54px">比赛尚未开始，榜单将在开赛后生成。</div>';
    }
    return (
      '<div class="card rank-table-card">' +
      '  <div class="rank-table-hd"><h2>赛内榜单</h2><span>' + c.mode + " 赛制 · " + c.standings.length + " 条记录</span></div>" +
      '  <div class="table-wrap"><table class="table rank-table">' +
      "    <thead><tr><th>排名</th><th>用户</th><th>通过</th><th>" + (c.mode === "ACM" ? "罚时" : "得分") + "</th><th>Rating</th></tr></thead><tbody>" +
      c.standings.map(function (row, i) {
        const u = App.findUser(row.userId);
        if (!u) return "";
        return '<tr class="' + (String(u.id) === String(App.state.user.id) ? "is-me" : "") + '">' +
          '<td class="rank-no">' + (i + 1) + "</td>" +
          '<td><div class="rank-user">' + avatarHTML(u, "sm") + '<div><b>' + esc(u.nickname) + "</b><small>" + esc(u.school) + "</small></div></div></td>" +
          "<td>" + row.solved + "</td>" +
          "<td>" + (c.mode === "ACM" ? row.penalty : row.score) + "</td>" +
          "<td>" + u.rating + "</td></tr>";
      }).join("") +
      "    </tbody></table></div>" +
      "</div>"
    );
  }

  function joinContest(id) {
    if (App.registerContest(id)) App.toast("报名成功，比赛开始前会提醒你", "ok");
    else App.toast("你已报名该比赛");
    App.render();
  }

  /* ---------- 公开个人主页 ---------- */
  function userProfile(id) {
    const u = App.findUser(id);
    if (!u) return notFound("用户不存在");
    const isMe = String(u.id) === String(App.state.user.id);
    const ratingRank = allUsers().sort(function (a, b) { return b.rating - a.rating; }).findIndex(function (x) { return String(x.id) === String(u.id); }) + 1;
    const solvedRank = allUsers().sort(function (a, b) { return b.solved - a.solved; }).findIndex(function (x) { return String(x.id) === String(u.id); }) + 1;
    const history = DB.contests.map(function (c) {
      const row = c.standings.find(function (r) { return String(r.userId) === String(u.id); });
      return row ? { contest: c, row: row } : null;
    }).filter(Boolean);

    const trend = [];
    for (let i = 0; i < 10; i++) {
      const delta = ((u.id * 37 + i * 53) % 120) - 60;
      trend.push(Math.max(800, u.rating - 180 + i * 20 + delta));
    }
    const maxTrend = Math.max.apply(null, trend);
    const minTrend = Math.min.apply(null, trend);

    const easy = Math.round(u.solved * 0.52);
    const medium = Math.round(u.solved * 0.34);
    const hard = Math.max(0, u.solved - easy - medium);

    document.getElementById("app").innerHTML = App.shell(
      "ranking",
      '<main class="container oj-page">' +
      '  <section class="user-hero">' +
      avatarHTML(u, "xl") +
      '    <div class="user-hero-main">' +
      "      <h1>" + esc(u.nickname) + (isMe ? ' <span class="badge badge-indigo">我</span>' : "") + "</h1>" +
      '      <div class="user-hero-meta"><span>@' + esc(u.username) + "</span><span>" + esc(u.school) + "</span><span>加入于 " + esc(u.joinedAt) + "</span></div>" +
      "      <p>" + esc(u.bio || "这个人很懒，还没有写简介。") + "</p>" +
      "    </div>" +
      '    <div class="user-hero-actions">' +
      (isMe
        ? '<a class="btn btn-ghost" href="#/profile">编辑资料</a>'
        : '<button class="btn ' + (App.isFollowing(u.id) ? "btn-ghost" : "btn-primary") + '" onclick="Pages.followUser(' + u.id + ')">' + (App.isFollowing(u.id) ? "已关注" : "关注") + "</button>") +
      "    </div>" +
      "  </section>" +
      '  <div class="user-stat-row">' +
      "    <div><b>" + u.solved + "</b><span>通过题目</span></div>" +
      "    <div><b>" + u.rating + "</b><span>Rating</span></div>" +
      "    <div><b>#" + solvedRank + "</b><span>解题排名</span></div>" +
      "    <div><b>#" + ratingRank + "</b><span>Rating 排名</span></div>" +
      "    <div><b>" + u.streak + "</b><span>连续天数</span></div>" +
      "  </div>" +
      '  <div class="user-grid">' +
      '    <div class="user-col">' +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>Rating 走势</h2><span>近 10 场</span></div>' +
      '        <div class="rating-chart">' +
      trend.map(function (v) {
        const h = Math.max(8, Math.round(((v - minTrend + 20) / (maxTrend - minTrend + 40)) * 100));
        return '<i style="height:' + h + '%" title="' + v + '"></i>';
      }).join("") +
      "        </div>" +
      '        <div class="rating-chart-foot"><span>最低 ' + minTrend + "</span><span>最高 " + maxTrend + "</span><span>当前 " + u.rating + "</span></div>" +
      "      </section>" +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>比赛记录</h2><span>' + history.length + " 场</span></div>" +
      '        <div class="user-contest-list">' +
      (history.length
        ? history.map(function (h) {
            return '<a class="user-contest-row" href="#/contests/' + h.contest.id + '">' +
              '<div><b>' + esc(h.contest.title) + "</b><span>" + fmtContestTime(h.contest.startAt) + " · " + h.contest.mode + "</span></div>" +
              '<span class="user-contest-pos">#' + (h.contest.standings.indexOf(h.row) + 1) + "</span>" +
              '<span class="user-contest-score">' + (h.contest.mode === "ACM" ? h.row.solved + " 题" : h.row.score + " 分") + "</span></a>";
          }).join("")
        : '<div class="home-empty">还没有参加比赛</div>') +
      "        </div>" +
      "      </section>" +
      "    </div>" +
      '    <aside class="user-col">' +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>难度分布</h2><span>已通过</span></div>' +
      '        <div class="diff-list">' +
      diffRow("简单", easy, u.solved, "green") +
      diffRow("中等", medium, u.solved, "amber") +
      diffRow("困难", hard, u.solved, "red") +
      "        </div>" +
      "      </section>" +
      '      <section class="card home-panel">' +
      '        <div class="home-panel-hd"><h2>成就</h2><span>' + (u.solved > 0 ? 2 : 0) + "/6</span></div>" +
      '        <div class="achievement-row">' +
      (u.solved > 0 ? '<span class="achievement">首 AC</span>' : "") +
      (u.streak >= 7 ? '<span class="achievement">连续 7 天</span>' : "") +
      (u.solved >= 100 ? '<span class="achievement">百题斩</span>' : "") +
      (u.rating >= 1800 ? '<span class="achievement">蓝名选手</span>' : "") +
      "        </div>" +
      "      </section>" +
      "    </aside>" +
      "  </div>" +
      "</main>"
    );
  }

  function diffRow(label, count, total, tone) {
    const pct = total ? Math.round((count / total) * 100) : 0;
    return '<div class="diff-row"><span class="diff-label">' + label + "</span>" +
      '<span class="diff-track"><i class="' + tone + '" style="width:' + pct + '%"></i></span>' +
      "<b>" + count + "</b></div>";
  }

  /* ---------- 社区：题解 / 讨论 / 动态 ---------- */
  function fmtTopicTime(iso) {
    const m = String(iso).match(/^(\d{4})-(\d{2})-(\d{2})T(\d{2}):(\d{2})/);
    return m ? m[2] + "-" + m[3] + " " + m[4] + ":" + m[5] : iso;
  }

  function topicList() {
    const base = DB.topics.concat(App.state.newTopics || []);
    return base.map(function (t) {
      const extra = (App.state.comments || {})[t.id] || [];
      return Object.assign({}, t, { comments: (t.comments || []).concat(extra) });
    });
  }

  function topicTypeLabel(type) {
    return type === "solution" ? "题解" : "讨论";
  }

  function community(route) {
    const tab = route.query.tab === "feed" ? "feed" : "discussions";
    const type = route.query.type === "solution" ? "solution" : route.query.type === "discussion" ? "discussion" : "ALL";
    const topics = topicList().slice().sort(function (a, b) {
      return new Date(b.createdAt) - new Date(a.createdAt);
    }).filter(function (t) { return type === "ALL" || t.type === type; });
    const feed = (App.state.following || []).length
      ? DB.activities.filter(function (a) { return App.isFollowing(a.userId); }).slice().sort(function (a, b) {
          return new Date(b.createdAt) - new Date(a.createdAt);
        })
      : [];

    document.getElementById("app").innerHTML = App.shell(
      "community",
      '<main class="container oj-page">' +
      '  <div class="page-hd"><h1>社区</h1><p>查看题解与讨论，关注其他用户后可以在这里看到他们的最新动态。</p></div>' +
      '  <div class="rank-tabs">' +
      '    <a class="rank-tab' + (tab === "discussions" ? " active" : "") + '" href="#/community">讨论</a>' +
      '    <a class="rank-tab' + (tab === "feed" ? " active" : "") + '" href="#/community?tab=feed">关注动态</a>' +
      "  </div>" +
      (tab === "discussions" ? communityTopicsHTML(topics, type) : communityFeedHTML(feed)) +
      "</main>"
    );
  }

  function communityTopicsHTML(list, type) {
    return (
      '<div class="chip-row community-filters">' +
      [["ALL", "全部"], ["solution", "题解"], ["discussion", "讨论"]].map(function (x) {
        return '<a class="chip' + (type === x[0] ? " active" : "") + '" href="#/community' + (x[0] === "ALL" ? "" : "?type=" + x[0]) + '">' + x[1] + "</a>";
      }).join("") +
      "</div>" +
      '<div class="card community-list">' +
      (list.length
        ? list.map(function (t) {
            const author = App.findUser(t.authorId);
            const p = App.findProblem(t.problemNo);
            return '<a class="community-topic" href="#/problems/' + t.problemNo + '?tab=' + (t.type === "solution" ? "solutions" : "discussions") + '">' +
              '<span class="topic-kind ' + t.type + '">' + topicTypeLabel(t.type) + "</span>" +
              '<div class="community-topic-main"><b>' + esc(t.title) + "</b>" +
              '<div class="community-topic-meta"><span>#' + t.problemNo + " " + esc(p ? p.title : "") + "</span>" +
              (author ? '<span>' + esc(author.nickname) + "</span>" : "") +
              "<span>" + fmtTopicTime(t.createdAt) + "</span></div></div>" +
              '<div class="community-topic-stats"><span><b>' + (t.votes + (App.isLikedTopic(t.id) ? 1 : 0)) + "</b> 赞</span>" +
              "<span><b>" + t.comments.length + "</b> 评论</span></div></a>";
          }).join("")
        : '<div class="home-empty">还没有相关内容</div>') +
      "</div>"
    );
  }

  function communityFeedHTML(feed) {
    const activeIds = DB.activities.map(function (a) { return a.userId; });
    const suggestions = allUsers().filter(function (u) { return !App.isFollowing(u.id) && String(u.id) !== String(App.state.user.id); })
      .sort(function (a, b) {
        const aa = activeIds.indexOf(a.id) >= 0 ? 1 : 0;
        const bb = activeIds.indexOf(b.id) >= 0 ? 1 : 0;
        return bb - aa || b.solved - a.solved;
      }).slice(0, 5);

    return (
      '<div class="community-grid">' +
      '  <div class="card community-list">' +
      (feed.length
        ? feed.map(function (a) {
            const u = App.findUser(a.userId);
            if (!u) return "";
            const link = a.problemNo ? "#/problems/" + a.problemNo : a.type === "contest" ? "#/contests" : "#/users/" + u.id;
            return '<div class="feed-row">' + avatarHTML(u, "sm") +
              '<div class="feed-main"><p><a class="feed-name" href="#/users/' + u.id + '">' + esc(u.nickname) + "</a> " +
              '<a class="feed-text" href="' + link + '">' + esc(a.text) + "</a></p>" +
              "<span>" + fmtTopicTime(a.createdAt) + "</span></div>" +
              '<span class="feed-type ' + a.type.toLowerCase() + '">' + feedTypeLabel(a.type) + "</span></div>";
          }).join("")
        : '<div class="home-empty">还没有关注任何人。关注几位用户后，这里会显示他们的 AC、题解和比赛动态。</div>') +
      "  </div>" +
      '  <aside class="community-side">' +
      '    <div class="card"><div class="home-panel-hd"><h2>推荐关注</h2><span>按通过题数</span></div>' +
      '      <div class="suggest-list">' +
      suggestions.map(function (u) {
        return '<div class="suggest-row">' + avatarHTML(u, "sm") +
          '<div class="suggest-main"><a href="#/users/' + u.id + '">' + esc(u.nickname) + "</a><small>" + esc(u.school) + " · " + u.solved + " 题</small></div>" +
          '<button class="btn btn-sm btn-ghost" onclick="Pages.followUser(' + u.id + ')">关注</button></div>';
      }).join("") +
      "      </div>" +
      "    </div>" +
      "  </aside>" +
      "</div>"
    );
  }

  function feedTypeLabel(type) {
    if (type === "AC") return "AC";
    if (type === "solution") return "题解";
    if (type === "discussion") return "讨论";
    if (type === "contest") return "比赛";
    return "成就";
  }

  /* ---------- 消息中心 ---------- */
  function messagesPage(route) {
    const filter = route.query.type || "ALL";
    const list = DB.messages.filter(function (m) {
      if (filter === "ALL") return true;
      if (filter === "UNREAD") return !App.isMessageRead(m.id);
      return m.type === filter;
    });
    const types = [["ALL", "全部"], ["UNREAD", "未读"], ["reply", "回复"], ["like", "点赞"], ["contest", "比赛"], ["system", "系统"]];
    const labels = { reply: "回复", like: "点赞", contest: "比赛", system: "系统" };

    document.getElementById("app").innerHTML = App.shell(
      "messages",
      '<main class="container oj-page">' +
      '  <div class="page-hd message-head"><div><h1>消息中心</h1><p>回复、点赞、比赛提醒和系统公告都会出现在这里。</p></div>' +
      (App.unreadCount() ? '<button class="btn btn-ghost btn-sm" onclick="Pages.readAllMessages()">全部标为已读</button>' : "") +
      "  </div>" +
      '  <div class="rank-tabs">' +
      types.map(function (t) {
        return '<a class="rank-tab' + (filter === t[0] ? " active" : "") + '" href="#/messages' + (t[0] === "ALL" ? "" : "?type=" + t[0]) + '">' + t[1] +
          (t[0] === "UNREAD" && App.unreadCount() ? ' <span class="tab-count">' + App.unreadCount() + "</span>" : "") + "</a>";
      }).join("") +
      "  </div>" +
      '  <div class="card message-list">' +
      (list.length
        ? list.map(function (m) {
            const unread = !App.isMessageRead(m.id);
            return '<a class="message-row' + (unread ? " unread" : "") + '" href="' + (m.link || "#/messages") + '" onclick="Pages.readMessage(' + m.id + ')">' +
              '<span class="message-dot"></span>' +
              '<span class="message-kind ' + m.type + '">' + labels[m.type] + "</span>" +
              '<div class="message-main"><b>' + esc(m.title) + "</b><p>" + esc(m.body) + "</p></div>" +
              "<span class='message-time'>" + fmtTopicTime(m.createdAt) + "</span></a>";
          }).join("")
        : '<div class="home-empty">没有消息</div>') +
      "  </div>" +
      "</main>"
    );
  }

  function readMessage(id) {
    App.markMessageRead(id);
  }

  function readAllMessages() {
    App.markAllMessagesRead();
    App.render();
    App.toast("已全部标为已读", "ok");
  }

  function followUser(id) {
    const on = App.toggleFollow(id);
    App.toast(on ? "已关注" : "已取消关注", on ? "ok" : "");
    App.render();
  }

  /* ---------- 题目详情 ---------- */
  function problemDetail(no, route) {
    const p = App.findProblem(no);
    if (!p) return notFound("题目不存在");
    currentProblem = p;
    const fav = App.isFavorite(p.no);
    const user = App.state.user;
    const initial = esc((user.nickname || user.username || "U").slice(0, 1));
    const list = DB.problems;
    const idx = list.findIndex(function (x) { return String(x.no) === String(no); });
    const prev = idx > 0 ? list[idx - 1] : null;
    const next = idx >= 0 && idx < list.length - 1 ? list[idx + 1] : null;
    const tabQuery = route && route.query ? route.query.tab : "";
    const tab = ["statement", "solutions", "discussions", "records"].indexOf(tabQuery) >= 0 ? tabQuery : "statement";

    document.title = "#" + p.no + " " + p.title + " · AlgoJudge";

    document.getElementById("app").innerHTML =
      '<div class="pd-root" id="pd-root">' +
      '  <header class="pd-head">' +
      '    <div class="pd-head-l">' +
      '      <a class="pd-back" href="#/problems" title="返回题库">←</a>' +
      '      <a class="pd-brand" href="#/problems"><span class="pd-logo">A</span>AlgoJudge</a>' +
      '      <span class="pd-head-div"></span>' +
      '      <span class="pd-no">#' + p.no + "</span>" +
      '      <span class="pd-title" title="' + esc(p.title) + '">' + esc(p.title) + "</span>" +
      "      " + App.diffBadge(p.difficulty) +
      "    </div>" +
      '    <div class="pd-head-r">' +
      '      <span class="pd-limit">时限 <b>' + p.timeLimitMs + "</b> ms</span>" +
      '      <span class="pd-limit">内存 <b>' + p.memoryLimitMb + "</b> MB</span>" +
      '      <button class="pd-fav' + (fav ? " on" : "") + '" id="fav-btn" onclick="Pages.toggleFav(' + p.no + ')">' +
      (fav ? "★ 已收藏" : "☆ 收藏") +
      "</button>" +
      '      <a class="pd-link" href="#/problems/' + p.no + '?tab=records">提交记录</a>' +
      '      <a class="pd-user" href="#/profile" title="' + esc(user.nickname) + '">' + initial + "</a>" +
      "    </div>" +
      "  </header>" +
      '  <div class="pd-body" id="pd-body">' +
      '    <section class="pd-statement">' +
      problemSideHTML(p, tab, prev, next) +
      "    </section>" +
      '    <div class="pd-splitter" id="pd-splitter" role="separator" aria-orientation="vertical" tabindex="0" title="拖动调整题面宽度"></div>' +
      workbenchHTML(p) +
      "  </div>" +
      "</div>";

    bindEditor(p);
    bindSplitter();
  }

  /* ---------- 做题页左侧：题面 / 题解 / 讨论 / 提交记录 ---------- */
  function problemSideHTML(p, tab, prev, next) {
    const topics = topicList().filter(function (t) { return String(t.problemNo) === String(p.no); });
    const counts = {
      solutions: topics.filter(function (t) { return t.type === "solution"; }).length,
      discussions: topics.filter(function (t) { return t.type === "discussion"; }).length,
      records: App.state.submissions.filter(function (s) { return String(s.problemNo) === String(p.no); }).length
    };
    const tabs = [
      { key: "statement", label: "题面", count: 0 },
      { key: "solutions", label: "题解", count: counts.solutions },
      { key: "discussions", label: "讨论", count: counts.discussions },
      { key: "records", label: "做题记录", count: counts.records }
    ];
    let body = "";
    if (tab === "solutions") body = topicTabHTML(p, "solution");
    else if (tab === "discussions") body = topicTabHTML(p, "discussion");
    else if (tab === "records") body = recordsTabHTML(p);
    else body = statementHTML(p, prev, next);

    return (
      '<div class="pd-side-tabs">' +
      tabs.map(function (t) {
        const href = t.key === "statement" ? "#/problems/" + p.no : "#/problems/" + p.no + "?tab=" + t.key;
        return '<a class="pd-side-tab' + (tab === t.key ? " active" : "") + '" href="' + href + '">' +
          t.label + (t.count ? '<span class="pd-tab-count">' + t.count + "</span>" : "") + "</a>";
      }).join("") +
      "</div>" +
      '<div class="pd-statement-inner">' + body + "</div>"
    );
  }

  function statementHTML(p, prev, next) {
    return (
      '<div class="pd-meta">' +
      '<span>通过率 ' + p.passRate + "%</span>" +
      '<span>来源 ' + esc(p.source) + "</span>" +
      p.tags.map(function (t) { return '<span class="tag-mini">' + esc(t) + "</span>"; }).join("") +
      "</div>" +
      '<div class="pd-sec" style="margin-top:0"><h3>问题描述</h3><div class="pd-md">' + p.description + "</div></div>" +
      '<div class="pd-sec"><h3>输入格式</h3><div class="pd-text">' + esc(p.inputFormat) + "</div></div>" +
      '<div class="pd-sec"><h3>输出格式</h3><div class="pd-text">' + esc(p.outputFormat) + "</div></div>" +
      '<div class="pd-sec"><h3>数据范围</h3><div class="pd-constraints">' + esc(p.constraints) + "</div></div>" +
      '<div class="pd-sec"><h3>样例</h3>' + samplesHTML(p) + "</div>" +
      '<div class="pd-sec"><h3>提示</h3><div class="pd-text">提交前可先点「运行样例」检查输入读取；正式环境会在 Docker 容器中编译运行，隐藏用例只返回状态，不返回内容。</div></div>' +
      pagerHTML(prev, next)
    );
  }

  function topicTabHTML(p, type) {
    const isSol = type === "solution";
    const list = topicList().filter(function (t) {
      return String(t.problemNo) === String(p.no) && t.type === type;
    }).sort(function (a, b) { return new Date(b.createdAt) - new Date(a.createdAt); });

    return (
      '<div class="topic-tab-head">' +
      '  <div><h2>' + (isSol ? "题解" : "讨论") + "</h2><p>" +
      (isSol ? "分享你的思路和解法，帮助后来的人。" : "对题目有疑问或想法，可以在这里发起讨论。") + "</p></div>" +
      '  <button class="btn btn-primary btn-sm" onclick="Pages.toggleTopicForm()">' + (isSol ? "写题解" : "发起讨论") + "</button>" +
      "</div>" +
      '<div class="topic-form hide" id="topic-form">' +
      '  <form onsubmit="Pages.submitTopic(event,' + p.no + ',\'' + type + '\')">' +
      '    <input class="input" id="topic-title" maxlength="80" placeholder="标题，简洁描述你的思路或问题">' +
      '    <textarea class="input" id="topic-content" rows="4" placeholder="写清楚思路、关键步骤或你卡住的地方…"></textarea>' +
      '    <div class="topic-form-actions">' +
      '      <button class="btn btn-primary btn-sm" type="submit">发布</button>' +
      '      <button class="btn btn-ghost btn-sm" type="button" onclick="Pages.toggleTopicForm()">取消</button>' +
      "    </div>" +
      "  </form>" +
      "</div>" +
      (list.length
        ? list.map(topicCardHTML).join("")
        : '<div class="topic-empty">还没有' + (isSol ? "题解" : "讨论") + "，来发第一篇。</div>")
    );
  }

  function topicCardHTML(t) {
    const author = App.findUser(t.authorId);
    const liked = App.isLikedTopic(t.id);
    const votes = t.votes + (liked ? 1 : 0);
    const comments = t.comments || [];

    return (
      '<article class="topic-card">' +
      '  <button class="topic-vote' + (liked ? " on" : "") + '" onclick="Pages.likeTopic(' + t.id + ')" title="' + (liked ? "取消点赞" : "点赞") + '">' +
      "    <span>▲</span><b>" + votes + "</b></button>" +
      '  <div class="topic-main">' +
      '    <div class="topic-head"><h3>' + esc(t.title) + "</h3></div>" +
      '    <div class="topic-meta">' + (author ? avatarHTML(author, "sm") + '<a href="#/users/' + author.id + '">' + esc(author.nickname) + "</a>" : "") +
      "      <span>" + fmtTopicTime(t.createdAt) + "</span><span>#" + t.problemNo + "</span></div>" +
      '    <p class="topic-content">' + esc(t.content) + "</p>" +
      '    <div class="topic-foot"><span>' + comments.length + " 条评论</span><span>" + (liked ? "已点赞" : "点赞") + "</span></div>" +
      (comments.length
        ? '<div class="topic-comments">' + comments.map(function (c) {
            const u = App.findUser(c.userId);
            return '<div class="topic-comment"><b>' + esc(u ? u.nickname : "用户") + "</b><span>" + fmtTopicTime(c.createdAt) + "</span><p>" + esc(c.text) + "</p></div>";
          }).join("") + "</div>"
        : "") +
      '    <form class="comment-form" onsubmit="Pages.addComment(event,' + t.id + ')">' +
      '      <input class="input" id="comment-input-' + t.id + '" placeholder="写下你的评论…">' +
      '      <button class="btn btn-sm btn-ghost" type="submit">评论</button>' +
      "    </form>" +
      "  </div>" +
      "</article>"
    );
  }

  function recordsTabHTML(p) {
    const list = App.state.submissions.filter(function (s) { return String(s.problemNo) === String(p.no); });
    return (
      '<div class="topic-tab-head"><div><h2>做题记录</h2><p>你在本题的提交记录，点击可查看逐用例结果。</p></div></div>' +
      (list.length
        ? '<div class="topic-records">' + list.map(function (s) {
            return '<a class="topic-record" href="#/submissions/' + s.id + '">' +
              App.statusBadge(s.status) +
              '<span class="topic-record-lang">' + esc(App.languageLabel(s.language)) + "</span>" +
              '<span class="topic-record-meta">' + App.fmtDate(s.createdAt) + "</span>" +
              '<span class="topic-record-meta">' + App.fmtTime(s.timeUsedMs) + "</span></a>";
          }).join("") + "</div>"
        : '<div class="topic-empty">还没有提交记录，写完代码后点右上角「提交」。</div>')
    );
  }

  function toggleTopicForm() {
    const form = document.getElementById("topic-form");
    if (form) form.classList.toggle("hide");
  }

  function submitTopic(e, no, type) {
    e.preventDefault();
    const title = (document.getElementById("topic-title").value || "").trim();
    const content = (document.getElementById("topic-content").value || "").trim();
    if (!title || !content) return App.toast("请填写标题和内容", "err");
    if (!App.state.newTopics) App.state.newTopics = [];
    App.state.newTopics.unshift({
      id: Date.now(),
      problemNo: Number(no),
      type: type,
      authorId: App.state.user.id,
      votes: 0,
      title: title,
      content: content,
      createdAt: new Date().toISOString(),
      comments: []
    });
    App.save();
    App.render();
    App.toast(type === "solution" ? "题解已发布" : "讨论已发布", "ok");
  }

  function likeTopic(id) {
    const on = App.toggleLikeTopic(id);
    App.toast(on ? "已点赞" : "已取消点赞");
    App.render();
  }

  function addComment(e, id) {
    e.preventDefault();
    const input = document.getElementById("comment-input-" + id);
    const text = (input && input.value || "").trim();
    if (!text) return App.toast("请输入评论内容", "err");
    if (!App.state.comments) App.state.comments = {};
    if (!App.state.comments[id]) App.state.comments[id] = [];
    App.state.comments[id].push({
      userId: App.state.user.id,
      text: text,
      createdAt: new Date().toISOString()
    });
    App.save();
    App.render();
    App.toast("评论已发布", "ok");
  }

  function pagerHTML(prev, next) {
    function cell(item, dir) {
      if (!item) return '<span class="pd-page off"></span>';
      return (
        '<a class="pd-page ' + dir + '" href="#/problems/' + item.no + '">' +
        "<small>" + (dir === "prev" ? "← 上一题" : "下一题 →") + "</small>" +
        "<b>#" + item.no + " " + esc(item.title) + "</b></a>"
      );
    }
    return '<div class="pd-pager">' + cell(prev, "prev") + cell(next, "next") + "</div>";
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
      '<section class="pd-work">' +
      '  <div class="pd-editor-bar">' +
      '    <span class="pd-file"><i></i><span id="editor-file">' + App.languageFile(currentLanguage) + "</span></span>" +
      '    <div class="pd-editor-tools">' +
      '      <select id="language-select" class="pd-select" title="编程语言" onchange="Pages.changeLanguage(this.value)">' +
      DB.languages
        .map(function (l) {
          return '<option value="' + l.code + '"' + (l.code === currentLanguage ? " selected" : "") + ">" + l.label + "</option>";
        })
        .join("") +
      "      </select>" +
      '      <button class="pd-mini" onclick="Pages.resetCode()">重置</button>' +
      "    </div>" +
      "  </div>" +
      '  <div class="pd-editor">' +
      '    <div class="pd-gutter" id="code-gutter"></div>' +
      '    <textarea id="code-area" class="pd-code" spellcheck="false" autocomplete="off" wrap="off"></textarea>' +
      "  </div>" +
      '  <div class="pd-console" id="pd-console">' +
      '    <div class="pd-console-hd"><span>控制台</span><button class="pd-mini" onclick="Pages.closeConsole()">收起</button></div>' +
      '    <div class="pd-console-bd">' +
      '      <div id="run-output" class="run-output hide"></div>' +
      '      <div id="submit-status" class="submit-status hide"></div>' +
      "    </div>" +
      "  </div>" +
      '  <div class="pd-actions">' +
      '    <span class="pd-draft">草稿自动保存 · 原型模拟判题，正式版由后端执行测试用例</span>' +
      '    <div class="pd-actions-r">' +
      '      <button class="pd-btn" onclick="Pages.toggleConsole()">控制台</button>' +
      '      <button class="pd-btn" onclick="Pages.runSample()">运行样例</button>' +
      '      <button class="pd-btn pd-btn-primary" id="submit-btn" onclick="Pages.submitCode()">提交</button>' +
      "    </div>" +
      "  </div>" +
      "</section>"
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
      if ((e.ctrlKey || e.metaKey) && e.key === "Enter") {
        e.preventDefault();
        submitCode();
        return;
      }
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

  /* 题面 / 编辑器之间的分栏拖拽 */
  function bindSplitter() {
    const root = document.getElementById("pd-root");
    const body = document.getElementById("pd-body");
    const splitter = document.getElementById("pd-splitter");
    if (!root || !body || !splitter) return;

    let dragging = false;

    function apply(clientX) {
      const rect = body.getBoundingClientRect();
      if (!rect.width) return;
      let pct = ((clientX - rect.left) / rect.width) * 100;
      pct = Math.max(30, Math.min(70, pct));
      root.style.setProperty("--pd-left", pct + "%");
    }

    splitter.addEventListener("pointerdown", function (e) {
      dragging = true;
      splitter.setPointerCapture(e.pointerId);
      document.body.classList.add("pd-dragging");
      apply(e.clientX);
      e.preventDefault();
    });
    splitter.addEventListener("pointermove", function (e) {
      if (dragging) apply(e.clientX);
    });
    splitter.addEventListener("pointerup", function () {
      dragging = false;
      document.body.classList.remove("pd-dragging");
    });
    splitter.addEventListener("pointercancel", function () {
      dragging = false;
      document.body.classList.remove("pd-dragging");
    });
    splitter.addEventListener("keydown", function (e) {
      if (e.key !== "ArrowLeft" && e.key !== "ArrowRight") return;
      const cur = parseFloat(getComputedStyle(root).getPropertyValue("--pd-left")) || 46;
      const next = e.key === "ArrowLeft" ? cur - 2 : cur + 2;
      root.style.setProperty("--pd-left", Math.max(30, Math.min(70, next)) + "%");
      e.preventDefault();
    });
  }

  /* 控制台面板 */
  function openConsole() {
    const box = document.getElementById("pd-console");
    if (box) box.classList.add("open");
  }

  function closeConsole() {
    const box = document.getElementById("pd-console");
    if (box) box.classList.remove("open");
  }

  function toggleConsole() {
    const box = document.getElementById("pd-console");
    if (!box) return;
    box.classList.toggle("open");
    if (box.classList.contains("open")) box.scrollTop = box.scrollHeight;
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
      btn.className = "pd-fav" + (on ? " on" : "");
      btn.textContent = on ? "★ 已收藏" : "☆ 收藏";
    }
  }

  function runSample() {
    if (!currentProblem) return;
    const out = document.getElementById("run-output");
    const code = document.getElementById("code-area").value.trim();
    if (!code) return App.toast("请先编写代码", "err");
    const s = currentProblem.samples[0];
    const verdict = judgeCode(currentProblem, code, currentLanguage);
    const ok = verdict === "ACCEPTED";
    openConsole();
    out.classList.remove("hide");
    out.innerHTML =
      '<div class="row between"><b>运行样例 1</b><span class="badge ' + (ok ? "badge-green" : "badge-red") + '">' + (ok ? "通过" : App.statusMeta(verdict).zh) + "</span></div>" +
      '<div class="text-sm text-muted mt-8">输入：<span class="mono">' + esc(s.input.trim()) + "</span></div>" +
      '<div class="text-sm text-muted">预期：<span class="mono">' + esc(s.output.trim()) + "</span>" + (ok ? " · 用时 12 ms · 内存 36 MB" : "") + "</div>" +
      '<div class="hint mt-8">' + (ok ? "输出与预期一致。" : "样例未通过：请检查输入读取、计算逻辑和输出格式。") + "正式版由后端在容器中执行。</div>";
  }

  /* 原型判题：根据代码结构和题目特征模拟结果，正式版由后端执行测试用例 */
  function judgeCode(p, code, language) {
    const src = String(code || "").trim();
    if (!src) return "COMPILE_ERROR";
    if (!syntaxLooksValid(src, language)) return "COMPILE_ERROR";
    if (/(while\s*\(\s*(true|1)\s*\)|for\s*\(\s*;\s*;\s*\))/i.test(src) && !/break\s*;/.test(src)) {
      return "TIME_LIMIT_EXCEEDED";
    }
    if (/TODO|待实现/.test(src)) return "WRONG_ANSWER";
    if (!hasOutput(src, language)) return "WRONG_ANSWER";
    if (!hasInput(src, language)) return "WRONG_ANSWER";
    if (!problemPatternOK(p.no, src)) return "WRONG_ANSWER";
    return "ACCEPTED";
  }

  function syntaxLooksValid(src, language) {
    if (language === "C" || language === "CPP" || language === "JAVA") {
      if (!/\bmain\s*\(/.test(src)) return false;
    }
    if (!balanced(src, "{", "}")) return false;
    if (!balanced(src, "(", ")")) return false;
    if (language === "C" || language === "CPP") {
      if ((src.match(/\[/g) || []).length !== (src.match(/\]/g) || []).length) return false;
    }
    return true;
  }

  function balanced(src, open, close) {
    let depth = 0;
    for (let i = 0; i < src.length; i++) {
      if (src[i] === open) depth++;
      else if (src[i] === close) {
        depth--;
        if (depth < 0) return false;
      }
    }
    return depth === 0;
  }

  function hasInput(src, language) {
    if (language === "C" || language === "CPP") return /(cin\s*>>|scanf\s*\(|getchar\s*\(|fgets\s*\(|gets\s*\()/.test(src);
    if (language === "JAVA") return /(Scanner|BufferedReader|System\.in|readLine\s*\()/.test(src);
    return /(input\s*\(|sys\.stdin|readline\s*\()/.test(src);
  }

  function hasOutput(src, language) {
    if (language === "C" || language === "CPP") return /(cout\s*<<|printf\s*\(|puts\s*\(|putchar\s*\()/.test(src);
    if (language === "JAVA") return /(System\.out|print\s*\(|println\s*\()/.test(src);
    return /(print\s*\(|sys\.stdout)/.test(src);
  }

  function problemPatternOK(no, src) {
    const s = src.toLowerCase();
    if (no === 1001) return /([a-z]\s*\+\s*[a-z]|add\s*\()/i.test(src);
    if (no === 1002) return /(max|maximum|>)/.test(s);
    if (no === 1003) return /(reverse|swap|\[::-1\]|stringbuilder|双指针)/.test(s);
    if (no === 1004) return /(aeiou|vowel|元音)/.test(s);
    if (no === 1005) return /(mid|binary|二分)/.test(s) && /(while|for)/.test(s);
    if (no === 1006) return /(dijkstra|spfa|bfs|dist|queue|优先队列|邻接)/.test(s);
    return true;
  }

  function stepsHTML(done) {
    const steps = ["提交成功，已进入判题队列", "判题机取任务，编译源代码", "运行测试用例并比对输出"];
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
    const verdict = judgeCode(p, code, language);
    const btn = document.getElementById("submit-btn");
    const box = document.getElementById("submit-status");
    btn.disabled = true;
    btn.textContent = "提交中…";
    openConsole();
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
    const icon = sub.status === "ACCEPTED" ? "✓" : sub.status === "WRONG_ANSWER" ? "✕" : "!";
    const passed = sub.cases.filter(function (c) {
      return c.status === "ACCEPTED";
    }).length;

    const user = App.state.user;
    const initial = esc((user.nickname || user.username || "U").slice(0, 1));
    document.title = meta.label + " · #" + sub.problemNo + " · AlgoJudge";

    document.getElementById("app").innerHTML =
      '<div class="sr-root">' +
      '  <header class="sr-head">' +
      '    <a class="pd-back" href="#/problems/' + sub.problemNo + '" title="返回题目">←</a>' +
      '    <a class="sr-brand" href="#/home"><span class="pd-logo">A</span>AlgoJudge</a>' +
      '    <span class="sr-sep"></span>' +
      '    <span class="sr-problem">#' + sub.problemNo + " " + (p ? esc(p.title) : "") + "</span>" +
      '    <span class="badge badge-gray">提交 #' + sub.id + "</span>" +
      '    <div class="sr-head-r">' +
      '      <a class="pd-link" href="#/profile?tab=submissions">提交记录</a>' +
      '      <a class="pd-user" href="#/profile" title="' + esc(user.nickname) + '">' + initial + "</a>" +
      "    </div>" +
      "  </header>" +
      '  <main class="sr-main">' +
      '    <section class="sr-verdict ' + tone + '">' +
      '      <div class="sr-verdict-icon">' + icon + "</div>" +
      '      <div class="sr-verdict-main"><h1>' + meta.label + "</h1><p>" + meta.zh + " · " +
      esc(App.languageLabel(sub.language)) + " · 提交 #" + sub.id + "</p></div>" +
      '      <div class="sr-verdict-actions">' +
      '        <a class="btn btn-ghost" href="#/problems/' + sub.problemNo + '">返回题目</a>' +
      '        <button class="btn btn-primary" onclick="Pages.retrySubmission(' + sub.id + ')">编辑代码重试</button>' +
      "      </div>" +
      "    </section>" +
      '    <div class="sr-stats">' +
      "      <div><b>" + App.fmtTime(sub.timeUsedMs) + "</b><span>用时</span></div>" +
      "      <div><b>" + App.fmtMemory(sub.memoryUsedKb) + "</b><span>内存</span></div>" +
      "      <div><b>" + esc(App.languageLabel(sub.language)) + "</b><span>语言</span></div>" +
      "      <div><b>" + (sub.cases.length ? passed + " / " + sub.cases.length : "- / -") + "</b><span>通过用例</span></div>" +
      "      <div><b>" + App.fmtDate(sub.createdAt) + "</b><span>提交时间</span></div>" +
      "    </div>" +
      (sub.status === "COMPILE_ERROR" && sub.compileMessage
        ? '<section class="card sr-panel"><div class="card-hd"><div class="card-title"><span class="dot"></span>编译信息</div></div>' +
          '<div class="card-bd"><div class="compile-box">' + esc(sub.compileMessage) + "</div></div></section>"
        : "") +
      (sub.cases.length
        ? '<section class="card sr-panel"><div class="card-hd"><div class="card-title"><span class="dot"></span>逐用例结果</div>' +
          '<span class="text-xs text-muted">隐藏用例仅展示状态，不返回输入输出</span></div>' + casesTable(sub) + "</section>"
        : "") +
      '    <section class="card sr-panel">' +
      '      <div class="card-hd"><div class="card-title"><span class="dot"></span>提交代码</div>' +
      '        <div class="row gap-8"><span class="badge badge-gray">' + esc(App.languageLabel(sub.language)) + "</span>" +
      '        <button class="btn btn-sm btn-ghost" onclick="Pages.copySubmissionCode(' + sub.id + ')">复制代码</button></div></div>' +
      '      <pre class="sr-code">' + esc(sub.sourceCode || "") + "</pre>" +
      "    </section>" +
      "  </main>" +
      "</div>";
  }

  function retrySubmission(id) {
    const sub = App.getSubmission(id);
    if (!sub) return;
    currentLanguage = sub.language;
    try {
      sessionStorage.setItem("algojudge_draft_" + sub.problemNo + "_" + sub.language, sub.sourceCode || "");
    } catch (e) {}
    App.go("#/problems/" + sub.problemNo);
  }

  function copySubmissionCode(id) {
    const sub = App.getSubmission(id);
    if (sub) App.copyText(sub.sourceCode || "");
  }

  function casesTable(sub) {
    if (!sub.cases.length) {
      return '<div class="empty"><p>没有可展示的用例结果</p></div>';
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
        '        <span class="badge badge-indigo">' + esc(user.role) + "</span></div>" +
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

  function statHTML(label, value, unit) {
    return (
      '<div class="stat"><div class="stat-top"><span>' + esc(label) + "</span></div>" +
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
    if (!list.length) return emptyHTML("", "还没有提交记录");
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
    if (!favs.length) return emptyHTML("", "还没有收藏题目");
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
    return '<div class="empty">' + (icon ? '<div class="big">' + icon + "</div>" : "") + "<p>" + esc(text) + "</p></div>";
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
    toggleConsole: toggleConsole,
    closeConsole: closeConsole,
    editProfile: editProfile,
    saveProfile: saveProfile,
    joinContest: joinContest,
    toggleTopicForm: toggleTopicForm,
    submitTopic: submitTopic,
    likeTopic: likeTopic,
    addComment: addComment,
    followUser: followUser,
    readMessage: readMessage,
    readAllMessages: readAllMessages,
    retrySubmission: retrySubmission,
    copySubmissionCode: copySubmissionCode
  };
})();
