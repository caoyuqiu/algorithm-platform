<script setup lang="ts">
import { computed, onMounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import UserStatsPanel from "../components/UserStatsPanel.vue";
import { useAuthStore } from "../stores/auth";
import { ApiError, assetUrl } from "../api/http";
import { fetchMySubmissionsPage, type SubmissionSummary } from "../api/submissions";
import { fetchFavorites } from "../api/favorites";
import { fetchProblems } from "../api/problems";
import { fetchPublicUser, type PublicUser } from "../api/stats";
import type { ProblemSummary } from "../api/types";

const router = useRouter();
const route = useRoute();
const auth = useAuthStore();

/* ---------- 主页归属：/profile 是本人，/users/:userId 可为他人 ---------- */
const routeUserId = computed(() => Number(route.params.userId) || 0);
const isSelf = computed(() => routeUserId.value === 0 || routeUserId.value === auth.user?.id);
const publicUser = ref<PublicUser | null>(null);
const profileError = ref("");
const viewUser = computed(() => (isSelf.value ? auth.user : publicUser.value));
const targetUserId = computed(() => (isSelf.value ? auth.user?.id ?? 0 : routeUserId.value));
const otherName = computed(() => viewUser.value?.nickname || viewUser.value?.username || "该用户");

async function loadPublicUser() {
  if (isSelf.value || !routeUserId.value) return;
  profileError.value = "";
  try {
    publicUser.value = await fetchPublicUser(routeUserId.value);
  } catch (ex) {
    profileError.value = ex instanceof ApiError ? ex.message : "用户信息加载失败";
  }
}

/* ---------- 通用展示 ---------- */
function statusLabel(s: string) {
  const m: Record<string, string> = {
    ACCEPTED: "通过", WRONG_ANSWER: "答案错误", TIME_LIMIT_EXCEEDED: "超时",
    MEMORY_LIMIT_EXCEEDED: "超内存", OUTPUT_LIMIT_EXCEEDED: "输出超限",
    RUNTIME_ERROR: "运行错误", COMPILE_ERROR: "编译错误",
    PENDING: "排队中", JUDGING: "判题中", QUEUED: "排队中"
  };
  return m[s] || s;
}
function statusDot(s: string) {
  if (s === "ACCEPTED") return "#16a34a";
  if (["PENDING", "JUDGING", "QUEUED"].includes(s)) return "#2563eb";
  return "#dc2626";
}
function langLabel(l: string) {
  return ({ cpp: "C++", c: "C", java: "Java", python: "Python" } as Record<string, string>)[l] || l;
}
function fmtDate(iso: string) {
  if (!iso) return "-";
  const d = new Date(iso);
  const now = Date.now();
  const diff = (now - d.getTime()) / 1000;
  if (diff < 60) return "刚刚";
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  return iso.replace("T", " ").slice(0, 16);
}
function initials() {
  const name = viewUser.value?.nickname || viewUser.value?.username || "?";
  return name.slice(0, 1).toUpperCase();
}

/* ---------- 统计：总题数 ---------- */
const totalProblems = ref(0);
const acRate = computed(() => {
  const s = viewUser.value?.submitCount ?? 0;
  return s > 0 ? Math.round(((viewUser.value?.acceptedCount ?? 0) / s) * 100) : 0;
});
const solvedPct = computed(() => {
  const solved = viewUser.value?.solvedCount ?? 0;
  const total = totalProblems.value || 1;
  return Math.min(100, Math.round((solved / total) * 100));
});

/* ---------- 最近提交 ---------- */
const recent = ref<SubmissionSummary[]>([]);
const recentError = ref("");
async function loadRecent() {
  try {
    const data = await fetchMySubmissionsPage({ page: 1, size: 5 });
    recent.value = data.items;
  } catch (ex) {
    recentError.value = ex instanceof ApiError ? ex.message : "加载失败";
  }
}

/* ---------- 收藏 ---------- */
const favs = ref<ProblemSummary[]>([]);
const favError = ref("");
async function loadFavs() {
  try {
    const data = await fetchFavorites(1, 8);
    favs.value = data.items;
  } catch (ex) {
    favError.value = ex instanceof ApiError ? ex.message : "加载失败";
  }
}

/* ---------- 环形进度 SVG ---------- */
const ringProps = computed(() => {
  const r = 52;
  const c = 2 * Math.PI * r;
  const offset = c - (solvedPct.value / 100) * c;
  return { r, c, offset };
});

onMounted(async () => {
  if (isSelf.value) {
    loadRecent();
    loadFavs();
  } else {
    loadPublicUser();
  }
  try {
    const p = await fetchProblems({ page: 1, size: 1 });
    totalProblems.value = p.total;
  } catch { /* ignore */ }
});

watch([routeUserId, () => auth.user?.id], () => {
  recent.value = [];
  favs.value = [];
  publicUser.value = null;
  profileError.value = "";
  if (isSelf.value) {
    loadRecent();
    loadFavs();
  } else {
    loadPublicUser();
  }
});
</script>

<template>
  <AppLayout hide-nav>
    <main class="profile-page">
      <router-link class="back-link" to="/">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5" /><path d="m12 19-7-7 7-7" /></svg>
        返回首页
      </router-link>

      <div class="profile-grid">
        <!-- 左栏 -->
        <aside class="card profile-left">
          <div
            class="avatar-wrap"
            :class="{ clickable: isSelf }"
            :title="isSelf ? '编辑资料' : otherName"
            @click="isSelf && router.push('/settings')"
          >
            <img v-if="viewUser?.avatarUrl" :src="assetUrl(viewUser.avatarUrl)" alt="avatar" class="avatar-img" />
            <div v-else class="avatar-fallback">{{ initials() }}</div>
            <div v-if="isSelf" class="avatar-overlay">
              <span>编辑资料</span>
            </div>
          </div>

          <div class="name-row">
            <h2>{{ viewUser?.nickname }}</h2>
            <span class="role-badge" :class="viewUser?.role === 'ADMIN' ? 'admin' : ''">
              {{ viewUser?.role === "ADMIN" ? "管理员" : "普通用户" }}
            </span>
          </div>
          <p class="username">@{{ viewUser?.username }}</p>
          <p v-if="viewUser?.bio" class="bio">{{ viewUser.bio }}</p>
          <p v-else class="bio bio-empty">这个人很懒，还没有写简介~</p>

          <ul class="info-list">
            <li v-if="viewUser?.location"><span class="ic">📍</span>{{ viewUser.location }}</li>
            <li v-if="viewUser?.school"><span class="ic">🏫</span>{{ viewUser.school }}</li>
            <li v-if="isSelf && auth.user?.email"><span class="ic">📧</span>{{ auth.user?.email }}</li>
            <li><span class="ic">📅</span>加入于 {{ viewUser?.createdAt?.slice(0, 10) }}</li>
          </ul>

          <button v-if="isSelf" class="btn btn-primary btn-block" type="button" @click="router.push('/settings')">编辑资料</button>
        </aside>

        <!-- 右栏 -->
        <section class="profile-right">
          <!-- 统计卡片 -->
          <div class="stats-row">
            <div class="stat-card stat-blue">
              <div class="stat-ic">✅</div>
              <div class="stat-val">{{ viewUser?.solvedCount ?? 0 }}</div>
              <div class="stat-label">已解决题目</div>
            </div>
            <div class="stat-card stat-green">
              <div class="stat-ic">📤</div>
              <div class="stat-val">{{ viewUser?.submitCount ?? 0 }}</div>
              <div class="stat-label">提交次数</div>
            </div>
            <div class="stat-card stat-orange">
              <div class="stat-ic">🏆</div>
              <div class="stat-val">{{ viewUser?.acceptedCount ?? 0 }}</div>
              <div class="stat-label">AC 次数</div>
            </div>
            <div class="stat-card stat-purple">
              <div class="stat-ic">📈</div>
              <div class="stat-val">{{ acRate }}%</div>
              <div class="stat-label">AC 率</div>
            </div>
          </div>

          <UserStatsPanel v-if="targetUserId" :user-id="targetUserId" />

          <!-- 题目进度 + 最近提交 -->
          <div class="two-col" :class="{ 'single-col': !isSelf }">
            <div class="card">
              <h3 class="card-title">题目进度</h3>
              <div class="progress-body">
                <svg width="130" height="130" viewBox="0 0 130 130">
                  <circle cx="65" cy="65" :r="ringProps.r" fill="none" stroke="#eef2f7" stroke-width="12" />
                  <circle cx="65" cy="65" :r="ringProps.r" fill="none" stroke="#2563eb" stroke-width="12"
                    stroke-linecap="round" :stroke-dasharray="ringProps.c" :stroke-dashoffset="ringProps.offset"
                    transform="rotate(-90 65 65)" style="transition: stroke-dashoffset .6s" />
                  <text x="65" y="62" text-anchor="middle" class="ring-num">{{ viewUser?.solvedCount ?? 0 }}</text>
                  <text x="65" y="80" text-anchor="middle" class="ring-sub">/ {{ totalProblems || "—" }}</text>
                </svg>
                <div class="progress-info">
                  <p class="progress-hint">已解决题目占题库总数</p>
                  <p class="progress-pct">{{ solvedPct }}%</p>
                  <p class="progress-tip">继续加油，挑战更多题目！</p>
                </div>
              </div>
            </div>

            <div v-if="isSelf" class="card">
              <div class="card-head">
                <h3 class="card-title">最近提交</h3>
                <button class="link-btn" type="button" @click="router.push('/profile')">查看全部 →</button>
              </div>
              <div v-if="recentError" class="form-error">{{ recentError }}</div>
              <ul v-if="recent.length" class="recent-list">
                <li v-for="s in recent" :key="s.id" class="recent-item" @click="router.push(`/submissions/${s.id}`)">
                  <span class="dot" :style="{ background: statusDot(s.status) }"></span>
                  <div class="recent-main">
                    <span class="recent-title">{{ s.problemNo }}. {{ s.problemTitle || "—" }}</span>
                    <span class="recent-meta">{{ langLabel(s.language) }} · {{ statusLabel(s.status) }}</span>
                  </div>
                  <span class="recent-time text-muted">{{ fmtDate(s.createdAt) }}</span>
                </li>
              </ul>
              <div v-else class="empty-tip">暂无提交记录</div>
            </div>
          </div>

          <!-- 我的收藏 -->
          <div v-if="isSelf" class="card">
            <div class="card-head">
              <h3 class="card-title">我的收藏 <span class="text-muted" style="font-weight:400">({{ favs.length }})</span></h3>
            </div>
            <div v-if="favError" class="form-error">{{ favError }}</div>
            <div v-if="favs.length" class="fav-scroll">
              <div v-for="p in favs" :key="p.problemNo" class="fav-card" @click="router.push(`/problems/${p.problemNo}`)">
                <div class="fav-card-hd">
                  <b>{{ p.problemNo }}. {{ p.title }}</b>
                  <span class="diff" :class="`diff-${p.difficulty}`">{{ p.difficulty }}</span>
                </div>
                <div class="fav-tags">
                  <span v-for="t in p.tags.slice(0, 3)" :key="t" class="tag-gray">{{ t }}</span>
                </div>
              </div>
            </div>
            <div v-else class="empty-tip">还没有收藏的题目，去题库逛逛吧~</div>
          </div>
        </section>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.profile-page { max-width: 1100px; margin: 0 auto; padding: 20px 20px 60px; }

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 16px;
  padding: 5px 10px 5px 6px;
  border-radius: 7px;
  color: #667085;
  font-size: 13px;
  text-decoration: none;
  transition: color .15s, background .15s;
}
.back-link:hover { color: #2563eb; background: #eff4ff; }

.profile-grid { display: grid; grid-template-columns: 320px 1fr; gap: 24px; align-items: start; }
@media (max-width: 860px) { .profile-grid { grid-template-columns: 1fr; } }

.card { background: #fff; border: 1px solid #eaecf0; border-radius: 14px; padding: 24px; box-shadow: 0 1px 3px rgba(16,24,40,.06); }

/* 左栏 */
.profile-left { text-align: center; position: sticky; top: 84px; }
.avatar-wrap { width: 104px; height: 104px; border-radius: 50%; margin: 0 auto 16px; position: relative; overflow: hidden; background: #eef2f7; border: 3px solid #fff; box-shadow: 0 0 0 2px #2563eb22; }
.avatar-wrap.clickable { cursor: pointer; }
.avatar-img { width: 100%; height: 100%; object-fit: cover; }
.avatar-fallback { width: 100%; height: 100%; display: flex; align-items: center; justify-content: center; font-size: 40px; font-weight: 700; color: #2563eb; background: linear-gradient(135deg,#dbeafe,#bfdbfe); }
.avatar-overlay { position: absolute; inset: 0; background: rgba(16,24,40,.55); color: #fff; display: flex; align-items: center; justify-content: center; font-size: 12px; opacity: 0; transition: opacity .2s; }
.avatar-wrap:hover .avatar-overlay { opacity: 1; }
.name-row { display: flex; align-items: center; justify-content: center; gap: 8px; }
.name-row h2 { margin: 0; font-size: 20px; color: #101828; }
.role-badge { font-size: 11px; padding: 2px 8px; border-radius: 999px; background: #eef4ff; color: #2563eb; font-weight: 600; }
.role-badge.admin { background: #fef3c7; color: #b45309; }
.username { color: #667085; font-size: 13px; margin: 4px 0 12px; }
.bio { color: #475467; font-size: 13px; line-height: 1.6; margin: 0 0 18px; min-height: 20px; }
.bio-empty { color: #98a2b3; font-style: italic; }
.info-list { list-style: none; margin: 0 0 20px; padding: 0; text-align: left; }
.info-list li { display: flex; align-items: center; gap: 10px; padding: 7px 0; font-size: 13px; color: #475467; border-bottom: 1px solid #f2f4f7; }
.info-list li:last-child { border-bottom: none; }
.info-list .ic { font-size: 14px; width: 18px; text-align: center; }
.info-list a { color: #2563eb; text-decoration: none; word-break: break-all; }
.info-list a:hover { text-decoration: underline; }
.btn-block { width: 100%; }

/* 右栏统计 */
.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-bottom: 20px; }
.stat-card { border-radius: 12px; padding: 18px; color: #fff; position: relative; overflow: hidden; }
.stat-card::after { content: ""; position: absolute; right: -20px; top: -20px; width: 80px; height: 80px; border-radius: 50%; background: rgba(255,255,255,.12); }
.stat-blue { background: linear-gradient(135deg, #3b82f6, #2563eb); }
.stat-green { background: linear-gradient(135deg, #34d399, #059669); }
.stat-orange { background: linear-gradient(135deg, #fbbf24, #f59e0b); }
.stat-purple { background: linear-gradient(135deg, #a78bfa, #7c3aed); }
.stat-ic { font-size: 22px; margin-bottom: 8px; }
.stat-val { font-size: 28px; font-weight: 800; line-height: 1; }
.stat-label { font-size: 12px; opacity: .92; margin-top: 6px; }
@media (max-width: 640px) { .stats-row { grid-template-columns: repeat(2, 1fr); } }

/* 两列 */
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; margin-bottom: 20px; }
.two-col.single-col { grid-template-columns: 1fr; }
@media (max-width: 760px) { .two-col { grid-template-columns: 1fr; } }
.card-title { margin: 0 0 16px; font-size: 16px; color: #101828; }
.card-head { display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px; }
.card-head h3 { margin: 0; font-size: 16px; }
.link-btn { background: none; border: none; color: #2563eb; cursor: pointer; font-size: 13px; padding: 0; }
.link-btn:hover { text-decoration: underline; }

/* 环形进度 */
.progress-body { display: flex; align-items: center; gap: 20px; }
.ring-num { font-size: 26px; font-weight: 800; fill: #101828; }
.ring-sub { font-size: 13px; fill: #98a2b3; }
.progress-info { flex: 1; }
.progress-hint { color: #667085; font-size: 13px; margin: 0 0 6px; }
.progress-pct { font-size: 30px; font-weight: 800; color: #2563eb; margin: 0; }
.progress-tip { color: #98a2b3; font-size: 12px; margin: 6px 0 0; }

/* 最近提交 */
.recent-list { list-style: none; margin: 0; padding: 0; }
.recent-item { display: flex; align-items: center; gap: 10px; padding: 10px 0; border-bottom: 1px solid #f2f4f7; cursor: pointer; }
.recent-item:last-child { border-bottom: none; }
.recent-item:hover { background: #f9fafb; }
.dot { width: 8px; height: 8px; border-radius: 50%; flex-shrink: 0; }
.recent-main { flex: 1; min-width: 0; display: flex; flex-direction: column; }
.recent-title { font-size: 13px; color: #101828; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.recent-meta { font-size: 11px; color: #98a2b3; margin-top: 2px; }
.recent-time { font-size: 11px; flex-shrink: 0; }
.empty-tip { color: #98a2b3; font-size: 13px; text-align: center; padding: 24px 0; }

/* 收藏 */
.fav-scroll { display: flex; gap: 12px; overflow-x: auto; padding-bottom: 6px; }
.fav-card { min-width: 220px; border: 1px solid #eaecf0; border-radius: 10px; padding: 14px; cursor: pointer; transition: border-color .15s, box-shadow .15s; flex-shrink: 0; }
.fav-card:hover { border-color: #2563eb; box-shadow: 0 2px 8px rgba(37,99,235,.12); }
.fav-card-hd { display: flex; justify-content: space-between; align-items: center; gap: 8px; margin-bottom: 8px; }
.fav-card-hd b { font-size: 13px; color: #101828; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.diff { font-size: 11px; padding: 2px 8px; border-radius: 6px; font-weight: 600; flex-shrink: 0; }
.diff-EASY { background: #e6f7ed; color: #1a9e4f; }
.diff-MEDIUM { background: #fff7e6; color: #b54708; }
.diff-HARD { background: #fdeaea; color: #d92d20; }
.fav-tags { display: flex; flex-wrap: wrap; gap: 5px; min-height: 18px; }
.tag-gray { font-size: 11px; padding: 1px 7px; border-radius: 5px; background: #f0f2f5; color: #475467; }
.text-muted { color: #98a2b3; }
</style>
