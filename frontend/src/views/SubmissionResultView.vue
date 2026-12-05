<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { fetchSubmission } from "../api/submissions";
import type { Submission } from "../api/submissions";
import { fetchProblemNavigation } from "../api/problems";
import type { ProblemNavigation } from "../api/problems";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();
const submission = ref<Submission | null>(null);
const nav = ref<ProblemNavigation | null>(null);
const loading = ref(true);
const error = ref("");
let timer: number | undefined;

const terminalStatuses = [
  "ACCEPTED",
  "PARTIAL",
  "WRONG_ANSWER",
  "TIME_LIMIT_EXCEEDED",
  "MEMORY_LIMIT_EXCEEDED",
  "RUNTIME_ERROR",
  "COMPILE_ERROR",
  "OUTPUT_LIMIT_EXCEEDED",
  "SYSTEM_ERROR"
];

const statusMap: Record<string, { label: string; zh: string; tone: string; icon: string }> = {
  ACCEPTED: { label: "Accepted", zh: "通过", tone: "accepted", icon: "✓" },
  PARTIAL: { label: "Partial", zh: "部分通过", tone: "warn", icon: "!" },
  SKIPPED: { label: "Skipped", zh: "未运行", tone: "warn", icon: "–" },
  WRONG_ANSWER: { label: "Wrong Answer", zh: "答案错误", tone: "wrong", icon: "✕" },
  TIME_LIMIT_EXCEEDED: { label: "Time Limit Exceeded", zh: "运行超时", tone: "warn", icon: "!" },
  MEMORY_LIMIT_EXCEEDED: { label: "Memory Limit Exceeded", zh: "内存超限", tone: "warn", icon: "!" },
  RUNTIME_ERROR: { label: "Runtime Error", zh: "运行错误", tone: "wrong", icon: "!" },
  COMPILE_ERROR: { label: "Compile Error", zh: "编译错误", tone: "warn", icon: "!" },
  OUTPUT_LIMIT_EXCEEDED: { label: "Output Limit Exceeded", zh: "输出超限", tone: "warn", icon: "!" },
  SYSTEM_ERROR: { label: "System Error", zh: "系统错误", tone: "warn", icon: "!" },
  PENDING: { label: "Pending", zh: "等待判题", tone: "warn", icon: "…" },
  QUEUED: { label: "Queued", zh: "已入队", tone: "warn", icon: "…" },
  JUDGING: { label: "Judging", zh: "判题中", tone: "warn", icon: "…" }
};

const meta = computed(() => (submission.value ? statusMap[submission.value.status] || statusMap.SYSTEM_ERROR : statusMap.PENDING));
const passed = computed(() => submission.value?.cases.filter((item) => item.status === "ACCEPTED").length ?? 0);
const isJudging = computed(() => Boolean(submission.value && !terminalStatuses.includes(submission.value.status)));

const queryContestId = computed(() => {
  const raw = route.query.contestId;
  const value = Number(Array.isArray(raw) ? raw[0] : raw);
  return Number.isFinite(value) && value > 0 ? value : null;
});
/** 优先用 URL 携带的比赛 ID，其次用提交记录自身的比赛 ID。 */
const contestId = computed(() => queryContestId.value ?? submission.value?.contestId ?? null);
const isContestMode = computed(() => contestId.value != null);
const problemLink = computed(() => {
  const no = submission.value?.problemNo;
  if (!no) return "/problems";
  return contestId.value ? `/problems/${no}?contestId=${contestId.value}` : `/problems/${no}`;
});
const backLink = computed(() => (contestId.value ? `/contests/${contestId.value}` : problemLink.value));

const languageLabels: Record<string, string> = {
  C: "C17",
  CPP: "C++17",
  JAVA: "Java 17",
  PYTHON: "Python 3.12"
};

function fmtTime(value: number | null | undefined) {
  return value == null ? "-" : `${value} ms`;
}

function fmtMemory(value: number | null | undefined) {
  return value == null ? "-" : `${(value / 1024).toFixed(1)} MB`;
}

