<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { createUserContest, fetchContests } from "../api/contests";
import type { ContestScope, ContestStatus, ContestSummary } from "../api/contests";
import { fetchProblems } from "../api/problems";
import type { ProblemSummary } from "../api/types";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const auth = useAuthStore();

const scope = ref<ContestScope>("all");
const items = ref<ContestSummary[]>([]);
const total = ref(0);
const page = ref(1);
const size = 12;
const loading = ref(false);
const error = ref("");
const now = ref(Date.now());
let timer: number | undefined;

const createOpen = ref(false);
const createForm = ref({ title: "", description: "", startAt: "", endAt: "" });
const problemKeyword = ref("");
const problemList = ref<ProblemSummary[]>([]);
const selectedProblems = ref<number[]>([]);
const problemsLoading = ref(false);
const creating = ref(false);
const createError = ref("");

const durationText = computed(() => {
  const start = new Date(createForm.value.startAt).getTime();
  const end = new Date(createForm.value.endAt).getTime();
  if (!Number.isFinite(start) || !Number.isFinite(end) || end <= start) return "";
  const minutes = Math.round((end - start) / 60000);
  const hours = Math.floor(minutes / 60);
  const rest = minutes % 60;
  if (!hours) return `${rest} 分钟`;
  return `共 ${hours} 小时${rest ? ` ${rest} 分钟` : ""}`;
});

const tabs: { value: ContestScope; label: string }[] = [
  { value: "all", label: "全部" },
  { value: "running", label: "进行中" },
  { value: "upcoming", label: "即将开始" },
  { value: "ended", label: "已结束" }
];

const statusMeta: Record<ContestStatus, { text: string; cls: string }> = {
  DRAFT: { text: "草稿", cls: "cs-draft" },
  UPCOMING: { text: "即将开始", cls: "cs-upcoming" },
  RUNNING: { text: "进行中", cls: "cs-running" },
  ENDED: { text: "已结束", cls: "cs-ended" }
};

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size)));

function pad(value: number) {
  return String(value).padStart(2, "0");
}

function fmtDuration(ms: number) {
  const totalSeconds = Math.max(0, Math.floor(ms / 1000));
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const seconds = totalSeconds % 60;
  return `${pad(hours)}:${pad(minutes)}:${pad(seconds)}`;
}

function fmtTime(value: string) {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toLocaleString("zh-CN", {
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false
  });
}

function timeRange(contest: ContestSummary) {
  return `${fmtTime(contest.startAt)} — ${fmtTime(contest.endAt)}`;
}

function countdown(contest: ContestSummary) {
  const start = new Date(contest.startAt).getTime();
  const end = new Date(contest.endAt).getTime();
  if (contest.status === "UPCOMING") return `距开始 ${fmtDuration(start - now.value)}`;
  if (contest.status === "RUNNING") return `距结束 ${fmtDuration(end - now.value)}`;
  return "";
}

function difficultyLabel(value: string) {
  if (value === "EASY") return "简单";
  if (value === "MEDIUM") return "中等";
  return "困难";
}

function toLocalInput(date: Date) {
  const pad = (value: number) => String(value).padStart(2, "0");
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
    + `T${pad(date.getHours())}:${pad(date.getMinutes())}`;
}

function closeCreate() {
  createOpen.value = false;
  createError.value = "";
}

function openCreate() {
  if (!auth.isLoggedIn) {
    router.push({ path: "/login", query: { redirect: "/contests" } });
    return;
  }
  createOpen.value = true;
  createError.value = "";
  if (!createForm.value.startAt) {
    const start = new Date(Date.now() + 3600 * 1000);
    createForm.value.startAt = toLocalInput(start);
    createForm.value.endAt = toLocalInput(new Date(start.getTime() + 2 * 3600 * 1000));
  }
  if (!problemList.value.length) {
    loadProblemOptions();
  }
}

async function loadProblemOptions() {
  problemsLoading.value = true;
  createError.value = "";
  try {
    const data = await fetchProblems({ page: 1, size: 200, keyword: problemKeyword.value });
    problemList.value = data.items;
  } catch (ex) {
    createError.value = ex instanceof ApiError ? ex.message : "题库加载失败";
  } finally {
    problemsLoading.value = false;
  }
}

function toggleProblem(problemNo: number) {
  const index = selectedProblems.value.indexOf(problemNo);
  if (index >= 0) {
    selectedProblems.value.splice(index, 1);
  } else {
    selectedProblems.value.push(problemNo);
  }
}

