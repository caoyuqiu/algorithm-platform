<script setup lang="ts">
import { computed, onMounted, reactive, ref } from "vue";
import AppLayout from "../layouts/AppLayout.vue";
import {
  createContest,
  deleteContest,
  fetchAdminContest,
  fetchAdminContests,
  publishContest,
  updateContest
} from "../api/contests";
import type { ContestStatus, ContestSummary, ContestUpsertPayload } from "../api/contests";
import { fetchProblems } from "../api/problems";
import type { ProblemSummary } from "../api/types";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();

const items = ref<ContestSummary[]>([]);
const total = ref(0);
const page = ref(1);
const size = 20;
const loading = ref(false);
const listError = ref("");

const showForm = ref(false);
const editingId = ref<number | null>(null);
const form = reactive({ title: "", description: "", startAt: "", endAt: "" });
const selected = ref<{ problemNo: number; title: string; difficulty: string }[]>([]);
const keyword = ref("");
const searchResults = ref<ProblemSummary[]>([]);
const searching = ref(false);
const saving = ref(false);
const formError = ref("");

const isAdmin = computed(() => auth.user?.role === "ADMIN");
const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size)));
const formTitle = computed(() => (editingId.value ? "编辑比赛" : "新建比赛"));

const statusMeta: Record<ContestStatus, { text: string; cls: string }> = {
  DRAFT: { text: "草稿", cls: "cs-draft" },
  UPCOMING: { text: "即将开始", cls: "cs-upcoming" },
  RUNNING: { text: "进行中", cls: "cs-running" },
  ENDED: { text: "已结束", cls: "cs-ended" }
};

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

function labelFor(index: number) {
  return index < 26 ? String.fromCharCode(65 + index) : `A${index - 25}`;
}

function difficultyLabel(value: string) {
  if (value === "EASY") return "简单";
  if (value === "MEDIUM") return "中等";
  return "困难";
}

function resetForm() {
  editingId.value = null;
  form.title = "";
  form.description = "";
  form.startAt = "";
  form.endAt = "";
  selected.value = [];
  keyword.value = "";
  searchResults.value = [];
  formError.value = "";
}

function openCreate() {
  resetForm();
  showForm.value = true;
}

async function openEdit(item: ContestSummary) {
  resetForm();
  try {
    const detail = await fetchAdminContest(item.id);
    editingId.value = detail.id;
    form.title = detail.title;
    form.description = detail.description || "";
    form.startAt = detail.startAt.slice(0, 16);
    form.endAt = detail.endAt.slice(0, 16);
    selected.value = detail.problems
      .filter((problem) => problem.problemNo != null)
      .map((problem) => ({
        problemNo: problem.problemNo as number,
        title: problem.title || "",
        difficulty: problem.difficulty || ""
      }));
    showForm.value = true;
  } catch (ex) {
    listError.value = ex instanceof ApiError ? ex.message : "比赛详情加载失败";
  }
}

function closeForm() {
  showForm.value = false;
  resetForm();
}

async function searchProblems() {
  searching.value = true;
  try {
    const data = await fetchProblems({ page: 1, size: 20, keyword: keyword.value });
    searchResults.value = data.items.filter(
      (problem) => !selected.value.some((item) => item.problemNo === problem.problemNo)
    );
  } catch {
    searchResults.value = [];
  } finally {
    searching.value = false;
  }
}

function selectProblem(problem: ProblemSummary) {
  if (selected.value.some((item) => item.problemNo === problem.problemNo)) return;
  selected.value.push({
    problemNo: problem.problemNo,
    title: problem.title,
    difficulty: problem.difficulty
  });
  searchResults.value = searchResults.value.filter((item) => item.problemNo !== problem.problemNo);
}

function removeSelected(index: number) {
  selected.value.splice(index, 1);
}

function moveSelected(index: number, delta: number) {
  const target = index + delta;
  if (target < 0 || target >= selected.value.length) return;
  const [item] = selected.value.splice(index, 1);
  selected.value.splice(target, 0, item);
}

