<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { ApiError } from "../api/http";
import { fetchCommunityPosts } from "../api/community";
import type { PostSort, PostSummary, PostType } from "../api/community";

const router = useRouter();

const typeFilter = ref<PostType | "">("");
const sort = ref<PostSort>("new");
const keyword = ref("");
const draftKeyword = ref("");
const items = ref<PostSummary[]>([]);
const total = ref(0);
const page = ref(1);
const size = 12;
const loading = ref(false);
const error = ref("");

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size)));

const languageLabels: Record<string, string> = {
  CPP: "C++17",
  C: "C17",
  JAVA: "Java 17",
  PYTHON: "Python 3.12"
};

function langLabel(language: string | null) {
  if (!language) return "";
  return languageLabels[language] || language;
}

function errorText(ex: unknown, fallback: string) {
  return ex instanceof ApiError ? ex.message : fallback;
}

function fmtDate(value: string) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const diff = (Date.now() - date.getTime()) / 1000;
  if (diff < 60) return "刚刚";
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 7) return `${Math.floor(diff / 86400)} 天前`;
  return value.replace("T", " ").slice(0, 16);
}

function initial(post: PostSummary) {
  return (post.author?.nickname || post.author?.username || "?").slice(0, 1).toUpperCase();
}

async function load(reset = true, targetPage = 1) {
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchCommunityPosts({
      type: typeFilter.value,
      sort: sort.value,
      keyword: keyword.value,
      page: reset ? 1 : targetPage,
      size
    });
    items.value = reset ? data.items : [...items.value, ...data.items];
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = errorText(ex, "社区内容加载失败");
  } finally {
    loading.value = false;
  }
}

function switchType(next: PostType | "") {
  if (typeFilter.value === next) return;
  typeFilter.value = next;
  load(true);
}

function switchSort(next: PostSort) {
  if (sort.value === next) return;
  sort.value = next;
  load(true);
}

function search() {
  keyword.value = draftKeyword.value.trim();
  load(true);
}

function clearSearch() {
  draftKeyword.value = "";
  keyword.value = "";
  load(true);
}

function loadMore() {
  if (loading.value || items.value.length >= total.value) return;
  load(false, page.value + 1);
}

function openPost(post: PostSummary) {
  if (!post.problemNo) return;
  const tab = post.type === "SOLUTION" ? "solutions" : "discussions";
  router.push(`/problems/${post.problemNo}?tab=${tab}&post=${post.id}`);
}

onMounted(() => load(true));
</script>

<template>
  <AppLayout>
    <main class="container cm-page">
      <section class="cm-hero">
        <div class="cm-hero-text">
          <h1>社区</h1>
          <p>全站题解与讨论，按时间或热度发现大家的高质量分享</p>
        </div>
        <div class="cm-search">
          <input
            v-model="draftKeyword"
            class="cm-search-input"
            maxlength="60"
            placeholder="搜索标题或正文关键词…"
            @keyup.enter="search"
          />
          <button class="btn btn-primary btn-sm" type="button" @click="search">搜索</button>
          <button v-if="keyword" class="btn btn-ghost btn-sm" type="button" @click="clearSearch">清除</button>
        </div>
      </section>

      <div class="cm-toolbar">
        <div class="cm-tabs">
          <button type="button" :class="{ active: typeFilter === '' }" @click="switchType('')">全部</button>
          <button type="button" :class="{ active: typeFilter === 'SOLUTION' }" @click="switchType('SOLUTION')">题解</button>
          <button type="button" :class="{ active: typeFilter === 'DISCUSSION' }" @click="switchType('DISCUSSION')">讨论</button>
        </div>
        <div class="cm-sort">
          <button type="button" :class="{ active: sort === 'new' }" @click="switchSort('new')">最新</button>
          <button type="button" :class="{ active: sort === 'hot' }" @click="switchSort('hot')">最热</button>
        </div>
      </div>

      <div v-if="error" class="form-error">{{ error }}</div>

      <div v-if="keyword" class="cm-keyword-tip">
        搜索「{{ keyword }}」共 {{ total }} 条结果
      </div>

      <div v-if="loading && !items.length" class="cm-empty">加载中…</div>
      <div v-else-if="!items.length" class="cm-empty">
        {{ keyword ? "没有找到匹配的内容，换个关键词试试" : "还没有内容，去题目下发第一条题解或讨论吧" }}
      </div>
      <div v-else class="cm-list">
        <article v-for="post in items" :key="post.id" class="cm-item" @click="openPost(post)">
          <div class="cm-item-head">
            <span class="cm-type" :class="post.type === 'SOLUTION' ? 'solution' : 'discussion'">
              {{ post.type === "SOLUTION" ? "题解" : "讨论" }}
            </span>
            <span v-if="post.pinned" class="cm-badge blue">置顶</span>
            <span v-if="post.featured" class="cm-badge amber">精选</span>
            <h3 class="cm-item-title">{{ post.title }}</h3>
            <span v-if="post.language" class="cm-lang">{{ langLabel(post.language) }}</span>
          </div>
          <p class="cm-excerpt">{{ post.excerpt || "（无摘要）" }}</p>
          <div class="cm-meta">
            <span v-if="post.problemNo" class="cm-problem">#{{ post.problemNo }} {{ post.problemTitle || "" }}</span>
            <span class="cm-author">
              <span class="cm-avatar">{{ initial(post) }}</span>
              {{ post.author.nickname }}
            </span>
            <span>{{ fmtDate(post.createdAt) }}</span>
            <span class="cm-stats">
              <span>👍 {{ post.likeCount }}</span>
              <span>💬 {{ post.commentCount }}</span>
              <span>👁 {{ post.viewCount }}</span>
            </span>
          </div>
        </article>
      </div>

      <div class="cm-foot">
        <span class="cm-foot-count">共 {{ total }} 条</span>
        <button
          v-if="items.length < total"
          class="btn btn-ghost btn-sm"
          type="button"
          :disabled="loading"
          @click="loadMore"
        >
          {{ loading ? "加载中…" : `加载更多（${items.length}/${total}）` }}
        </button>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.cm-page { padding: 28px 0 64px; max-width: 980px; }