async function submitCreate() {
  if (creating.value) return;
  if (!createForm.value.title.trim()) {
    createError.value = "请填写比赛标题";
    return;
  }
  if (!createForm.value.startAt || !createForm.value.endAt) {
    createError.value = "请填写开始与结束时间";
    return;
  }
  if (!selectedProblems.value.length) {
    createError.value = "请至少选择一道题目";
    return;
  }
  creating.value = true;
  createError.value = "";
  try {
    const detail = await createUserContest({
      title: createForm.value.title.trim(),
      description: createForm.value.description.trim() || null,
      startAt: `${createForm.value.startAt}:00`,
      endAt: `${createForm.value.endAt}:00`,
      problemNos: selectedProblems.value
    });
    createOpen.value = false;
    createForm.value = { title: "", description: "", startAt: "", endAt: "" };
    selectedProblems.value = [];
    problemKeyword.value = "";
    router.push(`/contests/${detail.id}`);
  } catch (ex) {
    createError.value = ex instanceof ApiError ? ex.message : "创建比赛失败";
  } finally {
    creating.value = false;
  }
}

function openContest(contest: ContestSummary) {
  router.push(`/contests/${contest.id}`);
}

async function load(target = page.value) {
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchContests(scope.value, target, size);
    items.value = data.items;
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "比赛列表加载失败，请检查后端";
  } finally {
    loading.value = false;
  }
}

function switchScope(next: ContestScope) {
  if (scope.value === next) return;
  scope.value = next;
  load(1);
}

function go(target: number) {
  if (target < 1 || target > totalPages.value || target === page.value) return;
  load(target);
}

onMounted(() => {
  load(1);
  timer = window.setInterval(() => {
    now.value = Date.now();
  }, 1000);
});

onUnmounted(() => {
  if (timer) window.clearInterval(timer);
});
</script>

