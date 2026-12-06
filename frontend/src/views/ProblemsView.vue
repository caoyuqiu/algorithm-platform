<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { fetchProblemCategories, fetchProblems, fetchRandomProblem } from "../api/problems";
import type { CategoryNode, ProblemSummary } from "../api/types";
import { ApiError } from "../api/http";
import { recentRandomProblemNos, rememberRandomProblemNo } from "../utils/random";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const auth = useAuthStore();

const items = ref<ProblemSummary[]>([]);
const categories = ref<CategoryNode[]>([]);
const total = ref(0);
const page = ref(1);
const size = 20;
const keyword = ref("");
const difficulty = ref("");
const category = ref("");
const subcategory = ref("");
const loading = ref(false);
const error = ref("");
const expanded = ref<Set<string>>(new Set());
const rootExpanded = ref(false);
const pageInput = ref("");
const rolling = ref(false);

function isExpanded(name: string) {
  return expanded.value.has(name);
}

function toggleExpanded(name: string) {
  const next = new Set(expanded.value);
  if (next.has(name)) {
    next.delete(name);
  } else {
    next.add(name);
  }
  expanded.value = next;
}

const difficulties = [
  { value: "", label: "全部" },
  { value: "EASY", label: "简单" },
  { value: "MEDIUM", label: "中等" },
  { value: "HARD", label: "困难" }
];

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size)));
const categoryTotal = computed(() =>
  categories.value.reduce((sum, node) => sum + node.count, 0)
);
const activeLabel = computed(() => {
  if (!category.value) return "";
  return subcategory.value ? `${category.value} / ${subcategory.value}` : category.value;
});

function difficultyLabel(value: string) {
  return difficulties.find((item) => item.value === value)?.label || value;
}

function difficultyClass(value: string) {
  if (value === "EASY") return "badge-green";
  if (value === "MEDIUM") return "badge-amber";
  return "badge-red";
}

async function load(target = page.value) {
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchProblems({
      page: target,
      size,
      keyword: keyword.value,
      difficulty: difficulty.value,
      category: category.value,
      subcategory: subcategory.value
    });
    items.value = data.items;
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "题库加载失败，请检查后端";
  } finally {
    loading.value = false;
  }
}

async function loadCategories() {
  try {
    categories.value = await fetchProblemCategories();
  } catch {
    categories.value = [];
  }
}

function applyFilters() {
  load(1);
}

function setDifficulty(value: string) {
  difficulty.value = value;
  load(1);
}

function selectAll() {
  category.value = "";
  subcategory.value = "";
  rootExpanded.value = !rootExpanded.value;
  if (!rootExpanded.value) {
    expanded.value = new Set();
  }
  load(1);
}

function selectCategory(name: string) {
  category.value = name;
  subcategory.value = "";
  toggleExpanded(name);
  load(1);
}

function selectSubcategory(parent: string, child: string) {
  category.value = parent;
  subcategory.value = child;
  const next = new Set(expanded.value);
  next.add(parent);
  expanded.value = next;
  load(1);
}

function openProblem(problem: ProblemSummary) {
  router.push(`/problems/${problem.problemNo}`);
}

function go(target: number) {
  if (target < 1 || target > totalPages.value || target === page.value) return;
  load(target);
}

function jumpToPage() {
  const raw = pageInput.value.trim();
  if (!raw) return;
  pageInput.value = "";
  const target = Number(raw);
  if (!Number.isInteger(target) || target < 1 || target > totalPages.value) {
    error.value = `页码需在 1 ~ ${totalPages.value} 之间`;
    return;
  }
  go(target);
}

function clearPageInput() {
  pageInput.value = "";
}

function randomPage() {
  if (totalPages.value <= 1) return;
  let target = 1 + Math.floor(Math.random() * totalPages.value);
  if (target === page.value) {
    target = (target % totalPages.value) + 1;
  }
  load(target);
}

async function randomProblem() {
  if (rolling.value) return;
  rolling.value = true;
  error.value = "";
  try {
    const problem = await fetchRandomProblem({
      keyword: keyword.value,
      difficulty: difficulty.value,
      category: category.value,
      subcategory: subcategory.value,
      exclude: recentRandomProblemNos()
    });
    rememberRandomProblemNo(problem.problemNo);
    await router.push(`/problems/${problem.problemNo}`);
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "随机一题失败，请稍后重试";
  } finally {
    rolling.value = false;
  }
}

onMounted(() => {
  loadCategories();
  load(1);
});
</script>