function fmtDate(value: string | null | undefined) {
  if (!value) return "-";
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString("zh-CN", { hour12: false });
}

async function load(id: string) {
  if (timer) {
    window.clearTimeout(timer);
    timer = undefined;
  }
  try {
    const data = await fetchSubmission(id);
    submission.value = data;
    error.value = "";
    if (!terminalStatuses.includes(data.status)) {
      timer = window.setTimeout(() => load(id), 800);
    }
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "提交记录加载失败";
  } finally {
    loading.value = false;
  }
}

function copyCode() {
  if (submission.value) navigator.clipboard.writeText(submission.value.sourceCode);
}

function goProblem(problemNo: number | null | undefined) {
  if (!problemNo) return;
  const suffix = contestId.value ? `?contestId=${contestId.value}` : "";
  router.push(`/problems/${problemNo}${suffix}`);
}

function goBack() {
  if (contestId.value) {
    router.push(`/contests/${contestId.value}`);
  } else {
    router.back();
  }
}

/** 方向键切题；输入框内不拦截。 */
function onGlobalKeydown(event: KeyboardEvent) {
  if (event.defaultPrevented || event.ctrlKey || event.metaKey || event.altKey) return;
  if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
  const target = event.target as HTMLElement | null;
  if (target?.closest("input, textarea, select, [contenteditable='true']")) return;
  event.preventDefault();
  if (event.key === "ArrowLeft") {
    goProblem(nav.value?.prevNo);
  } else {
    goProblem(nav.value?.nextNo);
  }
}

watch(
  () => submission.value?.problemNo,
  (problemNo) => {
    if (!problemNo || isContestMode.value) return;
    fetchProblemNavigation(problemNo)
      .then((result) => {
        nav.value = result;
      })
      .catch(() => {
        nav.value = null;
      });
  },
  { immediate: true }
);

onMounted(() => {
  load(String(route.params.id));
  window.addEventListener("keydown", onGlobalKeydown);
});
watch(
  () => route.params.id,
  (value) => {
    if (value) {
      loading.value = true;
      load(String(value));
    }
  }
);
onUnmounted(() => {
  if (timer) window.clearTimeout(timer);
  window.removeEventListener("keydown", onGlobalKeydown);
});
</script>