async function save() {
  if (saving.value) return;
  formError.value = "";
  if (!form.title.trim()) {
    formError.value = "请填写比赛标题";
    return;
  }
  if (!form.startAt || !form.endAt) {
    formError.value = "请选择比赛开始与结束时间";
    return;
  }
  if (new Date(form.endAt).getTime() <= new Date(form.startAt).getTime()) {
    formError.value = "结束时间必须晚于开始时间";
    return;
  }
  if (!selected.value.length) {
    formError.value = "请至少为比赛选择一道题目";
    return;
  }
  const payload: ContestUpsertPayload = {
    title: form.title.trim(),
    description: form.description.trim() || null,
    startAt: form.startAt,
    endAt: form.endAt,
    problemNos: selected.value.map((item) => item.problemNo)
  };
  saving.value = true;
  try {
    if (editingId.value) {
      await updateContest(editingId.value, payload);
    } else {
      await createContest(payload);
    }
    closeForm();
    await load(1);
  } catch (ex) {
    formError.value = ex instanceof ApiError ? ex.message : "保存失败，请检查后端";
  } finally {
    saving.value = false;
  }
}

async function togglePublish(item: ContestSummary) {
  const published = item.status === "DRAFT";
  try {
    await publishContest(item.id, published);
    await load(page.value);
  } catch (ex) {
    listError.value = ex instanceof ApiError ? ex.message : "操作失败";
  }
}

async function removeContest(item: ContestSummary) {
  if (!window.confirm(`确定删除比赛「${item.title}」吗？报名与赛题关联会一并删除。`)) return;
  try {
    await deleteContest(item.id);
    await load(page.value);
  } catch (ex) {
    listError.value = ex instanceof ApiError ? ex.message : "删除失败";
  }
}

async function load(target = page.value) {
  loading.value = true;
  listError.value = "";
  try {
    const data = await fetchAdminContests(target, size);
    items.value = data.items;
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    listError.value = ex instanceof ApiError ? ex.message : "比赛列表加载失败";
  } finally {
    loading.value = false;
  }
}

function go(target: number) {
  if (target < 1 || target > totalPages.value || target === page.value) return;
  load(target);
}

onMounted(async () => {
  if (!auth.user) {
    try {
      await auth.fetchMe();
    } catch {
      /* 未登录时由路由守卫处理 */
    }
  }
  if (isAdmin.value) {
    await load(1);
  }
});
</script>