<template>
  <AppLayout>
    <main class="container list-page">
      <div class="list-head">
        <div>
          <h1>题库</h1>
          <p>按分类和难度筛选题目，共 {{ categoryTotal || total }} 道已发布题目。</p>
        </div>
        <div class="list-stats">
          <span><b>{{ total }}</b>当前列表</span>
          <template v-if="auth.isLoggedIn">
            <span><b>{{ auth.user?.solvedCount ?? 0 }}</b>已通过</span>
            <span><b>{{ auth.user?.submitCount ?? 0 }}</b>总提交</span>
          </template>
          <span v-else class="list-login-hint"><router-link to="/login">登录</router-link>后记录进度</span>
        </div>
      </div>

      <div class="catalog">
        <aside class="card catalog-side">
          <div class="catalog-title">题目分类</div>
          <button
            class="cat-all"
            :class="{ active: !category && !subcategory }"
            type="button"
            @click="selectAll"
          >
            <span class="cat-label">
              <span class="cat-arrow" :class="{ open: rootExpanded }">▸</span>
              全部题目
            </span>
            <span class="cat-count">{{ categoryTotal }}</span>
          </button>

          <template v-if="rootExpanded">
          <div v-for="parent in categories" :key="parent.name" class="cat-group">
            <button
              class="cat-parent"
              :class="{ active: category === parent.name && !subcategory }"
              type="button"
              @click="selectCategory(parent.name)"
            >
              <span class="cat-label">
                <span class="cat-arrow" :class="{ open: isExpanded(parent.name) }">▸</span>
                {{ parent.name }}
              </span>
              <span class="cat-count">{{ parent.count }}</span>
            </button>
            <div v-show="isExpanded(parent.name)" class="cat-children">
              <button
                v-for="child in parent.children"
                :key="child.name"
                class="cat-child"
                :class="{ active: category === parent.name && subcategory === child.name }"
                type="button"
                @click="selectSubcategory(parent.name, child.name)"
              >
                <span>{{ child.name }}</span>
                <span class="cat-count">{{ child.count }}</span>
              </button>
            </div>
          </div>
          </template>

          <div v-if="!categories.length" class="cat-empty">暂无分类数据</div>
        </aside>

        <div class="catalog-main">
          <div class="card filter-card">
            <div class="search-box">
              <input
                v-model="keyword"
                class="input"
                placeholder="搜索标题关键词…"
                @keyup.enter="applyFilters"
              />
            </div>
            <div class="filter-group">
              <span class="filter-label">难度</span>
              <button
                v-for="item in difficulties"
                :key="item.value"
                class="chip"
                :class="{ active: difficulty === item.value }"
                type="button"
                @click="setDifficulty(item.value)"
              >
                {{ item.label }}
              </button>
            </div>
            <button class="btn btn-ghost btn-sm" type="button" @click="applyFilters">刷新</button>
          </div>

          <div v-if="activeLabel" class="active-category">
            当前分类：<b>{{ activeLabel }}</b>
            <button class="link-btn" type="button" @click="selectAll">清除</button>
          </div>

          <div v-if="error" class="form-error mt-16">{{ error }}</div>

          <div class="card mt-16" style="overflow: hidden">
            <div class="table-wrap">
              <table class="table problem-table">
                <thead>
                  <tr>
                    <th style="width: 84px">编号</th>
                    <th>标题</th>
                    <th style="width: 90px">难度</th>
                    <th style="width: 240px">分类</th>
                    <th style="width: 200px">标签</th>
                    <th style="width: 90px">时限</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="problem in items" :key="problem.id" class="clickable-row" @click="openProblem(problem)">
                    <td class="p-no">#{{ problem.problemNo }}</td>
                    <td class="p-title">{{ problem.title }}</td>
                    <td>
                      <span class="badge" :class="difficultyClass(problem.difficulty)">
                        {{ difficultyLabel(problem.difficulty) }}
                      </span>
                    </td>
                    <td class="p-category">
                      <template v-if="problem.category">
                        {{ problem.category }}
                        <span v-if="problem.subcategory" class="p-category-sub">/ {{ problem.subcategory }}</span>
                      </template>
                      <span v-else class="text-muted text-xs">未分类</span>
                    </td>
                    <td>
                      <span v-for="tag in problem.tags" :key="tag" class="tag-mini">{{ tag }}</span>
                      <span v-if="!problem.tags.length" class="text-muted text-xs">-</span>
                    </td>
                    <td class="pass-rate">{{ problem.timeLimitMs }} ms</td>
                  </tr>
                </tbody>
              </table>
            </div>

            <div v-if="loading" class="empty"><p>加载中…</p></div>
            <div v-else-if="!items.length" class="empty"><p>没有符合条件的题目</p></div>

            <div class="list-foot">
              <span class="foot-summary">
                共 <b>{{ total }}</b> 题 · 第 {{ page }} / {{ totalPages }} 页
              </span>
              <div class="foot-actions">
                <button
                  class="btn-random"
                  type="button"
                  :disabled="rolling || !total"
                  :title="activeLabel ? `在「${activeLabel}」内随机抽一道题` : '从当前筛选结果中随机抽一道题'"
                  @click="randomProblem"
                >
                  <span class="dice">🎲</span>{{ rolling ? "抽取中…" : "随机一题" }}
                </button>
                <span class="page-jump">
                  <button class="page-btn" type="button" :disabled="page <= 1" @click="go(page - 1)">上一页</button>
                  <label class="jump-box" title="输入页码后按回车跳转">
                    <input
                      v-model="pageInput"
                      type="number"
                      min="1"
                      :max="totalPages"
                      inputmode="numeric"
                      :placeholder="String(page)"
                      @keyup.enter="jumpToPage"
                      @blur="clearPageInput"
                    />
                    <span>/ {{ totalPages }}</span>
                  </label>
                  <button class="page-btn" type="button" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
                  <button
                    class="page-dice"
                    type="button"
                    :disabled="totalPages <= 1"
                    title="随机跳到某一页"
                    @click="randomPage"
                  >🎲</button>
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.catalog {
  display: grid;
  grid-template-columns: 236px minmax(0, 1fr);
  gap: 16px;
  align-items: start;
}

