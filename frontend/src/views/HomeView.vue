<script setup lang="ts">
import { onMounted, ref } from "vue";
import AppLayout from "../layouts/AppLayout.vue";
import { fetchDaily, fetchProblems, fetchRandomProblem } from "../api/problems";
import type { ProblemDetail, ProblemSummary } from "../api/types";
import { recentRandomProblemNos, rememberRandomProblemNo } from "../utils/random";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const daily = ref<ProblemDetail | null>(null);
const featured = ref<ProblemDetail | null>(null);
const isRandom = ref(false);
const rolling = ref(false);
const latest = ref<ProblemSummary[]>([]);
const total = ref(0);

async function loadDaily() {
  try {
    daily.value = await fetchDaily();
    featured.value = daily.value;
    isRandom.value = false;
  } catch {
    daily.value = null;
    featured.value = null;
  }
}

async function rollRecommend() {
  if (rolling.value) return;
  rolling.value = true;
  try {
    const problem = await fetchRandomProblem({ exclude: recentRandomProblemNos() });
    rememberRandomProblemNo(problem.problemNo);
    featured.value = problem;
    isRandom.value = true;
  } catch {
    // 抽取失败时保留当前推荐
  } finally {
    rolling.value = false;
  }
}

function restoreDaily() {
  if (!daily.value) return;
  featured.value = daily.value;
  isRandom.value = false;
}

function difficultyLabel(value: string) {
  if (value === "EASY") return "简单";
  if (value === "MEDIUM") return "中等";
  return "困难";
}

function difficultyClass(value: string) {
  if (value === "EASY") return "badge-green";
  if (value === "MEDIUM") return "badge-amber";
  return "badge-red";
}

onMounted(async () => {
  try {
    const page = await fetchProblems({ page: 1, size: 5 });
    latest.value = page.items;
    total.value = page.total;
  } catch {
    latest.value = [];
  }
  await loadDaily();
});
</script>

<template>
  <AppLayout>
    <main class="container home-page">
      <section class="home-top">
        <div class="home-top-copy">
          <h1>把每一道题，跑成 AC。</h1>
          <p>
            AlgoJudge 算法在线评测，支持 C / C++ / Java / Python。
            提交后在隔离容器中编译运行，按测试点返回结果、用时和内存。
          </p>
          <div class="home-top-actions">
            <router-link class="btn btn-primary" to="/problems">开始刷题</router-link>
            <template v-if="!auth.isLoggedIn">
              <router-link class="btn btn-ghost" to="/login">登录</router-link>
              <router-link class="btn btn-ghost" to="/register">注册</router-link>
            </template>
            <router-link v-else class="btn btn-ghost" to="/profile">个人中心</router-link>
          </div>
        </div>
        <div class="home-stats">
          <div><b>{{ total }}</b><span>已发布题目</span></div>
          <div><b>4</b><span>判题语言</span></div>
          <div><b>AC</b><span>逐用例反馈</span></div>
          <div><b>OJ</b><span>在线评测</span></div>
        </div>
      </section>

      <div class="home-grid">
        <div class="home-col">
          <section class="card home-panel">
            <div class="home-panel-hd">
              <h2>今日一题</h2>
              <div class="daily-hd-actions">
                <button class="hd-link" type="button" :disabled="rolling" @click="rollRecommend">
                  {{ rolling ? "抽取中…" : "换一道" }}
                </button>
                <span>{{ isRandom ? "随机推荐" : "每日推荐" }}</span>
              </div>
            </div>
            <div v-if="featured" class="daily-card">
              <div class="daily-info">
                <div class="daily-title">
                  <span class="mono">#{{ featured.problemNo }}</span>
                  {{ featured.title }}
                  <span class="badge" :class="difficultyClass(featured.difficulty)">{{ difficultyLabel(featured.difficulty) }}</span>
                </div>
                <p>{{ featured.timeLimitMs }} ms · {{ featured.memoryLimitMb }} MB · {{ featured.expectedComplexity || "—" }}</p>
                <div class="daily-meta">
                  <button v-if="isRandom" class="hd-link" type="button" @click="restoreDaily">回到今日一题</button>
                  <span v-else>登录后可以提交代码并查看逐用例结果。</span>
                </div>
              </div>
              <router-link class="btn btn-primary" :to="`/problems/${featured.problemNo}`">查看题目</router-link>
            </div>
            <div v-else class="home-empty">每日一题加载中…</div>
          </section>

          <section class="card home-panel">
            <div class="home-panel-hd"><h2>最新题目</h2><router-link to="/problems">查看全部</router-link></div>
            <div class="notice-list">
              <router-link
                v-for="problem in latest"
                :key="problem.id"
                class="notice-row home-problem-row"
                :to="`/problems/${problem.problemNo}`"
              >
                <span class="mono notice-no">#{{ problem.problemNo }}</span>
                <span class="notice-title">{{ problem.title }}</span>
                <span class="badge" :class="difficultyClass(problem.difficulty)">{{ difficultyLabel(problem.difficulty) }}</span>
              </router-link>
              <div v-if="!latest.length" class="home-empty">题库加载中…</div>
            </div>
          </section>

          <section class="card home-panel">
            <div class="home-panel-hd"><h2>模块</h2><span>核心功能</span></div>
            <div class="module-grid">
              <router-link class="core-card" to="/problems">
                <div class="core-ico">题</div>
                <h3>题库</h3>
                <p>浏览题目、阅读题面与样例，登录后提交代码。</p>
                <span class="core-arrow">→</span>
              </router-link>
              <router-link class="core-card" to="/contests">
                <div class="core-ico a">赛</div>
                <h3>比赛</h3>
                <p>赛事列表、报名、赛内榜单，支持从题库创建比赛。</p>
                <span class="core-arrow">→</span>
              </router-link>
              <router-link class="core-card" to="/ranking">
                <div class="core-ico c">榜</div>
                <h3>排名</h3>
                <p>解题总榜，查看通过数与全站排名。</p>
                <span class="core-arrow">→</span>
              </router-link>
              <router-link class="core-card" to="/community">
                <div class="core-ico g">论</div>
                <h3>社区</h3>
                <p>题解、讨论、评论与点赞，和题友交流解法。</p>
                <span class="core-arrow">→</span>
              </router-link>
            </div>
          </section>
        </div>

        <aside class="home-col home-side">
          <section class="card home-panel">
            <div class="home-panel-hd"><h2>开始使用</h2></div>
            <div class="home-side-copy">
              <p v-if="!auth.isLoggedIn">注册后可以提交代码、查看逐用例结果、保存提交记录。</p>
              <p v-else>欢迎回来，{{ auth.displayName }}。继续完成今天的题目。</p>
              <router-link v-if="!auth.isLoggedIn" class="btn btn-primary btn-block" to="/login">登录 / 注册</router-link>
              <router-link v-else class="btn btn-ghost btn-block" to="/profile">个人中心</router-link>
            </div>
          </section>

          <section class="card home-panel">
            <div class="home-panel-hd"><h2>判题语言</h2><span>4 种</span></div>
            <div class="home-lang-list">
              <span>C17</span>
              <span>C++17</span>
              <span>Java 17</span>
              <span>Python 3.12</span>
            </div>
          </section>

          <section class="card home-panel">
            <div class="home-panel-hd"><h2>评测流程</h2></div>
            <div class="home-side-copy">
              <p>提交代码 → 编译 → 逐测试点运行 → 返回 AC / WA / TLE 和每个测试点的用时、内存。</p>
            </div>
          </section>
        </aside>
      </div>
    </main>
  </AppLayout>
</template>