<template>
  <AppLayout>
    <main class="container list-page">
      <div class="list-head">
        <div>
          <h1>比赛管理</h1>
          <p>创建比赛、选择赛题并发布给用户；榜单按 ACM 罚时实时计算。</p>
        </div>
        <div class="head-actions">
          <router-link class="btn btn-ghost btn-sm" to="/contests">比赛列表</router-link>
          <button v-if="isAdmin" class="btn btn-primary btn-sm" type="button" @click="openCreate">新建比赛</button>
        </div>
      </div>

      <div v-if="!isAdmin" class="empty">
        <p>只有管理员可以进入比赛管理。</p>
        <router-link class="btn btn-ghost btn-sm" to="/contests">返回比赛列表</router-link>
      </div>

      <template v-else>
        <section v-if="showForm" class="card admin-form">
          <div class="form-head">
            <h2>{{ formTitle }}</h2>
            <button class="btn btn-ghost btn-sm" type="button" @click="closeForm">取消</button>
          </div>

          <div v-if="formError" class="form-error">{{ formError }}</div>

          <div class="form-grid">
            <label class="field span-2">
              <span>比赛标题</span>
              <input v-model="form.title" class="input" maxlength="120" placeholder="例如：2026 春季周赛 #1" />
            </label>
            <label class="field">
              <span>开始时间</span>
              <input v-model="form.startAt" class="input" type="datetime-local" />
            </label>
            <label class="field">
              <span>结束时间</span>
              <input v-model="form.endAt" class="input" type="datetime-local" />
            </label>
            <label class="field span-2">
              <span>比赛说明</span>
              <textarea v-model="form.description" class="input" rows="3" maxlength="5000" placeholder="赛制、注意事项等（可选）"></textarea>
            </label>
          </div>

          <div class="picker">
            <div class="picker-head">
              <h3>赛题（{{ selected.length }} 道）</h3>
              <div class="picker-search">
                <input
                  v-model="keyword"
                  class="input"
                  placeholder="搜索题库，按标题关键字"
                  @keyup.enter="searchProblems"
                />
                <button class="btn btn-ghost btn-sm" type="button" :disabled="searching" @click="searchProblems">
                  {{ searching ? "搜索中…" : "搜索" }}
                </button>
              </div>
            </div>

            <div v-if="searchResults.length" class="search-results">
              <div v-for="problem in searchResults" :key="problem.problemNo" class="search-item">
                <span class="search-no">#{{ problem.problemNo }}</span>
                <span class="search-title">{{ problem.title }}</span>
                <span class="badge badge-gray">{{ difficultyLabel(problem.difficulty) }}</span>
                <button class="btn btn-ghost btn-sm" type="button" @click="selectProblem(problem)">加入</button>
              </div>
            </div>
            <p v-else class="text-muted text-xs picker-tip">搜索题目并点击「加入」，赛题顺序即赛内题号 A、B、C…</p>

            <div v-if="selected.length" class="table-wrap selected-table">
              <table class="table">
                <thead>
                  <tr>
                    <th style="width: 70px">题号</th>
                    <th>题目</th>
                    <th style="width: 90px">难度</th>
                    <th style="width: 160px">调整</th>
                  </tr>
                </thead>
                <tbody>
                  <tr v-for="(item, index) in selected" :key="item.problemNo">
                    <td><b>{{ labelFor(index) }}</b></td>
                    <td>#{{ item.problemNo }} {{ item.title }}</td>
                    <td>{{ difficultyLabel(item.difficulty) }}</td>
                    <td>
                      <div class="row-actions">
                        <button class="btn btn-ghost btn-xs" type="button" :disabled="index === 0" @click="moveSelected(index, -1)">上移</button>
                        <button class="btn btn-ghost btn-xs" type="button" :disabled="index === selected.length - 1" @click="moveSelected(index, 1)">下移</button>
                        <button class="btn btn-ghost btn-xs danger" type="button" @click="removeSelected(index)">移除</button>
                      </div>
                    </td>
                  </tr>
                </tbody>
              </table>
            </div>
          </div>

          <div class="form-foot">
            <button class="btn btn-ghost btn-sm" type="button" @click="closeForm">取消</button>
            <button class="btn btn-primary btn-sm" type="button" :disabled="saving" @click="save">
              {{ saving ? "保存中…" : "保存比赛" }}
            </button>
          </div>
        </section>

        <div v-if="listError" class="form-error">{{ listError }}</div>

        <div class="card">
          <div class="admin-table-head">
            <h2>全部比赛</h2>
            <span class="text-muted text-xs">共 {{ total }} 场</span>
          </div>
          <div v-if="loading" class="empty"><p>加载中…</p></div>
          <div v-else-if="!items.length" class="empty"><p>还没有比赛，点击「新建比赛」开始。</p></div>
          <div v-else class="table-wrap">
            <table class="table">
              <thead>
                <tr>
                  <th>标题</th>
                  <th style="width: 96px">状态</th>
                  <th style="width: 230px">比赛时间</th>
                  <th style="width: 80px">题数</th>
                  <th style="width: 90px">报名</th>
                  <th style="width: 220px">操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="item in items" :key="item.id">
                  <td>
                    <router-link class="admin-title" :to="`/contests/${item.id}`">{{ item.title }}</router-link>
                  </td>
                  <td>
                    <span class="contest-status" :class="statusMeta[item.status].cls">
                      {{ statusMeta[item.status].text }}
                    </span>
                  </td>
                  <td class="text-muted">{{ fmtTime(item.startAt) }} — {{ fmtTime(item.endAt) }}</td>
                  <td>{{ item.problemCount }}</td>
                  <td>{{ item.registeredCount }}</td>
                  <td>
                    <div class="row-actions">
                      <button class="btn btn-ghost btn-xs" type="button" @click="openEdit(item)">编辑</button>
                      <button class="btn btn-ghost btn-xs" type="button" @click="togglePublish(item)">
                        {{ item.status === "DRAFT" ? "发布" : "撤回" }}
                      </button>
                      <button class="btn btn-ghost btn-xs danger" type="button" @click="removeContest(item)">删除</button>
                    </div>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
          <div v-if="items.length" class="list-foot">
            <span>第 {{ page }} / {{ totalPages }} 页</span>
            <span class="list-pager">
              <button class="page-btn" type="button" :disabled="page <= 1" @click="go(page - 1)">上一页</button>
              <button class="page-btn" type="button" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
            </span>
          </div>
        </div>
      </template>
    </main>
  </AppLayout>
