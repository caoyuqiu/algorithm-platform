<script setup lang="ts">
import { computed, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { fetchRanking } from "../api/ranking";
import type { RankingItem, RankingType } from "../api/ranking";
import { ApiError } from "../api/http";
import { useAuthStore } from "../stores/auth";

const auth = useAuthStore();
const router = useRouter();

const type = ref<RankingType>("total");
const items = ref<RankingItem[]>([]);
const total = ref(0);
const page = ref(1);
const size = 50;
const loading = ref(false);
const error = ref("");

const tabs: { value: RankingType; label: string; hint: string }[] = [
  { value: "total", label: "总榜", hint: "按累计通过题目数排序" },
  { value: "weekly", label: "本周榜", hint: "最近 7 天通过的不同题目数" }
];

const totalPages = computed(() => Math.max(1, Math.ceil(total.value / size)));
const podium = computed(() => (page.value === 1 ? items.value.slice(0, 3) : []));
const podiumOrder = computed(() => {
  const [first, second, third] = podium.value;
  return [second, first, third].filter(Boolean);
});
const rest = computed(() => (page.value === 1 ? items.value.slice(3) : items.value));

function initial(item: RankingItem) {
  return (item.nickname || item.username || "?").slice(0, 1).toUpperCase();
}

function isMe(item: RankingItem) {
  return auth.isLoggedIn && auth.user?.id === item.userId;
}

function openUser(item: RankingItem) {
  if (isMe(item)) {
    router.push("/profile");
  } else {
    router.push(`/users/${item.userId}`);
  }
}

async function load(target = page.value) {
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchRanking(type.value, target, size);
    items.value = data.items;
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = ex instanceof ApiError ? ex.message : "排行榜加载失败，请检查后端";
  } finally {
    loading.value = false;
  }
}

function switchType(next: RankingType) {
  if (type.value === next) return;
  type.value = next;
  load(1);
}

function go(target: number) {
  if (target < 1 || target > totalPages.value || target === page.value) return;
  load(target);
}

onMounted(() => load(1));
</script>

<template>
  <AppLayout>
    <main class="container list-page">
      <div class="list-head">
        <div>
          <h1>排名</h1>
          <p>共 {{ total }} 位用户上榜。通过题目数与提交次数都来自真实判题结果。</p>
        </div>
        <div class="list-stats">
          <span><b>{{ auth.user?.solvedCount ?? 0 }}</b>我的通过</span>
          <span><b>{{ auth.user?.acceptedCount ?? 0 }}</b>我的 AC</span>
        </div>
      </div>

      <div class="chip-row mb-16">
        <button
          v-for="tab in tabs"
          :key="tab.value"
          class="chip"
          :class="{ active: type === tab.value }"
          type="button"
          @click="switchType(tab.value)"
        >
          {{ tab.label }}
        </button>
        <span class="text-muted text-xs" style="align-self: center">
          {{ tabs.find((tab) => tab.value === type)?.hint }}
        </span>
      </div>

      <div v-if="error" class="form-error">{{ error }}</div>

      <div v-if="podium.length" class="rank-podium">
        <div
          v-for="item in podiumOrder"
          :key="item.userId"
          class="podium clickable"
          :class="`p${item.rank}`"
          :title="`查看 ${item.nickname} 的主页`"
          @click="openUser(item)"
        >
          <span class="podium-place">{{ item.rank }}</span>
          <span class="avatar">{{ initial(item) }}</span>
          <b>{{ item.nickname }}</b>
          <span class="podium-school">@{{ item.username }}</span>
          <span class="podium-score">{{ item.solvedCount }} 题</span>
        </div>
      </div>

      <div class="card rank-table-card">
        <div class="rank-table-hd">
          <h2>{{ type === "total" ? "总榜" : "本周榜" }}</h2>
          <span>通过题数 / AC 次数 / 提交次数</span>
        </div>
        <div class="table-wrap">
          <table class="table rank-table">
            <thead>
              <tr>
                <th class="rank-no">名次</th>
                <th>用户</th>
                <th style="width: 110px">通过题目</th>
                <th style="width: 110px">AC 次数</th>
                <th style="width: 110px">提交次数</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in rest" :key="item.userId" :class="{ 'is-me': isMe(item) }">
                <td class="rank-no">{{ item.rank }}</td>
                <td>
                  <div class="rank-user clickable" :title="`查看 ${item.nickname} 的主页`" @click="openUser(item)">
                    <span class="avatar">{{ initial(item) }}</span>
                    <div>
                      <b>{{ item.nickname }}</b>
                      <small>@{{ item.username }}</small>
                    </div>
                  </div>
                </td>
                <td class="rank-strong">{{ item.solvedCount }}</td>
                <td>{{ item.acceptedCount }}</td>
                <td>{{ item.submitCount }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div v-if="loading" class="empty"><p>加载中…</p></div>
        <div v-else-if="!items.length" class="empty"><p>还没有上榜记录</p></div>

        <div class="list-foot">
          <span>共 {{ total }} 人</span>
          <span class="list-pager">
            <button class="page-btn" type="button" :disabled="page <= 1" @click="go(page - 1)">上一页</button>
            <b>{{ page }} / {{ totalPages }}</b>
            <button class="page-btn" type="button" :disabled="page >= totalPages" @click="go(page + 1)">下一页</button>
          </span>
        </div>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.podium.clickable,
.rank-user.clickable { cursor: pointer; }
.rank-user.clickable:hover b { color: #2563eb; text-decoration: underline; }
</style>