<template>
  <div class="sr-root">
    <header class="pd-head">
      <div class="pd-head-l">
        <router-link
          class="pd-back"
          :to="backLink"
          :title="isContestMode ? '返回比赛' : '返回题目'"
        >←</router-link>
        <router-link class="pd-brand" to="/"><span class="pd-logo">A</span>AlgoJudge</router-link>
        <span class="pd-head-div"></span>
        <span class="pd-no">#{{ submission?.problemNo || "—" }}</span>
        <span class="pd-title">{{ submission?.problemTitle || "提交结果" }}</span>
      </div>
      <div class="pd-head-r">
        <div v-if="!isContestMode" class="pd-nav">
          <button
            class="pd-nav-btn"
            type="button"
            :disabled="!nav?.prevNo"
            :title="nav?.prevTitle ? `上一题：${nav.prevTitle}` : '已经是第一题'"
            @click="goProblem(nav?.prevNo)"
          >上一题</button>
          <button
            class="pd-nav-btn"
            type="button"
            :disabled="!nav?.nextNo"
            :title="nav?.nextTitle ? `下一题：${nav.nextTitle}` : '已经是最后一题'"
            @click="goProblem(nav?.nextNo)"
          >下一题</button>
        </div>
        <span class="pd-limit">提交 #{{ submission?.id ?? route.params.id }}</span>
        <router-link v-if="auth.isLoggedIn" class="pd-user" to="/profile" :title="auth.displayName">{{ auth.initial }}</router-link>
        <router-link v-else class="pd-link" to="/login">登录</router-link>
      </div>
    </header>
    <main class="container submission-page">
      <div class="crumb">
        <router-link :to="isContestMode ? `/contests/${contestId}` : '/problems'">{{ isContestMode ? "比赛" : "题库" }}</router-link>
        <span class="sep">/</span>
        <router-link v-if="submission?.problemNo" :to="problemLink">
          #{{ submission.problemNo }} {{ submission.problemTitle }}
        </router-link>
        <span class="sep">/</span>
        <span>提交 #{{ route.params.id }}</span>
      </div>

      <div v-if="loading" class="card empty"><p>正在加载提交结果…</p></div>
      <div v-else-if="error" class="card empty">
        <p>{{ error }}</p>
        <button class="btn btn-ghost mt-12" type="button" @click="goBack">返回</button>
      </div>

      <template v-else-if="submission">
        <section class="verdict-hero" :class="meta.tone">
          <div class="verdict-icon">{{ meta.icon }}</div>
          <div class="grow">
            <div class="verdict-title">{{ meta.label }}</div>
            <div class="verdict-sub">
              {{ meta.zh }} · {{ languageLabels[submission.language] || submission.language }} · 提交 #{{ submission.id }}
            </div>
          </div>
          <div class="row gap-8">
            <router-link v-if="submission.problemNo" class="btn btn-ghost" :to="problemLink">返回题目</router-link>
            <router-link v-if="isContestMode" class="btn btn-primary" :to="`/contests/${contestId}`">返回比赛</router-link>
          </div>
        </section>

        <div class="sr-stats">
          <div><b>{{ fmtTime(submission.timeUsedMs) }}</b><span>最大用时</span></div>
          <div><b>{{ fmtMemory(submission.memoryUsedKb) }}</b><span>最大内存</span></div>
          <div><b>{{ submission.score ?? 0 }}</b><span>得分</span></div>
          <div><b>{{ submission.cases.length ? passed + " / " + submission.cases.length : "- / -" }}</b><span>通过测试点</span></div>
          <div><b>{{ fmtDate(submission.createdAt) }}</b><span>提交时间</span></div>
        </div>

        <p v-if="isJudging" class="judging-note">判题机正在执行全部测试点，结果会自动刷新…</p>

        <section v-if="submission.compileMessage" class="card sr-panel">
          <div class="card-hd"><div class="card-title"><span class="dot"></span>编译信息</div></div>
          <div class="card-bd"><div class="compile-box">{{ submission.compileMessage }}</div></div>
        </section>

        <section v-if="submission.cases.length" class="card sr-panel">
          <div class="card-hd">
            <div class="card-title"><span class="dot"></span>逐测试点结果</div>
            <span class="text-xs text-muted">隐藏测试点只返回状态，不返回输入输出</span>
          </div>
          <div class="table-wrap">
            <table class="table case-table">
              <thead>
                <tr><th>测试点</th><th>状态</th><th>用时</th><th>内存</th><th>提示</th></tr>
              </thead>
              <tbody>
                <tr v-for="item in submission.cases" :key="item.index">
                  <td class="case-no">#{{ item.index }}</td>
                  <td>
                    <span class="badge" :class="(statusMap[item.status] || statusMap.SYSTEM_ERROR).tone === 'accepted' ? 'badge-green' : (statusMap[item.status] || statusMap.SYSTEM_ERROR).tone === 'wrong' ? 'badge-red' : 'badge-amber'">
                      {{ (statusMap[item.status] || statusMap.SYSTEM_ERROR).label }}
                    </span>
                  </td>
                  <td>{{ fmtTime(item.timeUsedMs) }}</td>
                  <td>{{ fmtMemory(item.memoryUsedKb) }}</td>
                  <td :class="item.message ? 'case-msg' : 'text-muted'">{{ item.message || "-" }}</td>
                </tr>
              </tbody>
            </table>
          </div>
        </section>

        <section class="card sr-panel">
          <div class="card-hd">
            <div class="card-title"><span class="dot"></span>提交代码</div>
            <div class="row gap-8">
              <span class="badge badge-gray">{{ languageLabels[submission.language] || submission.language }}</span>
              <button class="btn btn-sm btn-ghost" type="button" @click="copyCode">复制代码</button>
            </div>
          </div>
          <pre class="sr-code">{{ submission.sourceCode }}</pre>
        </section>
      </template>
    </main>
  </div>
</template>
