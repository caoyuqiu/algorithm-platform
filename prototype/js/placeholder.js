/* AlgoJudge 模块占位页：所有业务模块统一显示“待开发”，按模块逐步替换。 */
(function () {
  "use strict";

  const MODULES = [
    { key: "home", label: "首页", path: "/home", desc: "首页仪表盘、公告、每日一题与榜单摘要。" },
    { key: "problems", label: "题库", path: "/problems", desc: "题目列表、筛选、题目详情与做题工作台。" },
    { key: "contests", label: "比赛", path: "/contests", desc: "赛事列表、报名、比赛详情与赛内榜单。" },
    { key: "ranking", label: "排名", path: "/ranking", desc: "解题总榜、本周榜、Rating 榜与公开主页。" },
    { key: "community", label: "社区", path: "/community", desc: "题解、讨论、点赞评论与关注动态。" },
    { key: "messages", label: "消息中心", path: "/messages", desc: "回复、点赞、比赛提醒与系统公告。" },
    { key: "profile", label: "个人中心", path: "/profile", desc: "个人资料、提交记录、收藏与统计数据。" },
    { key: "login", label: "登录 / 注册", path: "/login", desc: "账号登录、注册、找回密码与验证码。" }
  ];

  const NAV = ["home", "problems", "contests", "ranking", "community", "messages"];
  const app = document.getElementById("app");

  function parseHash() {
    const raw = (location.hash || "#/home").replace(/^#\/?/, "");
    return raw.split("/").filter(Boolean)[0] || "home";
  }

  function moduleOf(key) {
    return MODULES.find(function (m) { return m.key === key; }) || null;
  }

  function render() {
    const key = parseHash();
    const current = moduleOf(key) || moduleOf("home");
    const active = current.key === "login" || current.key === "profile" ? "" : current.key;

    app.innerHTML =
      '<div class="ph-shell">' +
      '  <header class="topbar">' +
      '    <div class="container topbar-inner">' +
      '      <a class="brand" href="#/home"><span class="brand-mark">A</span><span>AlgoJudge<small>算法在线评测</small></span></a>' +
      '      <nav class="nav">' +
      NAV.map(function (navKey) {
        const item = moduleOf(navKey);
        return '<a href="#' + item.path + '" class="' + (active === navKey ? "active" : "") + '">' + item.label + "</a>";
      }).join("") +
      "      </nav>" +
      '      <div class="topbar-right">' +
      '        <a class="topbar-quick" href="#/profile">个人中心</a>' +
      '        <a class="topbar-quick" href="#/login">登录</a>' +
      "      </div>" +
      "    </div>" +
      "  </header>" +
      '  <main class="container ph-main">' +
      '    <div class="ph-crumb">首页 <span>/</span> ' + current.label + "</div>" +
      '    <section class="ph-panel">' +
      '      <div class="ph-badge">待开发</div>' +
      "      <h1>" + current.label + "</h1>" +
      "      <p>" + current.desc + "</p>" +
      '      <div class="ph-empty-line"></div>' +
      '      <p class="ph-note">该模块尚未开发，确定开发顺序后会在这里逐步替换为真实页面。</p>' +
      '      <div class="ph-meta"><span>模块状态：待开发</span><span>数据：未导入</span></div>' +
      "    </section>" +
      "  </main>" +
      '  <footer class="ph-footer">AlgoJudge · 算法在线评测系统 · 模块开发中</footer>' +
      "</div>";
    document.title = current.label + " · 待开发 · AlgoJudge";
  }

  window.addEventListener("hashchange", render);
  if (!location.hash) location.hash = "#/home";
  render();
})();
