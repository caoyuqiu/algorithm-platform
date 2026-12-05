<script setup lang="ts">
import { computed, nextTick, onMounted, onUnmounted, ref, watch } from "vue";
import hljs from "highlight.js/lib/core";
import cLanguage from "highlight.js/lib/languages/c";
import cppLanguage from "highlight.js/lib/languages/cpp";
import javaLanguage from "highlight.js/lib/languages/java";
import pythonLanguage from "highlight.js/lib/languages/python";
import { useRoute, useRouter } from "vue-router";
import { fetchProblem, fetchProblemNavigation } from "../api/problems";
import type { ProblemNavigation } from "../api/problems";
import { fetchContest } from "../api/contests";
import type { ContestDetail, ContestProblemItem } from "../api/contests";
import { createSubmission, fetchMySubmissions } from "../api/submissions";
import { runCode } from "../api/run";
import type { SubmissionSummary } from "../api/submissions";
import { fetchFavoriteStatus, toggleFavorite } from "../api/favorites";
import ProblemPostsPanel from "../components/ProblemPostsPanel.vue";
import type { ProblemDetail } from "../api/types";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const problem = ref<ProblemDetail | null>(null);
const loading = ref(true);
const error = ref("");
const tab = ref<"statement" | "solutions" | "discussions" | "records">("statement");
const code = ref("");
const language = ref("CPP");
const nav = ref<ProblemNavigation | null>(null);
const pendingNav = ref<number | null>(null);
const confirmSubmit = ref(false);
const favorited = ref(false);
const submitting = ref(false);
const submitError = ref("");
const records = ref<SubmissionSummary[]>([]);
const recordsLoading = ref(false);
const recordsLoaded = ref(false);
const rootEl = ref<HTMLElement | null>(null);
const bodyEl = ref<HTMLElement | null>(null);
const codeEl = ref<HTMLTextAreaElement | null>(null);
const gutterEl = ref<HTMLElement | null>(null);
const highlightEl = ref<HTMLElement | null>(null);
const consoleOpen = ref(false);
const running = ref(false);
const runInput = ref("");
const runOutput = ref("");
const runMeta = ref("");

hljs.registerLanguage("c", cLanguage);
hljs.registerLanguage("cpp", cppLanguage);
hljs.registerLanguage("java", javaLanguage);
hljs.registerLanguage("python", pythonLanguage);

const highlightLanguage = computed(() => {
  const map: Record<string, string> = { C: "c", CPP: "cpp", JAVA: "java", PYTHON: "python" };
  return map[language.value] || "cpp";
});

const highlighted = computed(() => {
  const source = code.value || " ";
  try {
    return hljs.highlight(source, { language: highlightLanguage.value, ignoreIllegals: true }).value + "\n";
  } catch {
    return source.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;") + "\n";
  }
});

const fileNames: Record<string, string> = {
  C: "Main.c",
  CPP: "Main.cpp",
  JAVA: "Main.java",
  PYTHON: "Main.py"
};

const languageLabels: Record<string, string> = {
  C: "C17",
  CPP: "C++17",
  JAVA: "Java 17",
  PYTHON: "Python 3.12"
};

const languageOptions = ["CPP", "C", "JAVA", "PYTHON"];

const currentFileName = computed(() => fileNames[language.value] || "Main.cpp");
const currentLanguageLabel = computed(() => languageLabels[language.value] || language.value);

const lineNumbers = computed(() => {
  const count = Math.max(1, code.value.split("\n").length);
  return Array.from({ length: count }, (_, index) => index + 1).join("\n");
});

const loginLink = computed(() => ({
  path: "/login",
  query: { redirect: route.fullPath }
}));

/** 从比赛进入题目时携带的比赛 ID，提交时会一并带给后端。 */
const contestId = computed(() => {
  const raw = route.query.contestId;
  const value = Number(Array.isArray(raw) ? raw[0] : raw);
  return Number.isFinite(value) && value > 0 ? value : null;
});

/* ---------------- 比赛模式 ---------------- */

const contest = ref<ContestDetail | null>(null);
const contestLoading = ref(false);
const nowMs = ref(Date.now());

const isContestMode = computed(() => contestId.value != null);
const contestStatus = computed(() => contest.value?.status ?? null);
const contestEnded = computed(() => contestStatus.value === "ENDED");

const contestStatusText = computed(() => {
  const map: Record<string, string> = {
    DRAFT: "草稿",
    UPCOMING: "即将开始",
    RUNNING: "进行中",
    ENDED: "已结束"
  };
  return map[contestStatus.value || "UPCOMING"] || "即将开始";
});

const contestCountdown = computed(() => {
  if (!contest.value) return "";
  const start = new Date(contest.value.startAt).getTime();
  const end = new Date(contest.value.endAt).getTime();
  if (contest.value.status === "UPCOMING") return `距开始 ${fmtClock(start - nowMs.value)}`;
  if (contest.value.status === "RUNNING") return `距结束 ${fmtClock(end - nowMs.value)}`;
  return "比赛已结束";
});