.cm-hero { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 16px; }
.cm-hero h1 { margin: 0; font-size: 24px; color: #101828; letter-spacing: -.02em; }
.cm-hero p { margin: 6px 0 0; font-size: 12.5px; color: #98a2b3; }
.cm-search { display: flex; align-items: center; gap: 8px; }
.cm-search-input { width: 260px; height: 34px; padding: 0 12px; border: 1px solid #d0d5dd; border-radius: 8px; font-size: 13px; color: #101828; outline: none; }
.cm-search-input:focus { border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37, 99, 235, .12); }

.cm-toolbar { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; padding: 10px 14px; background: #fff; border: 1px solid #eaecf0; border-radius: 12px; margin-bottom: 14px; }
.cm-tabs { display: inline-flex; gap: 4px; }
.cm-tabs button, .cm-sort button { border: none; background: #f2f4f7; color: #475467; font-size: 12.5px; padding: 5px 14px; border-radius: 7px; cursor: pointer; }
.cm-tabs button.active { background: #2563eb; color: #fff; font-weight: 600; }
.cm-sort { display: inline-flex; gap: 4px; }
.cm-sort button.active { background: #eff4ff; color: #2563eb; font-weight: 600; }

.cm-keyword-tip { font-size: 12.5px; color: #667085; margin-bottom: 10px; }

.cm-list { display: flex; flex-direction: column; gap: 10px; }
.cm-item { background: #fff; border: 1px solid #eaecf0; border-radius: 12px; padding: 16px 18px; cursor: pointer; transition: border-color .15s, box-shadow .15s; }
.cm-item:hover { border-color: #bfdbfe; box-shadow: 0 2px 10px rgba(37, 99, 235, .08); }
.cm-item-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.cm-type { font-size: 11px; font-weight: 700; padding: 1px 8px; border-radius: 5px; flex: none; }
.cm-type.solution { background: #eff4ff; color: #2563eb; }
.cm-type.discussion { background: #ecfdf3; color: #039855; }
.cm-badge { font-size: 10.5px; padding: 1px 7px; border-radius: 5px; font-weight: 600; flex: none; }
.cm-badge.blue { background: #eff4ff; color: #2563eb; }
.cm-badge.amber { background: #fff7e6; color: #b54708; }
.cm-item-title { margin: 0; font-size: 15.5px; font-weight: 650; color: #101828; line-height: 1.45; }
.cm-lang { margin-left: auto; font-size: 11px; color: #667085; background: #f2f4f7; border-radius: 5px; padding: 1px 7px; }
.cm-excerpt { margin: 8px 0 10px; font-size: 13px; color: #667085; line-height: 1.65; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.cm-meta { display: flex; align-items: center; gap: 14px; flex-wrap: wrap; font-size: 12px; color: #98a2b3; }
.cm-problem { color: #475467; background: #f9fafb; border: 1px solid #eaecf0; border-radius: 6px; padding: 1px 8px; max-width: 320px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.cm-author { display: inline-flex; align-items: center; gap: 6px; color: #475467; font-weight: 500; }
.cm-avatar { width: 22px; height: 22px; border-radius: 50%; background: linear-gradient(135deg, #dbeafe, #bfdbfe); color: #2563eb; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; }
.cm-stats { margin-left: auto; display: flex; gap: 12px; }

.cm-empty { padding: 64px 0; text-align: center; color: #98a2b3; font-size: 13px; background: #fff; border: 1px dashed #eaecf0; border-radius: 12px; }
.cm-foot { display: flex; align-items: center; justify-content: space-between; gap: 12px; padding: 14px 2px 0; }
.cm-foot-count { font-size: 12px; color: #98a2b3; }

@media (max-width: 760px) {
  .cm-search { width: 100%; }
  .cm-search-input { flex: 1; width: auto; }
  .cm-stats { width: 100%; margin-left: 0; }
}
</style>