<template>
  <AppLayout>
    <main class="container list-page">
      <div class="list-head">
        <div>
          <h1>比赛</h1>
          <p>所有登录用户都可以从题库选题创建比赛，报名后即可在比赛中提交题目。</p>
        </div>
        <div class="head-actions">
          <button v-if="auth.isLoggedIn" class="btn btn-primary btn-sm" type="button" @click="openCreate">
            创建比赛
          </button>
          <router-link v-if="auth.user?.role === 'ADMIN'" class="btn btn-ghost btn-sm" to="/admin/contests">
            比赛管理
          </router-link>
        </div>
      </div>

      <div class="chip-row mb-16">
        <button
          v-for="tab in tabs"
          :key="tab.value"
          class="chip"
          :class="{ active: scope === tab.value }"
          type="button"
          @click="switchScope(tab.value)"
        >
          {{ tab.label }}
        </button>
      </div>

      <div v-if="error" class="form-error">{{ error }}</div>

      <div v-if="loading" class="empty"><p>加载中…</p></div>
      <div v-else-if="!items.length" class="empty">
        <p>当前没有{{ scope === "all" ? "" : tabs.find((tab) => tab.value === scope)?.label }}的比赛</p>
        <button v-if="auth.isLoggedIn" class="btn btn-primary btn-sm" type="button" @click="openCreate">
          创建第一场比赛
        </button>
        <router-link v-else class="btn btn-primary btn-sm" :to="{ path: '/login', query: { redirect: '/contests' } }">
          登录后创建比赛
        </router-link>
      </div>

      <div v-else class="contest-grid">
        <article
          v-for="contest in items"
          :key="contest.id"
          class="contest-card card hover"
          @click="openContest(contest)"
        >
          <div class="contest-card-top">
            <span class="contest-status" :class="statusMeta[contest.status].cls">
              {{ statusMeta[contest.status].text }}
            </span>
            <span class="contest-rule">{{ contest.ruleType }} 罚时制</span>
          </div>
          <h2 class="contest-title">{{ contest.title }}</h2>
          <div class="contest-meta">
            <span>{{ timeRange(contest) }}</span>
            <span>{{ contest.problemCount }} 题 · {{ contest.registeredCount }} 人报名</span>
          </div>
          <div class="contest-card-foot">
            <span v-if="countdown(contest)" class="contest-countdown">{{ countdown(contest) }}</span>
            <span v-else class="text-muted text-xs">比赛已结束</span>
            <span class="contest-enter">查看详情 →</span>
          </div>
        </article>
      </div>

      <div v-if="items.length" class="list-foot">
        <span>共 {{ total }} 场比赛</span>
        <span class="list-pager">
          <button class="page-btn" type="button" :disabled="page <= 1" @click="go(page - 1)">上一页</button>
          <b>{{ page }} / {{ totalPages }}</b>
          <button class="page-btn" type="button" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
        </span>
      </div>

      <div v-if="createOpen" class="ct-mask" @click.self="closeCreate">
        <div class="ct-modal" role="dialog" aria-modal="true" aria-labelledby="ct-create-title">
          <header class="ct-head">
            <div class="ct-head-icon" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
                <path d="M6 3v3a4 4 0 0 0 4 4h4a4 4 0 0 0 4-4V3" />
                <path d="M18 5h2a2 2 0 0 1 0 4h-1" />
                <path d="M6 5H4a2 2 0 0 0 0 4h1" />
                <path d="M12 10v6" />
                <path d="M8 21h8" />
                <path d="M10 16h4l1 5H9l1-5Z" />
              </svg>
            </div>
            <div class="ct-head-text">
              <h2 id="ct-create-title">创建比赛</h2>
              <p>从题库挑选题目，设置赛程后立即发布给所有用户</p>
            </div>
            <button class="ct-close" type="button" aria-label="关闭" @click="closeCreate">×</button>
          </header>

          <div class="ct-body">
            <div class="ct-col">
              <section class="ct-section">
                <div class="ct-section-title">基本信息</div>
                <label class="ct-field">
                  <span class="ct-label">比赛标题 <i>*</i></span>
                  <input
                    v-model="createForm.title"
                    class="ct-input"
                    maxlength="120"
                    placeholder="例如：周末算法挑战赛"
                  />
                </label>
                <label class="ct-field">
                  <div class="ct-label-row">
                    <span class="ct-label">比赛说明 <em>选填</em></span>
                    <span class="ct-counter">{{ createForm.description.length }}/5000</span>
                  </div>
                  <textarea
                    v-model="createForm.description"
                    class="ct-input ct-textarea"
                    rows="3"
                    maxlength="5000"
                    placeholder="赛制说明、注意事项等"
                  ></textarea>
                </label>
              </section>

              <section class="ct-section">
                <div class="ct-section-title">赛程时间</div>
                <label class="ct-field">
                  <span class="ct-label">开始时间 <i>*</i></span>
                  <input v-model="createForm.startAt" class="ct-input" type="datetime-local" />
                </label>
                <label class="ct-field">
                  <span class="ct-label">结束时间 <i>*</i></span>
                  <input v-model="createForm.endAt" class="ct-input" type="datetime-local" />
                </label>
                <div v-if="durationText" class="ct-duration">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <circle cx="12" cy="12" r="9" />
                    <path d="M12 7v5l3 2" />
                  </svg>
                  {{ durationText }}
                </div>
              </section>
            </div>

            <section class="ct-col ct-col-problems">
              <div class="ct-section-title">
                选择题目
                <span class="ct-count" :class="{ active: selectedProblems.length }">{{ selectedProblems.length }}</span>
              </div>
              <div class="ct-search">
                <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <circle cx="11" cy="11" r="7" />
                  <path d="m20 20-3.5-3.5" />
                </svg>
                <input
                  v-model="problemKeyword"
                  maxlength="40"
                  placeholder="搜索题号或标题"
                  @keyup.enter="loadProblemOptions"
                />
                <button type="button" :disabled="problemsLoading" @click="loadProblemOptions">
                  {{ problemsLoading ? "搜索中…" : "搜索" }}
                </button>
              </div>

              <div v-if="selectedProblems.length" class="ct-chips">
                <button
                  v-for="no in selectedProblems"
                  :key="no"
                  class="ct-chip"
                  type="button"
                  :title="`移除 #${no}`"
                  @click="toggleProblem(no)"
                >
                  #{{ no }}<span aria-hidden="true">×</span>
                </button>
              </div>

              <div class="ct-problem-list">
                <label
                  v-for="item in problemList"
                  :key="item.problemNo"
                  class="ct-problem"
                  :class="{ on: selectedProblems.includes(item.problemNo) }"
                >
                  <input
                    class="ct-native"
                    type="checkbox"
                    :checked="selectedProblems.includes(item.problemNo)"
                    @change="toggleProblem(item.problemNo)"
                  />
                  <span class="ct-check" :class="{ on: selectedProblems.includes(item.problemNo) }">
                    <svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                      <path d="M2.5 6.5 5 9l4.5-5.5" />
                    </svg>
                  </span>
                  <span class="ct-no">#{{ item.problemNo }}</span>
                  <span class="ct-ptitle">{{ item.title }}</span>
                  <span class="ct-diff" :class="item.difficulty">{{ difficultyLabel(item.difficulty) }}</span>
                </label>
                <div v-if="problemsLoading" class="ct-empty">题库加载中…</div>
                <div v-else-if="!problemList.length" class="ct-empty">没有找到题目，换个关键词试试</div>
              </div>
            </section>

            <div v-if="createError" class="ct-error">
              <span>!</span>{{ createError }}
            </div>
          </div>

          <footer class="ct-foot">
            <div class="ct-foot-summary">
              <span class="ct-sum-item"><b>{{ selectedProblems.length }}</b> 道题</span>
              <span class="ct-sum-sep"></span>
              <span class="ct-sum-item">{{ durationText || "时间待设置" }}</span>
            </div>
            <div class="ct-foot-actions">
              <button class="ct-btn ghost" type="button" @click="closeCreate">取消</button>
              <button class="ct-btn primary" type="button" :disabled="creating" @click="submitCreate">
                {{ creating ? "创建中…" : "创建并发布" }}
              </button>
            </div>
          </footer>
        </div>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.contest-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 16px;
}
.contest-card {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  cursor: pointer;
}
.contest-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.contest-status {
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
}
.cs-running { color: #067647; background: #ecfdf3; border: 1px solid #abefc6; }
.cs-upcoming { color: #b54708; background: #fffaeb; border: 1px solid #fedf89; }
.cs-ended { color: #475467; background: #f2f4f7; border: 1px solid #eaecf0; }
.cs-draft { color: #6941c6; background: #f4f3ff; border: 1px solid #d9d6fe; }
.contest-rule {
  font-size: 12px;
  color: #98a2b3;
}
.contest-title {
  font-size: 17px;
  font-weight: 700;
  color: #101828;
  line-height: 1.4;
}
.contest-meta {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12.5px;
  color: #667085;
}
.contest-card-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-top: 4px;
  padding-top: 12px;
  border-top: 1px solid #f2f4f7;
}
.contest-countdown {
  font-size: 13px;
  font-weight: 700;
  color: #2563eb;
  font-variant-numeric: tabular-nums;
}
.contest-enter {
  font-size: 12.5px;
  color: #2563eb;
  font-weight: 600;
}

.head-actions { display: flex; align-items: center; gap: 8px; }

.ct-mask {
  position: fixed;
  inset: 0;
  z-index: 200;
  display: grid;
  place-items: center;
  padding: 24px;
  background: rgba(16, 24, 40, .52);
  backdrop-filter: blur(4px);
  animation: ctFade .16s ease-out;
}
.ct-modal {
  width: min(880px, 100%);
  max-height: 90vh;
  display: flex;
  flex-direction: column;
  background: #fff;
  border-radius: 18px;
  overflow: hidden;
  box-shadow: 0 32px 80px rgba(16, 24, 40, .3);
  animation: ctIn .22s cubic-bezier(.22, .8, .36, 1);
}
.ct-head {
  position: relative;
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 22px 24px;
  overflow: hidden;
  color: #fff;
  background: linear-gradient(120deg, #1d4ed8 0%, #2563eb 46%, #3b82f6 100%);
}
.ct-head::after {
  content: "";
  position: absolute;
  right: -46px;
  top: -70px;
  width: 190px;
  height: 190px;
  border-radius: 50%;
  background: rgba(255, 255, 255, .08);
}
.ct-head::before {
  content: "";
  position: absolute;
  right: 96px;
  bottom: -60px;
  width: 110px;
  height: 110px;
  border-radius: 50%;
  background: rgba(255, 255, 255, .06);
}
.ct-head > * { position: relative; z-index: 1; }
.ct-head-icon {
  flex: none;
  width: 46px;
  height: 46px;
  border-radius: 14px;
  display: grid;
  place-items: center;
  color: #fff;
  background: rgba(255, 255, 255, .16);
  border: 1px solid rgba(255, 255, 255, .28);
  backdrop-filter: blur(4px);
}
.ct-head-icon svg { width: 23px; height: 23px; }
.ct-head-text { flex: 1; min-width: 0; }
.ct-head-text h2 { margin: 0; font-size: 19px; font-weight: 700; letter-spacing: -.01em; }
.ct-head-text p { margin: 3px 0 0; font-size: 12.5px; color: rgba(255, 255, 255, .78); }
.ct-close {
  flex: none;
  width: 32px;
  height: 32px;
  border: none;
  border-radius: 9px;
  background: rgba(255, 255, 255, .16);
  color: #fff;
  font-size: 20px;
  line-height: 1;
  cursor: pointer;
  transition: .15s;
}
.ct-close:hover { background: rgba(255, 255, 255, .28); }

.ct-body {
  padding: 22px 24px 24px;
  overflow-y: auto;
  display: grid;
  grid-template-columns: 320px minmax(0, 1fr);
  gap: 24px;
  align-items: start;
}
.ct-col { display: flex; flex-direction: column; gap: 20px; }
.ct-col-problems {
  gap: 10px;
  padding-left: 24px;
  border-left: 1px solid #eaecf0;
  min-height: 100%;
}
.ct-section { display: flex; flex-direction: column; gap: 11px; }
.ct-section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  font-weight: 700;
  color: #101828;
}
.ct-section-title::before {
  content: "";
  width: 3px;
  height: 13px;
  border-radius: 2px;
  background: linear-gradient(180deg, #60a5fa, #2563eb);
}
.ct-label { font-size: 12.5px; font-weight: 600; color: #475467; }
.ct-label-row { display: flex; align-items: center; justify-content: space-between; gap: 8px; }
.ct-counter { font-size: 11.5px; color: #98a2b3; font-variant-numeric: tabular-nums; }
.ct-label i { color: #f04438; font-style: normal; margin-left: 2px; }
.ct-label em { font-style: normal; font-weight: 500; color: #98a2b3; margin-left: 4px; }
.ct-field { display: flex; flex-direction: column; gap: 6px; }
.ct-input {
  width: 100%;
  height: 40px;
  padding: 0 12px;
  border: 1px solid #d0d5dd;
  border-radius: 10px;
  background: #fff;
  font-family: inherit;
  font-size: 13.5px;
  color: #101828;
  outline: none;
  transition: border-color .15s, box-shadow .15s;
}
.ct-input::placeholder { color: #98a2b3; }
.ct-input:hover { border-color: #b6bfcc; }
.ct-input:focus { border-color: #2563eb; box-shadow: 0 0 0 4px rgba(37, 99, 235, .1); }
.ct-textarea { height: auto; min-height: 84px; padding: 10px 12px; resize: vertical; line-height: 1.6; }
.ct-duration {
  align-self: flex-start;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 11px;
  border-radius: 999px;
  background: #eff4ff;
  color: #2563eb;
  font-size: 12px;
  font-weight: 600;
}
.ct-duration svg { width: 13px; height: 13px; }

.ct-count {
  min-width: 20px;
  height: 20px;
  padding: 0 6px;
  border-radius: 10px;
  background: #f2f4f7;
  color: #667085;
  font-size: 11px;
  font-weight: 700;
  display: inline-grid;
  place-items: center;
  transition: .15s;
}
.ct-count.active { background: #2563eb; color: #fff; }
.ct-search {
  display: flex;
  align-items: center;
  gap: 6px;
  width: 100%;
  height: 36px;
  padding: 0 4px 0 10px;
  border: 1px solid #d0d5dd;
  border-radius: 9px;
  background: #fff;
  transition: border-color .15s, box-shadow .15s;
}
.ct-search:focus-within { border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37, 99, 235, .1); }
.ct-search svg { width: 14px; height: 14px; color: #98a2b3; flex: none; }
.ct-search input {
  flex: 1;
  width: auto;
  min-width: 0;
  border: none;
  background: none;
  outline: none;
  font-family: inherit;
  font-size: 12.5px;
  color: #101828;
}
.ct-search input::placeholder { color: #98a2b3; }
.ct-search button {
  height: 26px;
  padding: 0 10px;
  border: none;
  border-radius: 6px;
  background: #eff4ff;
  color: #2563eb;
  font-family: inherit;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
}
.ct-search button:hover:not(:disabled) { background: #dbeafe; }
.ct-search button:disabled { opacity: .6; cursor: not-allowed; }

.ct-chips { display: flex; flex-wrap: wrap; gap: 6px; }
.ct-chip {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  height: 24px;
  padding: 0 8px;
  border: 1px solid #bfdbfe;
  border-radius: 7px;
  background: #f3f8ff;
  color: #2563eb;
  font-family: inherit;
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  transition: .15s;
}
.ct-chip span { color: #60a5fa; font-size: 13px; line-height: 1; }
.ct-chip:hover { background: #dbeafe; border-color: #93c5fd; }

.ct-problem-list {
  max-height: 300px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 2px;
  padding: 6px;
  border: 1px solid #eaecf0;
  border-radius: 12px;
  background: #fcfcfd;
}
.ct-problem {
  position: relative;
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 10px;
  border-radius: 8px;
  border: 1px solid transparent;
  font-size: 12.5px;
  color: #475467;
  cursor: pointer;
  transition: background .12s, border-color .12s;
}
.ct-problem:hover { background: #f5f7fa; }
.ct-problem.on { background: #f3f8ff; border-color: #bfdbfe; }
.ct-native { position: absolute; opacity: 0; pointer-events: none; }
.ct-check {
  flex: none;
  width: 18px;
  height: 18px;
  border: 1.6px solid #d0d5dd;
  border-radius: 6px;
  background: #fff;
  display: grid;
  place-items: center;
  color: transparent;
  transition: .15s;
}
.ct-check svg { width: 11px; height: 11px; }
.ct-check.on { background: #2563eb; border-color: #2563eb; color: #fff; }
.ct-no { color: #98a2b3; font-size: 11.5px; flex: none; font-variant-numeric: tabular-nums; }
.ct-ptitle { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.ct-diff { font-size: 10.5px; padding: 1px 7px; border-radius: 5px; flex: none; }
.ct-diff.EASY { background: #ecfdf3; color: #067647; }
.ct-diff.MEDIUM { background: #fffaeb; color: #b54708; }
.ct-diff.HARD { background: #fef3f2; color: #b42318; }
.ct-empty { padding: 22px 0; text-align: center; font-size: 12.5px; color: #98a2b3; }

.ct-error {
  grid-column: 1 / -1;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 12px;
  border-radius: 10px;
  background: #fef3f2;
  border: 1px solid #fecdca;
  color: #b42318;
  font-size: 12.5px;
}
.ct-error span {
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: #f04438;
  color: #fff;
  font-size: 12px;
  font-weight: 700;
  display: grid;
  place-items: center;
  flex: none;
}

.ct-foot {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 15px 24px;
  border-top: 1px solid #eaecf0;
  background: #fcfcfd;
}
.ct-foot-summary { display: flex; align-items: center; gap: 10px; font-size: 12px; color: #667085; }
.ct-sum-item b { color: #101828; font-size: 13px; }
.ct-sum-sep { width: 1px; height: 12px; background: #e4e7ec; }
.ct-foot-actions { display: flex; gap: 8px; }
.ct-btn {
  height: 38px;
  padding: 0 20px;
  border-radius: 10px;
  border: 1px solid transparent;
  font-family: inherit;
  font-size: 13px;
  font-weight: 600;
  cursor: pointer;
  transition: .15s;
}
.ct-btn.ghost { background: #fff; border-color: #d0d5dd; color: #475467; }
.ct-btn.ghost:hover { background: #f9fafb; color: #101828; }
.ct-btn.primary { background: #2563eb; color: #fff; box-shadow: 0 4px 12px rgba(37, 99, 235, .25); }
.ct-btn.primary:hover:not(:disabled) { background: #1d4ed8; }
.ct-btn:disabled { opacity: .6; cursor: not-allowed; box-shadow: none; }

@keyframes ctFade { from { opacity: 0; } to { opacity: 1; } }
@keyframes ctIn { from { opacity: 0; transform: translateY(16px) scale(.98); } to { opacity: 1; transform: none; } }

@media (max-width: 860px) {
  .ct-body { grid-template-columns: 1fr; gap: 20px; }
  .ct-col-problems { padding-left: 0; border-left: none; border-top: 1px solid #eaecf0; padding-top: 18px; }
}

@media (max-width: 640px) {
  .ct-mask { padding: 0; place-items: end center; }
  .ct-modal { max-height: 94vh; border-radius: 18px 18px 0 0; }
  .ct-head { padding: 16px 18px; }
  .ct-body { padding: 16px 18px 20px; }
  .ct-foot { padding: 12px 18px; flex-wrap: wrap; }
  .ct-foot-actions { width: 100%; }
  .ct-btn { flex: 1; }
  .head-actions { width: 100%; justify-content: flex-start; }
}
</style>