.catalog-side {
  padding: 12px 10px;
  position: sticky;
  top: 76px;
  max-height: calc(100vh - 96px);
  overflow-y: auto;
}

.catalog-title {
  font-size: 12px;
  font-weight: 700;
  color: #6b7280;
  letter-spacing: 0.08em;
  padding: 4px 8px 10px;
}

.cat-all,
.cat-parent,
.cat-child {
  display: flex;
  align-items: center;
  justify-content: space-between;
  width: 100%;
  border: 0;
  background: transparent;
  cursor: pointer;
  color: #374151;
  text-align: left;
  border-radius: 6px;
  font-size: 13px;
}

.cat-all {
  padding: 8px 10px;
  font-weight: 650;
  margin-bottom: 4px;
}

.cat-parent {
  padding: 8px 10px;
  font-weight: 650;
}

.cat-child {
  padding: 6px 10px 6px 22px;
  font-size: 12.5px;
  color: #4b5563;
}

.cat-all:hover,
.cat-parent:hover,
.cat-child:hover {
  background: #f3f6fb;
  color: #2563eb;
}

.cat-all.active,
.cat-parent.active,
.cat-child.active {
  background: #e8f0fe;
  color: #1d4ed8;
}

.cat-count {
  font-family: var(--mono);
  font-size: 11px;
  color: #9ca3af;
  background: #f3f4f6;
  border-radius: 999px;
  padding: 1px 7px;
}

.cat-label {
  display: flex;
  align-items: center;
  gap: 4px;
  min-width: 0;
}

.cat-arrow {
  display: inline-block;
  width: 12px;
  font-size: 10px;
  color: #9ca3af;
  transition: transform 0.15s ease;
}

.cat-arrow.open {
  transform: rotate(90deg);
}

.cat-all.active .cat-count,
.cat-parent.active .cat-count,
.cat-child.active .cat-count {
  color: #1d4ed8;
  background: #dbeafe;
}

.cat-group {
  margin-top: 4px;
  padding-top: 4px;
  border-top: 1px dashed #eef1f5;
}

.cat-empty {
  padding: 18px 10px;
  font-size: 12px;
  color: #9ca3af;
  text-align: center;
}

.active-category {
  margin-top: 12px;
  font-size: 12.5px;
  color: #374151;
  display: flex;
  align-items: center;
  gap: 10px;
}

.active-category b {
  color: #1d4ed8;
}

.link-btn {
  border: 0;
  background: transparent;
  color: #2563eb;
  cursor: pointer;
  font-size: 12px;
  padding: 0;
}

.p-category {
  font-size: 12.5px;
  color: #374151;
}

.p-category-sub {
  color: #9ca3af;
}

@media (max-width: 900px) {
  .catalog {
    grid-template-columns: 1fr;
  }

  .catalog-side {
    position: static;
    max-height: none;
  }
}
</style>
