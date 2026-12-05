<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { fetchContest, fetchContestRanking, registerContest, deleteUserContest } from "../api/contests";
import type { ContestDetail, ContestProblemItem, ContestRankItem, ContestStatus } from "../api/contests";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const contest = ref<ContestDetail | null>(null);
const ranking = ref<ContestRankItem[]>([]);
const loading = ref(true);
const error = ref("");
const rankingLoading = ref(false);
const rankError = ref("");
const registering = ref(false);
const deleting = ref(false);
const actionError = ref("");
const tab = ref<"problems" | "ranking">(route.query.tab === "ranking" ? "ranking" : "problems");
const now = ref(Date.now());
let ticker: number | undefined;
let poller: number | undefined;

const statusMeta: Record<ContestStatus, { text: string; cls: string }> = {
  DRAFT: { text: "草稿", cls: "cs-draft" },
  UPCOMING: { text: "即将开始", cls: "cs-upcoming" },
  RUNNING: { text: "进行中", cls: "cs-running" },
  ENDED: { text: "已结束", cls: "cs-ended" }
};

const contestId = computed(() => Number(route.params.id));
const status = computed<ContestStatus>(() => contest.value?.status ?? "UPCOMING");
const canSeeRanking = computed(() => status.value === "RUNNING" || status.value === "ENDED");
const registered = computed(() => Boolean(contest.value?.registered));
const canManage = computed(() => Boolean(auth.isLoggedIn
  && (auth.user?.id === contest.value?.createdBy || auth.user?.role === "ADMIN")));
const canEnter = computed(() => status.value !== "UPCOMING" && (contest.value?.problems.length ?? 0) > 0);

const countdown = computed(() => {
  if (!contest.value) return "";
  const start = new Date(contest.value.startAt).getTime();
  const end = new Date(contest.value.endAt).getTime();
  if (contest.value.status === "UPCOMING") return `距开始 ${fmtDuration(start - now.value)}`;
  if (contest.value.status === "RUNNING") return `距结束 ${fmtDuration(end - now.value)}`;
  return "";
});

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

function fmtMinutes(minutes: number | null) {
  if (minutes == null) return "";
  return `${Math.floor(minutes / 60)}:${pad(minutes % 60)}`;
}

function difficultyLabel(value: string | null) {
  if (value === "EASY") return "简单";
  if (value === "MEDIUM") return "中等";
  if (value === "HARD") return "困难";
  return value || "-";
}

function difficultyClass(value: string | null) {
  if (value === "EASY") return "badge-green";
  if (value === "MEDIUM") return "badge-amber";
  return "badge-red";
}

function initial(item: ContestRankItem) {
  return (item.nickname || item.username || "?").slice(0, 1).toUpperCase();
}

function isMe(item: ContestRankItem) {
  return auth.isLoggedIn && auth.user?.id === item.userId;
}

async function load() {
  loading.value = true;
  error.value = "";
  try {
    contest.value = await fetchContest(contestId.value);
    if (canSeeRanking.value) {
      await loadRanking();
    }
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "比赛加载失败";
  } finally {
    loading.value = false;
  }
}

async function refreshContest() {
  try {
    contest.value = await fetchContest(contestId.value);
  } catch {
    /* 轮询失败保持现有数据 */
  }
}

async function loadRanking() {
  if (!canSeeRanking.value) return;
  rankingLoading.value = true;
  rankError.value = "";
  try {
    ranking.value = await fetchContestRanking(contestId.value);
  } catch (ex) {
    rankError.value = ex instanceof ApiError ? ex.message : "榜单加载失败";
  } finally {
    rankingLoading.value = false;
  }
}

async function doRegister() {
  if (!contest.value || registering.value) return;
  if (!auth.isLoggedIn) {
    router.push({ path: "/login", query: { redirect: route.fullPath } });
    return;
  }
  registering.value = true;
  actionError.value = "";
  try {
    const result = await registerContest(contestId.value);
    contest.value = {
      ...contest.value,
      registered: result.registered,
      registeredCount: result.registeredCount
    };
  } catch (ex) {
    actionError.value = ex instanceof ApiError ? ex.message : "报名失败，请稍后再试";
  } finally {
    registering.value = false;
  }
}

async function removeContest() {
  if (!canManage.value || deleting.value) return;
  if (!window.confirm(`确定删除比赛「${contest.value?.title ?? ""}」吗？删除后不可恢复。`)) return;
  deleting.value = true;
  actionError.value = "";
  try {
    await deleteUserContest(contestId.value);
    router.push("/contests");
  } catch (ex) {
    actionError.value = ex instanceof ApiError ? ex.message : "删除失败";
  } finally {
    deleting.value = false;
  }
}

function openProblem(item: ContestProblemItem) {
  if (!item.problemNo) return;
  router.push({
    path: `/problems/${item.problemNo}`,
    query: { contestId: String(contestId.value) }
  });
}

function enterContest() {
  const first = contest.value?.problems[0];
  if (first) openProblem(first);
}

