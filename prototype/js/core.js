/* ============================================================
   AlgoJudge · 核心层
   状态 / 路由 / 通用组件 / 枚举展示
   ============================================================ */
window.App = (function () {
  "use strict";

  const LS_KEY = "algojudge_prototype_v1";

  const STATUS = {
    PENDING: { label: "Pending", zh: "排队中", short: "PD", cls: "badge-gray" },
    QUEUED: { label: "Queued", zh: "已入队", short: "QU", cls: "badge-gray" },
    JUDGING: { label: "Judging", zh: "判题中", short: "JD", cls: "badge-indigo" },
    ACCEPTED: { label: "Accepted", zh: "通过", short: "AC", cls: "badge-green" },
    WRONG_ANSWER: { label: "Wrong Answer", zh: "答案错误", short: "WA", cls: "badge-red" },
    TIME_LIMIT_EXCEEDED: { label: "Time Limit Exceeded", zh: "运行超时", short: "TLE", cls: "badge-amber" },
    MEMORY_LIMIT_EXCEEDED: { label: "Memory Limit Exceeded", zh: "内存超限", short: "MLE", cls: "badge-amber" },
    RUNTIME_ERROR: { label: "Runtime Error", zh: "运行错误", short: "RE", cls: "badge-red" },
    COMPILE_ERROR: { label: "Compile Error", zh: "编译错误", short: "CE", cls: "badge-amber" },
    OUTPUT_LIMIT_EXCEEDED: { label: "Output Limit Exceeded", zh: "输出超限", short: "OLE", cls: "badge-amber" },
    SYSTEM_ERROR: { label: "System Error", zh: "系统错误", short: "SE", cls: "badge-gray" }
  };

  const DIFFICULTY = {
    EASY: { label: "简单", cls: "badge-green" },
    MEDIUM: { label: "中等", cls: "badge-amber" },
    HARD: { label: "困难", cls: "badge-red" }
  };

  const esc = (s) =>
    String(s == null ? "" : s)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");

  function defaultState() {
    return {
      loggedIn: false,
      user: Object.assign({}, DB.user),
      submissions: JSON.parse(JSON.stringify(DB.submissions)),
      favorites: DB.favorites.slice(),
      registeredContests: [],
      following: [2, 3],
      likedTopics: [],
      readMessages: DB.messages.filter(function (m) { return m.read; }).map(function (m) { return m.id; }),
      newTopics: [],
      comments: {}
    };
  }

  let state;
  try {
    const raw = localStorage.getItem(LS_KEY);
    state = raw ? Object.assign(defaultState(), JSON.parse(raw)) : defaultState();
  } catch (e) {
    state = defaultState();
  }

  function save() {
    try {
      localStorage.setItem(LS_KEY, JSON.stringify(state));
    } catch (e) {
      /* file:// 环境忽略 */
    }
  }

  function resetDemo() {
    try {
      localStorage.removeItem(LS_KEY);
    } catch (e) {}
    const fresh = defaultState();
    Object.keys(state).forEach((k) => delete state[k]);
    Object.assign(state, fresh);
    save();
    go("#/login");
    toast("演示数据已重置", "ok");
  }

  /* ---------- 路由 ---------- */
  function parseHash() {
    const raw = (location.hash || "").replace(/^#\/?/, "");
    const [path, qs] = raw.split("?");
    return {
      segs: path.split("/").filter(Boolean),
      query: Object.fromEntries(new URLSearchParams(qs || ""))
    };
  }

  function go(hash) {
    if (location.hash === hash) {
      render();
      return;
    }
    location.hash = hash;
    // 兜底：file:// 或部分无头环境下 hashchange 可能不触发
    setTimeout(render, 0);
  }

  function render() {
    Pages.render(parseHash());
    window.scrollTo(0, 0);
  }

  /* ---------- 通用组件 ---------- */
  function toast(msg, type) {
    const root = document.getElementById("toast-root");
    if (!root) return;
    const el = document.createElement("div");
    el.className = "toast " + (type || "");
    el.textContent = (type === "ok" ? "✓ " : type === "err" ? "! " : "") + msg;
    root.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transform = "translateY(8px)";
      setTimeout(() => el.remove(), 220);
    }, 2200);
  }

  function modal(title, body, footer) {
    const root = document.getElementById("modal-root");
    if (!root) return;
    root.innerHTML =
      '<div class="mask" onclick="if(event.target===this)App.closeModal()">' +
      '  <div class="modal">' +
      '    <div class="modal-hd"><h3>' + esc(title) + '</h3>' +
      '      <button class="x-btn" onclick="App.closeModal()">✕</button></div>' +
      '    <div class="modal-bd">' + body + "</div>" +
      (footer ? '    <div class="modal-ft">' + footer + "</div>" : "") +
      "  </div></div>";
  }

  function closeModal() {
    const root = document.getElementById("modal-root");
    if (root) root.innerHTML = "";
  }

  function toggleMenu(e) {
    if (e) e.stopPropagation();
    const menu = document.getElementById("user-menu");
    if (menu) menu.classList.toggle("open");
  }

  function shell(active, content) {
    const user = state.user;
    const initial = esc((user.nickname || user.username || "U").slice(0, 1));
    return (
      '<header class="topbar">' +
      '  <div class="container topbar-inner">' +
      '    <a class="brand" href="#/home">' +
      '      <div class="brand-mark">A</div>' +
      "      <span>AlgoJudge<small>算法在线评测</small></span>" +
      "    </a>" +
      '    <nav class="nav">' +
      '      <a href="#/home" class="' + (active === "home" ? "active" : "") + '">首页</a>' +
      '      <a href="#/problems" class="' + (active === "problems" ? "active" : "") + '">题库</a>' +
      '      <a href="#/contests" class="' + (active === "contests" ? "active" : "") + '">比赛</a>' +
      '      <a href="#/ranking" class="' + (active === "ranking" ? "active" : "") + '">排名</a>' +
      '      <a href="#/community" class="' + (active === "community" ? "active" : "") + '">社区</a>' +
      "    </nav>" +
      '    <div class="topbar-right">' +
      '      <a class="topbar-quick hide-sm" href="#/profile?tab=submissions">提交记录</a>' +
      '      <span class="topbar-streak hide-sm">连续 6 天</span>' +
      '      <a class="topbar-msg" href="#/messages" title="消息中心">' +
      '        <svg width="17" height="17" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M18 8a6 6 0 0 0-12 0c0 7-3 9-3 9h18s-3-2-3-9"/><path d="M13.7 21a2 2 0 0 1-3.4 0"/></svg>' +
      (unreadCount() ? '<span class="topbar-msg-count">' + unreadCount() + "</span>" : "") +
      "      </a>" +
      '      <div class="user-menu" id="user-menu">' +
      '        <div class="avatar" onclick="App.toggleMenu(event)">' + initial + "</div>" +
      '        <div class="dropdown">' +
      '          <div style="padding:10px 10px 8px"><b>' + esc(user.nickname) + "</b>" +
      '            <div class="text-xs text-muted">@' + esc(user.username) + "</div></div>" +
      '          <div class="divider"></div>' +
      '          <a href="#/profile">个人中心</a>' +
      '          <a href="#/profile?tab=submissions">提交记录</a>' +
      '          <div class="divider"></div>' +
      '          <button onclick="App.logout()">退出登录</button>' +
      "        </div>" +
      "      </div>" +
      "    </div>" +
      "  </div>" +
      "</header>" +
      content +
      '<footer style="padding:22px 0 34px;color:var(--muted);font-size:11.5px;text-align:center">' +
      "  算法刷题网站 · AlgoJudge 交互原型 · 数据为 localStorage mock，不连接后端" +
      "</footer>"
    );
  }

  /* ---------- 枚举展示 ---------- */
  function statusMeta(status) {
    return STATUS[status] || { label: status, zh: status, short: status, cls: "badge-gray" };
  }

  function statusBadge(status, long) {
    const m = statusMeta(status);
    return '<span class="badge ' + m.cls + '">' + (long ? m.label : m.short) + "</span>";
  }

  function diffMeta(d) {
    return DIFFICULTY[d] || { label: d, cls: "badge-gray" };
  }

  function diffBadge(d) {
    const m = diffMeta(d);
    return '<span class="badge ' + m.cls + '">' + m.label + "</span>";
  }

  function languageLabel(code) {
    const lang = DB.languages.find(function (l) {
      return l.code === code;
    });
    return lang ? lang.label : code;
  }

  function languageFile(code) {
    const lang = DB.languages.find(function (l) {
      return l.code === code;
    });
    return lang ? lang.file : "Main.java";
  }

  /* ---------- 格式化 ---------- */
  function fmtDate(iso) {
    if (!iso) return "-";
    try {
      return new Date(iso).toLocaleString("zh-CN", {
        timeZone: "Asia/Shanghai",
        year: "numeric",
        month: "2-digit",
        day: "2-digit",
        hour: "2-digit",
        minute: "2-digit",
        hour12: false
      });
    } catch (e) {
      return iso;
    }
  }

  function fmtMemory(kb) {
    if (kb == null) return "-";
    if (kb < 1024) return kb + " KB";
    return (kb / 1024).toFixed(1) + " MB";
  }

  function fmtTime(ms) {
    return ms == null ? "-" : ms + " ms";
  }

  function copyText(text) {
    const done = () => toast("已复制", "ok");
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(done).catch(() => toast("复制失败", "err"));
    } else {
      const ta = document.createElement("textarea");
      ta.value = text;
      document.body.appendChild(ta);
      ta.select();
      try {
        document.execCommand("copy");
        done();
      } catch (e) {
        toast("复制失败", "err");
      }
      ta.remove();
    }
  }

  /* ---------- 业务动作 ---------- */
  function login(name) {
    state.loggedIn = true;
    if (name && name !== "demo") state.user.nickname = name;
    save();
  }

  function logout() {
    state.loggedIn = false;
    save();
    closeModal();
    go("#/login");
    toast("已退出登录");
  }

  function addSubmission(sub) {
    state.submissions.unshift(sub);
    save();
  }

  function getSubmission(id) {
    return state.submissions.find((s) => String(s.id) === String(id));
  }

  function findProblem(no) {
    return DB.problems.find((p) => String(p.no) === String(no));
  }

  function findUser(id) {
    const u = DB.users.find((x) => String(x.id) === String(id));
    if (!u) return null;
    if (String(u.id) === String(state.user.id)) {
      return Object.assign({}, u, {
        nickname: state.user.nickname,
        username: state.user.username,
        bio: state.user.bio,
        solved: DB.problems.filter(function (p) { return p.status === "SOLVED"; }).length
      });
    }
    return u;
  }

  function currentUser() {
    return findUser(state.user.id);
  }

  function isRegistered(contestId) {
    return (state.registeredContests || []).indexOf(String(contestId)) >= 0;
  }

  function registerContest(contestId) {
    if (!state.registeredContests) state.registeredContests = [];
    if (isRegistered(contestId)) return false;
    state.registeredContests.push(String(contestId));
    save();
    return true;
  }

  /* ---------- 社区 ---------- */
  function isFollowing(id) {
    return (state.following || []).indexOf(Number(id)) >= 0;
  }

  function toggleFollow(id) {
    if (!state.following) state.following = [];
    const n = Number(id);
    const i = state.following.indexOf(n);
    if (i >= 0) state.following.splice(i, 1);
    else state.following.push(n);
    save();
    return i < 0;
  }

  function isLikedTopic(id) {
    return (state.likedTopics || []).indexOf(Number(id)) >= 0;
  }

  function toggleLikeTopic(id) {
    if (!state.likedTopics) state.likedTopics = [];
    const n = Number(id);
    const i = state.likedTopics.indexOf(n);
    if (i >= 0) state.likedTopics.splice(i, 1);
    else state.likedTopics.push(n);
    save();
    return i < 0;
  }

  function isMessageRead(id) {
    return (state.readMessages || []).indexOf(Number(id)) >= 0;
  }

  function markMessageRead(id) {
    if (!state.readMessages) state.readMessages = [];
    const n = Number(id);
    if (state.readMessages.indexOf(n) < 0) {
      state.readMessages.push(n);
      save();
    }
  }

  function markAllMessagesRead() {
    state.readMessages = DB.messages.map(function (m) { return m.id; });
    save();
  }

  function unreadCount() {
    return DB.messages.filter(function (m) { return !isMessageRead(m.id); }).length;
  }

  function toggleFavorite(no) {
    const i = state.favorites.indexOf(Number(no));
    if (i >= 0) {
      state.favorites.splice(i, 1);
      toast("已取消收藏");
    } else {
      state.favorites.push(Number(no));
      toast("已加入收藏", "ok");
    }
    save();
    return i < 0;
  }

  function isFavorite(no) {
    return state.favorites.indexOf(Number(no)) >= 0;
  }

  /* ---------- 启动 ---------- */
  function init() {
    document.addEventListener("hashchange", render);
    document.addEventListener("click", function (e) {
      const menu = document.getElementById("user-menu");
      if (menu && !menu.contains(e.target)) menu.classList.remove("open");

      // 拦截站内链接，避免 file:// 下 hashchange 不触发导致页面不切换
      const link = e.target.closest ? e.target.closest('a[href^="#/"]') : null;
      if (link) {
        e.preventDefault();
        go(link.getAttribute("href"));
      }
    });
    if (!location.hash) {
      location.hash = state.loggedIn ? "#/home" : "#/login";
    }
    render();

    // 兜底监听：部分环境（file://、无头浏览器）改 hash 不触发 hashchange
    let lastHash = location.hash;
    setInterval(function () {
      if (location.hash !== lastHash) {
        lastHash = location.hash;
        render();
      }
    }, 300);
  }

  return {
    get state() { return state; },
    save: save,
    go: go,
    render: render,
    parseHash: parseHash,
    shell: shell,
    toast: toast,
    modal: modal,
    closeModal: closeModal,
    toggleMenu: toggleMenu,
    statusMeta: statusMeta,
    statusBadge: statusBadge,
    diffMeta: diffMeta,
    diffBadge: diffBadge,
    languageLabel: languageLabel,
    languageFile: languageFile,
    fmtDate: fmtDate,
    fmtMemory: fmtMemory,
    fmtTime: fmtTime,
    copyText: copyText,
    login: login,
    logout: logout,
    addSubmission: addSubmission,
    getSubmission: getSubmission,
    findProblem: findProblem,
    findUser: findUser,
    currentUser: currentUser,
    isRegistered: isRegistered,
    registerContest: registerContest,
    isFollowing: isFollowing,
    toggleFollow: toggleFollow,
    isLikedTopic: isLikedTopic,
    toggleLikeTopic: toggleLikeTopic,
    isMessageRead: isMessageRead,
    markMessageRead: markMessageRead,
    markAllMessagesRead: markAllMessagesRead,
    unreadCount: unreadCount,
    toggleFavorite: toggleFavorite,
    isFavorite: isFavorite,
    resetDemo: resetDemo,
    init: init
  };
})();