</template>

<style scoped>
.head-actions { display: flex; gap: 8px; }
.admin-form { padding: 20px 22px; margin-bottom: 18px; }
.form-head { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
.form-head h2 { font-size: 16px; color: #101828; }
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}
.form-grid .field span { font-size: 12.5px; color: #475467; font-weight: 600; }
.form-grid .span-2 { grid-column: span 2; }
.picker { margin-top: 18px; padding-top: 16px; border-top: 1px solid #f2f4f7; }
.picker-head { display: flex; align-items: center; justify-content: space-between; gap: 16px; margin-bottom: 10px; }
.picker-head h3 { font-size: 14px; color: #101828; }
.picker-search { display: flex; gap: 8px; min-width: 340px; }
.picker-search .input { flex: 1; }
.search-results {
  display: flex;
  flex-direction: column;
  border: 1px solid #eaecf0;
  border-radius: 10px;
  max-height: 220px;
  overflow-y: auto;
}
.search-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 12px;
  border-bottom: 1px solid #f2f4f7;
  font-size: 13px;
}
.search-item:last-child { border-bottom: 0; }
.search-no { color: #98a2b3; width: 68px; }
.search-title { flex: 1; color: #101828; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
.picker-tip { margin-top: 8px; }
.selected-table { margin-top: 12px; border: 1px solid #eaecf0; border-radius: 10px; }
.form-foot { display: flex; justify-content: flex-end; gap: 10px; margin-top: 18px; }
.row-actions { display: flex; gap: 6px; flex-wrap: wrap; }
.btn-xs { padding: 2px 8px; font-size: 12px; }
.btn-xs.danger { color: #b42318; }
.admin-table-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 18px;
  border-bottom: 1px solid #f2f4f7;
}
.admin-table-head h2 { font-size: 15px; color: #101828; }
.admin-title { color: #101828; font-weight: 600; }
.admin-title:hover { color: #2563eb; text-decoration: underline; }
.contest-status {
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  white-space: nowrap;
}
.cs-running { color: #067647; background: #ecfdf3; border: 1px solid #abefc6; }
.cs-upcoming { color: #b54708; background: #fffaeb; border: 1px solid #fedf89; }
.cs-ended { color: #475467; background: #f2f4f7; border: 1px solid #eaecf0; }
.cs-draft { color: #6941c6; background: #f4f3ff; border: 1px solid #d9d6fe; }
@media (max-width: 900px) {
  .form-grid { grid-template-columns: 1fr; }
  .form-grid .span-2 { grid-column: span 1; }
  .picker-head { flex-direction: column; align-items: stretch; }
  .picker-search { min-width: 0; }
}
</style>