onMounted(() => {
  load();
  ticker = window.setInterval(() => {
    now.value = Date.now();
  }, 1000);
  poller = window.setInterval(() => {
    if (status.value !== "ENDED") {
      refreshContest();
    }
    if (status.value === "RUNNING" && tab.value === "ranking") {
      loadRanking();
    }
  }, 10000);
});

onUnmounted(() => {
  if (ticker) window.clearInterval(ticker);
  if (poller) window.clearInterval(poller);
});
</script>

<template>
  <AppLayout>
    <main class="container list-page">
      <div v-if="loading" class="empty"><p>加载中…</p></div>
      <div v-else-if="error" class="empty">
        <p>{{ error }}</p>
        <router-link class="btn btn-ghost btn-sm" to="/contests">返回比赛列表</router-link>
      </div>

      <template v-else-if="contest">
        <section class="contest-hero card">
          <div class="hero-main">
            <div class="hero-top">
              <router-link class="hero-back" to="/contests">← 比赛列表</router-link>
              <span class="contest-status" :class="statusMeta[status].cls">{{ statusMeta[status].text }}</span>
              <span class="hero-rule">{{ contest.ruleType }} 罚时制 · 全程实时榜</span>
            </div>
            <h1>{{ contest.title }}</h1>
            <div class="hero-meta">
              <span>{{ fmtTime(contest.startAt) }} — {{ fmtTime(contest.endAt) }}</span>
              <span>{{ contest.problemCount }} 道题</span>
              <span>{{ contest.registeredCount }} 人报名</span>
            </div>
            <div v-if="countdown" class="hero-countdown">{{ countdown }}</div>
          </div>
          <div class="hero-side">
            <button v-if="canEnter" class="btn btn-primary" type="button" @click="enterContest">
              {{ status === "RUNNING" ? "进入比赛" : "查看赛题" }}
            </button>
            <template v-else>
              <button v-if="!auth.isLoggedIn" class="btn btn-primary" type="button" @click="doRegister">
                登录后报名
              </button>
              <button v-else-if="registered" class="btn btn-ghost" type="button" disabled>已报名</button>
              <button v-else-if="status !== 'UPCOMING'" class="btn btn-ghost" type="button" disabled>报名已截止</button>
              <button v-else class="btn btn-primary" type="button" :disabled="registering" @click="doRegister">
                {{ registering ? "报名中…" : "立即报名" }}
              </button>
            </template>
            <span v-if="registered && status === 'UPCOMING'" class="hero-registered">报名成功，比赛开始后可提交赛题</span>
            <button
              v-if="canManage"
              class="btn btn-ghost btn-sm hero-manage"
              type="button"
              :disabled="deleting || (!auth.user || auth.user.role !== 'ADMIN') && status !== 'UPCOMING'"
              :title="status !== 'UPCOMING' && auth.user?.role !== 'ADMIN' ? '比赛已开始，无法删除' : '删除这场比赛'"
              @click="removeContest"
            >
              {{ deleting ? "删除中…" : "删除比赛" }}
            </button>
          </div>
        </section>

        <div v-if="actionError" class="form-error">{{ actionError }}</div>

        <div v-if="contest.description" class="card contest-desc">
          <h3>比赛说明</h3>
          <p>{{ contest.description }}</p>
        </div>

        <div class="chip-row mb-16">
          <button class="chip" :class="{ active: tab === 'problems' }" type="button" @click="tab = 'problems'">
            赛题 {{ contest.problemCount }}
          </button>
          <button class="chip" :class="{ active: tab === 'ranking' }" type="button" @click="tab = 'ranking'">
            实时榜单
          </button>
          <span v-if="status === 'RUNNING' && tab === 'ranking'" class="text-muted text-xs" style="align-self: center">
            榜单每 10 秒自动刷新
          </span>
        </div>

        <div v-if="tab === 'problems'" class="card">
          <div v-if="status === 'UPCOMING'" class="empty">
            <p>比赛尚未开始，题目将在开始后公布。</p>
          </div>
          <div v-else-if="!contest.problems.length" class="empty"><p>本场比赛还没有题目。</p></div>
          <div v-else class="table-wrap">
            <table class="table">
              <thead>
                <tr>
                  <th class="col-label">题号</th>
                  <th>题目</th>
                  <th style="width: 100px">难度</th>
                  <th style="width: 110px">通过人数</th>
                  <th style="width: 110px">我的状态</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in contest.problems" :key="item.label" class="problem-row" @click="openProblem(item)">
                  <td class="col-label"><b>{{ item.label }}</b></td>
                  <td>
                    <span class="problem-title">{{ item.title || "题目已下架" }}</span>
                    <small v-if="item.problemNo" class="problem-no">#{{ item.problemNo }}</small>
                  </td>
                  <td>
                    <span class="badge" :class="difficultyClass(item.difficulty)">
                      {{ difficultyLabel(item.difficulty) }}
                    </span>
                  </td>
                  <td>{{ item.solvedCount }}</td>
                  <td>
                    <span v-if="item.myStatus === 'AC'" class="badge badge-green">已通过</span>
                    <span v-else-if="item.myStatus === 'TRIED'" class="badge badge-amber">尝试中</span>
                    <span v-else class="text-muted">—</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <div v-else class="card">
          <div v-if="!canSeeRanking" class="empty"><p>比赛开始后显示实时榜单。</p></div>
          <div v-else-if="rankingLoading && !ranking.length" class="empty"><p>榜单加载中…</p></div>
          <div v-else-if="rankError" class="empty"><p>{{ rankError }}</p></div>
          <div v-else-if="!ranking.length" class="empty"><p>还没有选手提交，榜单为空。</p></div>
          <div v-else class="table-wrap">
            <table class="table rank-table">
              <thead>
                <tr>
                  <th class="col-rank">名次</th>
                  <th class="col-user">选手</th>
                  <th style="width: 80px">过题</th>
                  <th style="width: 90px">罚时</th>
                  <th v-for="problem in contest.problems" :key="problem.label" class="col-cell">{{ problem.label }}</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in ranking" :key="item.userId" :class="{ 'is-me': isMe(item) }">
                  <td class="col-rank"><b>{{ item.rank }}</b></td>
                  <td class="col-user">
                    <div class="rank-user">
                      <span class="avatar">{{ initial(item) }}</span>
                      <div>
                        <b>{{ item.nickname }}</b>
                        <small v-if="item.username">@{{ item.username }}</small>
                      </div>
                    </div>
                  </td>
                  <td class="rank-solved">{{ item.solvedCount }}</td>
                  <td class="rank-penalty">{{ fmtMinutes(item.penalty) }}</td>
                  <td v-for="cell in item.cells" :key="cell.label" class="col-cell">
                    <span v-if="cell.accepted" class="cell-ac" :title="`通过于 ${fmtMinutes(cell.acceptedMinutes)}`">
                      AC<sup v-if="cell.wrongAttempts">+{{ cell.wrongAttempts }}</sup>
                      <em>{{ fmtMinutes(cell.acceptedMinutes) }}</em>
                    </span>
                    <span v-else-if="cell.wrongAttempts" class="cell-wa" :title="`${cell.wrongAttempts} 次错误提交`">
                      -{{ cell.wrongAttempts }}
                    </span>
                    <span v-else class="cell-none">·</span>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </template>
    </main>
  </AppLayout>