function fmtClock(ms: number) {
  const total = Math.max(0, Math.floor(ms / 1000));
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${pad(Math.floor(total / 3600))}:${pad(Math.floor((total % 3600) / 60))}:${pad(total % 60)}`;
}

const contestIndex = computed(() => {
  if (!contest.value || !problem.value) return -1;
  return contest.value.problems.findIndex((item) => item.problemNo === problem.value?.problemNo);
});
const contestCurrent = computed<ContestProblemItem | null>(
  () => (contestIndex.value >= 0 ? contest.value?.problems[contestIndex.value] ?? null : null)
);
const contestPrev = computed<ContestProblemItem | null>(
  () => (contestIndex.value > 0 ? contest.value?.problems[contestIndex.value - 1] ?? null : null)
);
const contestNext = computed<ContestProblemItem | null>(() => {
  if (!contest.value || contestIndex.value < 0) return null;
  return contest.value.problems[contestIndex.value + 1] ?? null;
});

function contestNavTitle(item: ContestProblemItem | null) {
  if (!item) return null;
  return `${item.label} ${item.title || ""}`.trim();
}

/** 比赛模式下用赛内 A/B/C 顺序做上一题/下一题，普通模式用题库顺序。 */
const effectiveNav = computed<ProblemNavigation | null>(() => {
  if (!isContestMode.value) return nav.value;
  if (!contest.value) return null;
  return {
    prevNo: contestPrev.value?.problemNo ?? null,
    prevTitle: contestNavTitle(contestPrev.value),
    nextNo: contestNext.value?.problemNo ?? null,
    nextTitle: contestNavTitle(contestNext.value)
  };
});

async function loadContest() {
  if (!contestId.value) {
    contest.value = null;
    return;
  }
  contestLoading.value = true;
  try {
    contest.value = await fetchContest(contestId.value);
    if (!contestEnded.value && (tab.value === "solutions" || tab.value === "discussions")) {
      tab.value = "statement";
    }
  } catch {
    contest.value = null;
  } finally {
    contestLoading.value = false;
  }
}

/** 消息中心跳转过来时定位到具体题解/讨论。 */
const focusPostId = computed(() => {
  const raw = route.query.post;
  const value = Number(Array.isArray(raw) ? raw[0] : raw);
  return Number.isFinite(value) && value > 0 ? value : null;
});

function tabFromQuery(): "statement" | "solutions" | "discussions" | "records" {
  const raw = Array.isArray(route.query.tab) ? route.query.tab[0] : route.query.tab;
  if (raw === "solutions" || raw === "discussions" || raw === "records") {
    return raw;
  }
  return "statement";
}

function difficultyLabel(value?: string) {
  if (value === "EASY") return "简单";
  if (value === "MEDIUM") return "中等";
  return "困难";
}

function difficultyClass(value?: string) {
  if (value === "EASY") return "badge-green";
  if (value === "MEDIUM") return "badge-amber";
  return "badge-red";
}

function statusLabel(status: string) {
  const map: Record<string, { text: string; cls: string }> = {
    ACCEPTED: { text: "AC", cls: "badge-green" },
    PARTIAL: { text: "部分分", cls: "badge-amber" },
    SKIPPED: { text: "跳过", cls: "badge-gray" },
    WRONG_ANSWER: { text: "WA", cls: "badge-red" },
    TIME_LIMIT_EXCEEDED: { text: "TLE", cls: "badge-amber" },
    MEMORY_LIMIT_EXCEEDED: { text: "MLE", cls: "badge-amber" },
    RUNTIME_ERROR: { text: "RE", cls: "badge-red" },
    COMPILE_ERROR: { text: "CE", cls: "badge-amber" },
    OUTPUT_LIMIT_EXCEEDED: { text: "OLE", cls: "badge-amber" },
    SYSTEM_ERROR: { text: "SE", cls: "badge-gray" },
    PENDING: { text: "等待", cls: "badge-gray" },
    QUEUED: { text: "入队", cls: "badge-gray" },
    JUDGING: { text: "判题中", cls: "badge-indigo" }
  };
  return map[status] || { text: status, cls: "badge-gray" };
}

function fmtDate(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString("zh-CN", { hour12: false });
}

function fmtTime(value: number | null) {
  return value == null ? "-" : `${value} ms`;
}

function fmtMemory(value: number | null) {
  return value == null ? "-" : `${(value / 1024).toFixed(1)} MB`;
}

function syncGutter() {
  if (codeEl.value && gutterEl.value) {
    gutterEl.value.scrollTop = codeEl.value.scrollTop;
  }
  if (codeEl.value && highlightEl.value) {
    highlightEl.value.scrollTop = codeEl.value.scrollTop;
    highlightEl.value.scrollLeft = codeEl.value.scrollLeft;
  }
}

function applyCodeTemplate() {
  code.value = problem.value?.templates?.[language.value] || "";
}

/* ---------------- 编辑器：缩进 / 补全 / 注释 / 草稿 ---------------- */

const INDENT = "    ";
const PAIRS: Record<string, string> = { "(": ")", "[": "]", "{": "}", "\"": "\"", "'": "'" };
const CLOSERS = new Set([")", "]", "}", "\"", "'"]);

const cursorLine = ref(1);
const cursorCol = ref(1);
let draftTimer: number | undefined;
let contestTicker: number | undefined;

function draftKeyOf(lang = language.value) {
  return `algojudge:draft:${problem.value?.problemNo ?? "unknown"}:${lang}`;
}

function submittedKeyOf(lang = language.value) {
  return `algojudge:submitted:${problem.value?.problemNo ?? "unknown"}:${lang}`;
}

/** 最近一次提交时的代码快照，用于判断"当前代码是否还没提交"。 */
function readSubmitted(lang = language.value): string | null {
  if (!problem.value) return null;
  try {
    return localStorage.getItem(submittedKeyOf(lang));
  } catch {
    return null;
  }
}

function markSubmitted() {
  if (!problem.value) return;
  try {
    localStorage.setItem(submittedKeyOf(), code.value);
  } catch {
    /* ignore */
  }
}

/** 与"上次提交快照"比较，没有快照时退回模板；空代码不算未提交。 */
function hasUnsubmittedChanges() {
  const current = code.value;
  if (!current.trim()) return false;
  const baseline = readSubmitted() ?? problem.value?.templates?.[language.value] ?? "";
  return current !== baseline;
}

function saveDraft() {
  if (!problem.value) return;
  try {
    localStorage.setItem(draftKeyOf(), code.value);
  } catch {
    /* 隐私模式等场景忽略 */
  }
}

function readDraft(lang = language.value): string | null {
  if (!problem.value) return null;
  try {
    const value = localStorage.getItem(draftKeyOf(lang));
    // 空白草稿视为没有草稿，回退到模板（同时清掉这条无效记录）
    if (!value || !value.trim()) {
      localStorage.removeItem(draftKeyOf(lang));
      return null;
    }
    return value;
  } catch {
    return null;
  }
}

function clearDraft(lang = language.value) {
  if (!problem.value) return;
  try {
    localStorage.removeItem(draftKeyOf(lang));
  } catch {
    /* ignore */
  }
}

function scheduleDraftSave() {
  if (draftTimer) window.clearTimeout(draftTimer);
  draftTimer = window.setTimeout(saveDraft, 400);
}

function setSelection(start: number, end = start) {
  nextTick(() => {
    const el = codeEl.value;
    if (!el) return;
    el.focus();
    el.selectionStart = start;
    el.selectionEnd = end;
    syncGutter();
    updateCursor();
  });
}

function replaceRange(start: number, end: number, text: string, caret: number) {
  code.value = code.value.slice(0, start) + text + code.value.slice(end);
  scheduleDraftSave();
  setSelection(start + caret);
}

function lineRange(value: string, start: number, end: number) {
  const from = value.lastIndexOf("\n", start - 1) + 1;
  let to = value.indexOf("\n", end);
  if (to === -1) to = value.length;
  return { from, to };
}

/** Tab 缩进 / Shift+Tab 反缩进，支持多行选区。 */
function indentSelection(unindent: boolean) {
  const el = codeEl.value;
  if (!el) return;
  const start = el.selectionStart;
  const end = el.selectionEnd;
  const { from, to } = lineRange(code.value, start, end);
  const lines = code.value.slice(from, to).split("\n");
  let shiftStart = 0;
  let shiftTotal = 0;

  const next = lines.map((line, index) => {
    if (unindent) {
      const leading = line.match(/^[ \t]*/)?.[0] ?? "";
      const removed = Math.min(leading.length, INDENT.length);
      if (removed > 0) {
        if (index === 0) shiftStart -= removed;
        shiftTotal -= removed;
        return line.slice(removed);
      }
      return line;
    }
    if (index === 0) shiftStart += INDENT.length;
    shiftTotal += INDENT.length;
    return INDENT + line;
  }).join("\n");

  const block = code.value.slice(from, to);
  if (next === block) return;
  code.value = code.value.slice(0, from) + next + code.value.slice(to);
  scheduleDraftSave();
  setSelection(Math.max(from, start + shiftStart), Math.max(from, end + shiftTotal));
}

/** 回车继承缩进；在 { ( [ 或 Python 冒号后自动多缩进一级。 */
function handleEnter() {
  const el = codeEl.value;
  if (!el) return;
  const start = el.selectionStart;
  const end = el.selectionEnd;
  if (start !== end) {
    replaceRange(start, end, "\n", 1);
    return;
  }

  const value = code.value;
  const lineStart = value.lastIndexOf("\n", start - 1) + 1;
  const line = value.slice(lineStart, start);
  const base = line.match(/^[ \t]*/)?.[0] ?? "";
  const trimmed = line.trimEnd();
  const opensBlock = /[{([]$/.test(trimmed) || (language.value === "PYTHON" && trimmed.endsWith(":"));
  const extra = opensBlock ? INDENT : "";
  const nextChar = value.charAt(start);
  const insert = "\n" + base + extra;

  if (extra && (nextChar === "}" || nextChar === ")" || nextChar === "]")) {
    replaceRange(start, start, insert + "\n" + base, insert.length);
    return;
  }
  replaceRange(start, start, insert, insert.length);
}

/** 输入括号/引号自动闭合；光标后已有同字符时直接跳过。 */
function handleAutoPair(event: KeyboardEvent) {
  const el = codeEl.value;
  if (!el) return false;
  const key = event.key;
  const start = el.selectionStart;
  const end = el.selectionEnd;

  if (CLOSERS.has(key) && start === end && code.value.charAt(start) === key) {
    event.preventDefault();
    setSelection(start + 1);
    return true;
  }
  if (!(key in PAIRS)) return false;

  event.preventDefault();
  const pair = PAIRS[key];
  if (start !== end) {
    const selected = code.value.slice(start, end);
    replaceRange(start, end, key + selected + pair, key.length + selected.length + pair.length);
    return true;
  }
  replaceRange(start, start, key + pair, 1);
  return true;
}

/** Ctrl/⌘ + / 切换行注释。 */
function toggleComment() {
  const el = codeEl.value;
  if (!el) return;
  const prefix = language.value === "PYTHON" ? "# " : "// ";
  const bare = prefix.trim();
  const { from, to } = lineRange(code.value, el.selectionStart, el.selectionEnd);
  const lines = code.value.slice(from, to).split("\n");
  const meaningful = lines.filter((line) => line.trim().length > 0);
  const allCommented = meaningful.length > 0
    && meaningful.every((line) => line.trimStart().startsWith(bare));

  const next = lines.map((line) => {
    if (!line.trim()) return line;
    const lead = line.match(/^[ \t]*/)?.[0] ?? "";
    const body = line.slice(lead.length);
    return allCommented ? lead + body.replace(/^(#|\/\/)\s?/, "") : lead + prefix + body;
  }).join("\n");

  code.value = code.value.slice(0, from) + next + code.value.slice(to);
  scheduleDraftSave();
  setSelection(from, from + next.length);
}

function onEditorKeydown(event: KeyboardEvent) {
  if (event.isComposing) return;
  const mod = event.ctrlKey || event.metaKey;
  if (mod && event.key === "Enter") {
    event.preventDefault();
    submitCode();
    return;
  }
  if (mod && event.key === "/") {
    event.preventDefault();
    toggleComment();
    return;
  }
  if (event.key === "Tab") {
    event.preventDefault();
    indentSelection(event.shiftKey);
    return;
  }
  if (event.key === "Enter") {
    event.preventDefault();
    handleEnter();
    return;
  }
  if (!mod && !event.altKey) {
    handleAutoPair(event);
  }
}

function updateCursor() {
  const el = codeEl.value;
  if (!el) return;
  const pos = el.selectionStart;
  const before = code.value.slice(0, pos);
  cursorLine.value = before.split("\n").length;
  cursorCol.value = pos - before.lastIndexOf("\n");
}

function handleInput() {
  syncGutter();
  updateCursor();
  scheduleDraftSave();
}

function switchLanguage(next: string) {
  saveDraft();
  language.value = next;
  const draft = readDraft();
  code.value = draft ?? problem.value?.templates?.[next] ?? "";
  submitError.value = "";
  confirmSubmit.value = false;
  syncGutter();
  updateCursor();
}

function resetCode() {
  clearDraft();
  applyCodeTemplate();
  submitError.value = "";
  syncGutter();
  updateCursor();
}

function selectTab(next: "statement" | "solutions" | "discussions" | "records") {
  if (isContestMode.value && !contestEnded.value
      && (next === "solutions" || next === "discussions")) {
    return;
  }
  tab.value = next;
  if (next === "records" && auth.isLoggedIn && !recordsLoaded.value) {
    loadRecords();
  }
}

async function loadRecords() {
  if (!problem.value || !auth.isLoggedIn) return;
  recordsLoading.value = true;
  try {
    records.value = await fetchMySubmissions(problem.value.problemNo, contestId.value);
    recordsLoaded.value = true;
  } catch {
    records.value = [];
  } finally {
    recordsLoading.value = false;
  }
}

function requireLogin() {
  router.push(loginLink.value);
}

/** 当前代码是否仍是该语言的初始模板（未做任何修改）。 */
function isTemplateCode() {
  const template = problem.value?.templates?.[language.value] ?? "";
  return code.value.trim() === template.trim();
}

function submitCode() {
  if (!problem.value || submitting.value) return;
  if (!auth.isLoggedIn) {
    requireLogin();
    return;
  }
  submitError.value = "";
  if (!code.value.trim()) {
    submitError.value = "代码为空，请先编写代码再提交";
    return;
  }
  if (isTemplateCode()) {
    codeEl.value?.blur();
    confirmSubmit.value = true;
    return;
  }
  doSubmit();
}

async function doSubmit() {
  if (!problem.value || submitting.value) return;
  confirmSubmit.value = false;
  submitting.value = true;
  try {
    const submission = await createSubmission({
      problemNo: problem.value.problemNo,
      language: language.value,
      sourceCode: code.value,
      contestId: contestId.value ?? undefined
    });
    markSubmitted();
    router.push(submissionLink(submission.id));
  } catch (ex) {
    submitError.value = ex instanceof ApiError ? ex.message : "提交失败，请检查后端服务";
  } finally {
    submitting.value = false;
  }
}

/** 提交结果链接；比赛模式下带上 contestId，返回时才能回到比赛。 */
function submissionLink(id: number) {
  return contestId.value ? `/submissions/${id}?contestId=${contestId.value}` : `/submissions/${id}`;
}

async function copyText(text: string) {
  try {
    await navigator.clipboard.writeText(text);
  } catch {
    /* ignore */
  }
}

/* ---------------- 运行自测 ---------------- */

function inputKeyOf() {
  return `algojudge:input:${problem.value?.problemNo ?? "unknown"}`;
}

function readRunInput(): string {
  try {
    return localStorage.getItem(inputKeyOf()) ?? "";
  } catch {
    return "";
  }
}

function persistRunInput() {
  if (!problem.value) return;
  try {
    localStorage.setItem(inputKeyOf(), runInput.value);
  } catch {
    /* ignore */
  }
}

function toggleConsole() {
  consoleOpen.value = !consoleOpen.value;
  if (consoleOpen.value && !runInput.value) {
    runInput.value = readRunInput();
  }
}

function runStatusText(status: string) {
  const map: Record<string, string> = {
    SUCCESS: "运行成功",
    COMPILE_ERROR: "编译失败",
    TIME_LIMIT_EXCEEDED: "超时",
    MEMORY_LIMIT_EXCEEDED: "内存超限",
    OUTPUT_LIMIT_EXCEEDED: "输出超限",
    RUNTIME_ERROR: "运行错误",
    SYSTEM_ERROR: "系统错误"
  };
  return map[status] || status;
}

async function runSelfTest() {
  if (!problem.value || running.value) return;
  if (!auth.isLoggedIn) {
    requireLogin();
    return;
  }
  running.value = true;
  runOutput.value = "运行中…";
  runMeta.value = "";
  try {
    const result = await runCode({
      problemNo: problem.value.problemNo,
      language: language.value,
      sourceCode: code.value,
      input: runInput.value
    });
    runMeta.value = [
      runStatusText(result.status),
      result.timeMs == null ? "" : `${result.timeMs} ms`,
      result.memoryKb == null ? "" : `${(result.memoryKb / 1024).toFixed(1)} MB`
    ].filter(Boolean).join(" · ");

    const parts: string[] = [];
    if (result.stdout) parts.push(result.stdout);
    if (result.stderr) parts.push(`[stderr]\n${result.stderr}`);
    if (result.status !== "SUCCESS") parts.push(result.message);
    if (!parts.length) {
      parts.push(result.status === "SUCCESS" ? "（程序没有输出）" : result.message);
    }
    runOutput.value = parts.join("\n\n");
  } catch (ex) {
    runOutput.value = ex instanceof ApiError ? ex.message : "自测失败，请检查后端服务";
  } finally {
    running.value = false;
  }
}

watch(runInput, () => persistRunInput());

async function load(problemNo: string) {
  loading.value = true;
  error.value = "";
  nav.value = null;
  tab.value = tabFromQuery();
  records.value = [];
  recordsLoaded.value = false;
  runInput.value = readRunInput();
  runOutput.value = "";
  runMeta.value = "";
  confirmSubmit.value = false;
  try {
    if (contestId.value) {
      await loadContest();
    } else {
      contest.value = null;
    }
    const data = await fetchProblem(problemNo, contestId.value ?? undefined);
    problem.value = data;
    const draft = readDraft();
    code.value = draft ?? data.templates?.[language.value] ?? "";
    updateCursor();
    if (!isContestMode.value) {
      fetchProblemNavigation(problemNo)
        .then((result) => {
          nav.value = result;
        })
        .catch(() => {
          nav.value = null;
        });
    }
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "题目加载失败";
  } finally {
    loading.value = false;
  }
}

function goProblem(problemNo: number | null | undefined) {
  if (!problemNo) return;
  if (hasUnsubmittedChanges()) {
    codeEl.value?.blur();
    pendingNav.value = problemNo;
    return;
  }
  navigateTo(problemNo);
}

function navigateTo(problemNo: number) {
  saveDraft();
  pendingNav.value = null;
  router.push({
    path: `/problems/${problemNo}`,
    query: contestId.value ? { contestId: String(contestId.value) } : {}
  });
}

/** 顶部返回：比赛环境固定回比赛详情；普通环境按来源返回，兜底回题库。 */
function goBack() {
  if (isContestMode.value && contestId.value) {
    router.push(`/contests/${contestId.value}`);
    return;
  }
  const state = window.history.state as { back?: string | null } | null;
  if (state?.back) {
    router.back();
    return;
  }
  router.push("/problems");
}

function confirmNavigate() {
  if (pendingNav.value) navigateTo(pendingNav.value);
}

function cancelNavigate() {
  pendingNav.value = null;
}

/** 方向键切题；焦点在编辑器/输入框内时不拦截，避免影响光标移动。 */
function onGlobalKeydown(event: KeyboardEvent) {
  if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.key === "Escape") {
    if (pendingNav.value) {
      event.preventDefault();
      cancelNavigate();
    } else if (confirmSubmit.value) {
      event.preventDefault();
      confirmSubmit.value = false;
    }
    return;
  }
  if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
  const target = event.target as HTMLElement | null;
  if (target?.closest("input, textarea, select, [contenteditable='true']")) return;
  if (pendingNav.value || confirmSubmit.value) return;

  event.preventDefault();
  if (event.key === "ArrowLeft") {
    goProblem(effectiveNav.value?.prevNo);
  } else {
    goProblem(effectiveNav.value?.nextNo);
  }
}

watch(code, () => scheduleDraftSave());

/* 题面 / 编辑器拖拽 */
let dragging = false;

function applySplit(clientX: number) {
  if (!rootEl.value || !bodyEl.value) return;
  const rect = bodyEl.value.getBoundingClientRect();
  if (!rect.width) return;
  let pct = ((clientX - rect.left) / rect.width) * 100;
  pct = Math.max(30, Math.min(70, pct));
  rootEl.value.style.setProperty("--pd-left", pct + "%");
}

function startDrag(event: PointerEvent) {
  dragging = true;
  (event.currentTarget as HTMLElement).setPointerCapture(event.pointerId);
  document.body.classList.add("pd-dragging");
  applySplit(event.clientX);
  event.preventDefault();
}

function moveDrag(event: PointerEvent) {
  if (dragging) applySplit(event.clientX);
}

function stopDrag() {
  dragging = false;
  document.body.classList.remove("pd-dragging");
}

function splitterKey(event: KeyboardEvent) {
  if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
  if (!rootEl.value) return;
  const current = parseFloat(getComputedStyle(rootEl.value).getPropertyValue("--pd-left")) || 46;
  const next = event.key === "ArrowLeft" ? current - 2 : current + 2;
  rootEl.value.style.setProperty("--pd-left", Math.max(30, Math.min(70, next)) + "%");
  event.preventDefault();
}

onMounted(() => {
  load(String(route.params.problemNo));
  window.addEventListener("pointermove", moveDrag);
  window.addEventListener("pointerup", stopDrag);
  window.addEventListener("keydown", onGlobalKeydown);
  contestTicker = window.setInterval(() => {
    nowMs.value = Date.now();
  }, 1000);
});

onUnmounted(() => {
  window.removeEventListener("pointermove", moveDrag);
  window.removeEventListener("pointerup", stopDrag);
  window.removeEventListener("keydown", onGlobalKeydown);
  document.body.classList.remove("pd-dragging");
  if (draftTimer) window.clearTimeout(draftTimer);
  if (contestTicker) window.clearInterval(contestTicker);
  saveDraft();
});

watch(
  () => route.params.problemNo,
  (value) => {
    if (value) load(String(value));
  }
);

async function loadFavoriteStatus() {
  if (!auth.isLoggedIn || !problem.value) {
    favorited.value = false;
    return;
  }
  try {
    favorited.value = (await fetchFavoriteStatus(problem.value.problemNo)).favorited;
  } catch {
    /* 未登录或接口异常时忽略 */
  }
}
async function toggleFav() {
  if (!auth.isLoggedIn) {
    router.push(loginLink.value);
    return;
  }
  if (!problem.value) return;
  try {
    favorited.value = (await toggleFavorite(problem.value.problemNo)).favorited;
  } catch {
    /* 忽略 */
  }
}
watch(() => problem.value?.problemNo, () => loadFavoriteStatus());
</script>

<template>
  <div ref="rootEl" class="pd-root">
    <header v-if="isContestMode" class="pdc-head">
      <div class="pdc-left">
        <router-link class="pdc-back" :to="`/contests/${contestId}`">← 返回比赛</router-link>
        <span v-if="contestCurrent" class="pdc-label">{{ contestCurrent.label }}</span>
        <div class="pdc-title-wrap">
          <div class="pdc-title">{{ contest?.title || "比赛加载中…" }}</div>
          <div class="pdc-sub">
            <span class="pdc-badge" :class="`st-${(contestStatus || 'upcoming').toLowerCase()}`">{{ contestStatusText }}</span>
            <span v-if="contestCountdown" class="pdc-clock">{{ contestCountdown }}</span>
            <span v-if="problem" class="pdc-meta">时限 {{ problem.timeLimitMs }} ms · 内存 {{ problem.memoryLimitMb }} MB</span>
          </div>
        </div>
      </div>

      <nav class="pdc-problems" aria-label="比赛题目">
        <button
          v-for="item in contest?.problems || []"
          :key="item.label"
          class="pdc-prob"
          :class="{ active: problem && item.problemNo === problem.problemNo }"
          type="button"
          :title="item.title || ''"
          @click="goProblem(item.problemNo)"
        >
          {{ item.label }}
        </button>
      </nav>

      <div class="pdc-right">
        <router-link class="pd-link" :to="`/contests/${contestId}`">赛题与榜单</router-link>
        <router-link v-if="!auth.isLoggedIn" class="pd-link" :to="loginLink">登录</router-link>
        <router-link v-else class="pd-user" to="/profile" :title="auth.displayName">{{ auth.initial }}</router-link>
      </div>
    </header>

    <header v-else class="pd-head">
      <div class="pd-head-l">
        <button class="pd-back" type="button" title="返回" @click="goBack">←</button>
        <router-link class="pd-brand" to="/"><span class="pd-logo">A</span>AlgoJudge</router-link>
        <span class="pd-head-div"></span>
        <span class="pd-no">#{{ problem?.problemNo || "—" }}</span>
        <span class="pd-title">{{ problem?.title || "题目加载中…" }}</span>
        <span v-if="problem" class="badge" :class="difficultyClass(problem.difficulty)">
          {{ difficultyLabel(problem.difficulty) }}
        </span>
        <button v-if="auth.isLoggedIn && problem" type="button" @click="toggleFav" :title="favorited ? '取消收藏' : '收藏题目'" style="margin-left:10px;padding:2px 12px;border-radius:999px;border:1px solid #d0d5dd;background:#fff;cursor:pointer;font-size:12px;font-weight:600" :style="favorited ? { color:'#d97706', borderColor:'#fbbf24', background:'#fffbeb' } : { color:'#667085' }">{{ favorited ? "★ 已收藏" : "☆ 收藏" }}</button>
      </div>
      <div class="pd-head-r">
        <router-link v-if="contestId" class="pd-link" :to="`/contests/${contestId}`">返回比赛</router-link>
        <div class="pd-nav">
          <button
            class="pd-nav-btn"
            type="button"
            :disabled="!effectiveNav?.prevNo"
            :title="effectiveNav?.prevTitle ? `上一题：${effectiveNav.prevTitle}` : '已经是第一题'"
            @click="goProblem(effectiveNav?.prevNo)"
          >上一题</button>
          <button
            class="pd-nav-btn"
            type="button"
            :disabled="!effectiveNav?.nextNo"
            :title="effectiveNav?.nextTitle ? `下一题：${effectiveNav.nextTitle}` : '已经是最后一题'"
            @click="goProblem(effectiveNav?.nextNo)"
          >下一题</button>
        </div>
        <span v-if="problem" class="pd-limit">时限 <b>{{ problem.timeLimitMs }}</b> ms</span>
        <span v-if="problem" class="pd-limit">内存 <b>{{ problem.memoryLimitMb }}</b> MB</span>
        <button class="pd-link pd-link-btn" type="button" @click="selectTab('records')">做题记录</button>
        <router-link v-if="!auth.isLoggedIn" class="pd-link" :to="loginLink">登录</router-link>
        <router-link v-else class="pd-user" to="/profile" :title="auth.displayName">{{ auth.initial }}</router-link>
      </div>
    </header>

    <div ref="bodyEl" class="pd-body">
      <section class="pd-statement">
        <div class="pd-side-tabs">
          <button class="pd-side-tab" :class="{ active: tab === 'statement' }" type="button" @click="selectTab('statement')">题面</button>
          <button
            v-if="!isContestMode || contestEnded"
            class="pd-side-tab"
            :class="{ active: tab === 'solutions' }"
            type="button"
            @click="selectTab('solutions')"
          >题解</button>
          <button
            v-if="!isContestMode || contestEnded"
            class="pd-side-tab"
            :class="{ active: tab === 'discussions' }"
            type="button"
            @click="selectTab('discussions')"
          >讨论</button>
          <button class="pd-side-tab" :class="{ active: tab === 'records' }" type="button" @click="selectTab('records')">
            {{ isContestMode ? "我的提交" : "做题记录" }}<span v-if="records.length" class="pd-tab-count">{{ records.length }}</span>
          </button>
        </div>

        <div v-if="isContestMode && !contestEnded" class="pd-contest-hint">
          比赛进行中，题解与讨论将在比赛结束后开放。
        </div>

        <div class="pd-statement-inner">
          <div v-if="loading" class="pd-tab-placeholder">
            <h3>题目加载中…</h3>
          </div>
          <div v-else-if="error" class="pd-tab-placeholder">
            <h3>{{ error }}</h3>
            <router-link v-if="isContestMode" class="btn btn-ghost btn-sm mt-12" :to="`/contests/${contestId}`">返回比赛</router-link>
            <router-link v-else class="btn btn-ghost btn-sm mt-12" to="/problems">返回题库</router-link>
          </div>

          <template v-else-if="problem">
            <template v-if="tab === 'statement'">
              <div class="pd-meta">
                <span>来源 {{ problem.source || "AlgoJudge" }}</span>
                <span v-for="tag in problem.tags" :key="tag" class="tag-mini">{{ tag }}</span>
                <span v-if="problem.expectedComplexity">期望复杂度 {{ problem.expectedComplexity }}</span>
              </div>

              <div class="pd-sec" style="margin-top: 0">
                <h3>问题描述</h3>
                <div class="pd-md pd-problem-raw">{{ problem.description }}</div>
              </div>
              <div v-if="problem.inputFormat" class="pd-sec">
                <h3>输入格式</h3>
                <div class="pd-text">{{ problem.inputFormat }}</div>
              </div>
              <div v-if="problem.outputFormat" class="pd-sec">
                <h3>输出格式</h3>
                <div class="pd-text">{{ problem.outputFormat }}</div>
              </div>
              <div v-if="problem.constraints" class="pd-sec">
                <h3>数据范围</h3>
                <div class="pd-constraints">{{ problem.constraints }}</div>
              </div>
              <div v-if="problem.samples.length" class="pd-sec">
                <h3>样例</h3>
                <div v-for="(sample, index) in problem.samples" :key="index" class="sample-card">
                  <div class="sample-hd">
                    <span>样例 {{ index + 1 }}</span>
                    <button class="copy-btn" type="button" @click="copyText(sample.input)">复制输入</button>
                  </div>
                  <div class="sample-io">
                    <div><div class="io-label">输入</div><pre>{{ sample.input }}</pre></div>
                    <div><div class="io-label">输出</div><pre>{{ sample.output }}</pre></div>
                  </div>
                  <div v-if="sample.explanation" class="sample-note">{{ sample.explanation }}</div>
                </div>
              </div>
              <div v-if="problem.sourceUrl || problem.license" class="pd-source">
                <span v-if="problem.sourceUrl">来源：{{ problem.sourceUrl }}</span>
                <span v-if="problem.license">许可证：{{ problem.license }}</span>
              </div>
            </template>

            <ProblemPostsPanel
              v-else-if="tab === 'solutions'"
              :problem-no="problem.problemNo"
              :problem-title="problem.title"
              :focus-post-id="focusPostId"
              type="SOLUTION"
            />

            <ProblemPostsPanel
              v-else-if="tab === 'discussions'"
              :problem-no="problem.problemNo"
              :problem-title="problem.title"
              :focus-post-id="focusPostId"
              type="DISCUSSION"
            />

            <div v-else class="pd-records">
              <div class="pd-records-head">
                <h3>{{ isContestMode ? "我的提交" : "做题记录" }}</h3>
                <button v-if="auth.isLoggedIn" class="btn btn-sm btn-ghost" type="button" @click="loadRecords">刷新</button>
              </div>
              <div v-if="!auth.isLoggedIn" class="pd-tab-placeholder">
                <p>登录后可以查看这道题的提交记录。</p>
                <router-link class="btn btn-primary btn-sm mt-12" :to="loginLink">登录</router-link>
              </div>
              <div v-else-if="recordsLoading" class="pd-tab-placeholder"><p>加载中…</p></div>
              <div v-else-if="!records.length" class="pd-tab-placeholder"><p>还没有提交记录。</p></div>
              <div v-else class="pd-record-list">
                <router-link v-for="item in records" :key="item.id" class="pd-record-row" :to="submissionLink(item.id)">
                  <span class="badge" :class="statusLabel(item.status).cls">{{ statusLabel(item.status).text }}</span>
                  <span class="pd-record-lang">{{ languageLabels[item.language] || item.language }}</span>
                  <span class="pd-record-meta">{{ fmtTime(item.timeUsedMs) }}</span>
                  <span class="pd-record-meta">{{ fmtMemory(item.memoryUsedKb) }}</span>
                  <span class="pd-record-date">{{ fmtDate(item.createdAt) }}</span>
                </router-link>
              </div>
            </div>
          </template>
        </div>
      </section>

      <div
        class="pd-splitter"
        role="separator"
        aria-orientation="vertical"
        tabindex="0"
        title="拖动调整题面宽度"
        @pointerdown="startDrag"
        @keydown="splitterKey"
      ></div>

      <section class="pd-work">
        <div class="pd-editor-bar">
          <span class="pd-file"><i></i><span>{{ currentFileName }}</span></span>
          <div class="pd-editor-tools">
            <select class="pd-select" :value="language" @change="switchLanguage(($event.target as HTMLSelectElement).value)">
              <option v-for="item in languageOptions" :key="item" :value="item">
                {{ languageLabels[item] }}
              </option>
            </select>
            <button class="pd-mini" type="button" @click="toggleConsole">{{ consoleOpen ? "收起自测" : "自测" }}</button>
            <button class="pd-mini" type="button" @click="resetCode">重置</button>
          </div>
        </div>

        <div class="pd-editor">
          <div ref="gutterEl" class="pd-gutter">{{ lineNumbers }}</div>
          <div class="pd-code-area">
            <pre ref="highlightEl" class="pd-highlight" aria-hidden="true"><code v-html="highlighted"></code></pre>
            <textarea
              ref="codeEl"
              v-model="code"
              class="pd-code"
              spellcheck="false"
              autocomplete="off"
              wrap="off"
              :disabled="!auth.isLoggedIn"
              @input="handleInput"
              @keydown="onEditorKeydown"
              @keyup="updateCursor"
              @click="updateCursor"
              @scroll="syncGutter"
            ></textarea>
          </div>
          <div v-if="!auth.isLoggedIn" class="pd-login-mask">
            <p>登录后可以编写并提交代码</p>
            <button class="pd-btn pd-btn-primary" type="button" @click="requireLogin">登录 / 注册</button>
          </div>
        </div>

        <div class="pd-console" :class="{ open: consoleOpen }">
          <div class="pd-console-hd">
            <span>自测运行 <em class="pd-console-hint">用你填写的输入跑一次，不参与判题</em></span>
            <div class="pd-console-tools">
              <span v-if="runMeta" class="pd-console-meta">{{ runMeta }}</span>
              <button class="pd-mini" type="button" :disabled="running" @click="runSelfTest">
                {{ running ? "运行中…" : "运行" }}
              </button>
              <button class="pd-mini" type="button" @click="consoleOpen = false">收起</button>
            </div>
          </div>
          <div class="pd-console-bd">
            <div class="pd-console-grid">
              <textarea
                v-model="runInput"
                class="pd-run-input"
                spellcheck="false"
                placeholder="自定义输入（stdin），例如：1 2"
              ></textarea>
              <pre class="pd-run-output">{{ runOutput || "点击「运行」查看你程序的输出" }}</pre>
            </div>
          </div>
        </div>

        <p v-if="submitError" class="pd-submit-error">{{ submitError }}</p>

        <div class="pd-status">
          <span>行 {{ cursorLine }}，列 {{ cursorCol }}</span>
          <span>缩进 4 空格</span>
          <span>{{ currentLanguageLabel }}</span>
          <span class="pd-status-hint">Tab 缩进 · Shift+Tab 反缩进 · Ctrl+/ 注释 · Ctrl+Enter 提交</span>
        </div>

        <div class="pd-actions">
          <span class="pd-draft">
            {{ auth.isLoggedIn
              ? `当前判题语言：${currentLanguageLabel} · 将执行全部测试点${contestId ? " · 本次提交计入比赛榜单" : ""}`
              : "登录后可以编写并提交代码" }}
          </span>
          <div class="pd-actions-r">
            <button class="pd-btn" type="button" @click="resetCode">重置</button>
            <button v-if="!auth.isLoggedIn" class="pd-btn pd-btn-primary" type="button" @click="requireLogin">登录后提交</button>
            <button v-else class="pd-btn pd-btn-primary" type="button" :disabled="submitting" @click="submitCode">
              {{ submitting ? "提交中…" : "提交" }}
            </button>
          </div>
        </div>
      </section>
    </div>

    <div v-if="pendingNav" class="pd-modal-mask" @click.self="cancelNavigate">
      <div class="pd-modal" role="dialog" aria-modal="true" aria-labelledby="pd-leave-title">
        <h3 id="pd-leave-title">代码还没有提交</h3>
        <p>
          当前代码与上次提交（或初始模板）不一致。切换到第 {{ pendingNav }} 题会保留草稿，
          但未提交的修改不会计入提交记录。
        </p>
        <div class="pd-modal-actions">
          <button class="btn btn-ghost btn-sm" type="button" @click="cancelNavigate">继续编辑</button>
          <button class="btn btn-primary btn-sm" type="button" @click="confirmNavigate">仍然切换</button>
        </div>
      </div>
    </div>
    <div v-if="confirmSubmit" class="pd-modal-mask" @click.self="confirmSubmit = false">
      <div class="pd-modal" role="dialog" aria-modal="true" aria-labelledby="pd-template-title">
        <h3 id="pd-template-title">代码还是初始模板</h3>
        <p>
          当前代码与 {{ currentLanguageLabel }} 模板完全一致，提交后大概率不会通过。
          确定要直接提交吗？
        </p>
        <div class="pd-modal-actions">
          <button class="btn btn-ghost btn-sm" type="button" @click="confirmSubmit = false">继续编写</button>
          <button class="btn btn-primary btn-sm" type="button" :disabled="submitting" @click="doSubmit">
            {{ submitting ? "提交中…" : "仍然提交" }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>