</template>

<style scoped>
.contest-hero {
  display: flex;
  justify-content: space-between;
  gap: 24px;
  padding: 22px 24px;
  margin-bottom: 16px;
}
.hero-main { min-width: 0; }
.hero-top {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.hero-back {
  font-size: 12.5px;
  color: #667085;
}
.hero-back:hover { color: #2563eb; }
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
.hero-rule { font-size: 12px; color: #98a2b3; }
.hero-main h1 { font-size: 23px; color: #101828; line-height: 1.35; }
.hero-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 8px 18px;
  margin-top: 10px;
  font-size: 12.5px;
  color: #667085;
}
.hero-countdown {
  margin-top: 12px;
  font-size: 20px;
  font-weight: 700;
  color: #2563eb;
  font-variant-numeric: tabular-nums;
}
.hero-side {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  justify-content: center;
  gap: 8px;
  flex-shrink: 0;
}
.hero-registered { font-size: 12px; color: #067647; }
.hero-manage { margin-top: 8px; color: #b42318; border-color: #fecdca; }
.hero-manage:hover:not(:disabled) { background: #fef3f2; }
.contest-desc { padding: 18px 22px; margin-bottom: 16px; }
.contest-desc h3 { font-size: 14px; margin-bottom: 8px; color: #101828; }
.contest-desc p { font-size: 13px; color: #475467; line-height: 1.8; white-space: pre-wrap; }
.col-label { width: 70px; }
.problem-row { cursor: pointer; }
.problem-row:hover .problem-title { color: #2563eb; text-decoration: underline; }
.problem-title { font-weight: 600; color: #101828; }
.problem-no { margin-left: 8px; color: #98a2b3; }
.col-rank { width: 64px; }
.col-user { width: 200px; }
.col-cell { width: 74px; text-align: center; }
.rank-user {
  display: flex;
  align-items: center;
  gap: 8px;
}
.rank-user b { font-size: 13px; color: #101828; }
.rank-user small { display: block; font-size: 11px; color: #98a2b3; }
.rank-user div { min-width: 0; }
.rank-solved { font-weight: 700; color: #101828; }
.rank-penalty { color: #475467; font-variant-numeric: tabular-nums; }
.cell-ac {
  display: inline-flex;
  flex-direction: column;
  align-items: center;
  color: #067647;
  font-weight: 700;
  line-height: 1.2;
}
.cell-ac sup { color: #b54708; font-size: 10px; margin-left: 2px; }
.cell-ac em { font-style: normal; font-size: 10px; font-weight: 500; color: #98a2b3; }
.cell-wa { color: #b42318; font-weight: 600; }
.cell-none { color: #d0d5dd; }
.is-me { background: #f5f8ff; }
</style>
