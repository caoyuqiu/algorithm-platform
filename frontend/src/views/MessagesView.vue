<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import AppLayout from "../layouts/AppLayout.vue";
import { ApiError } from "../api/http";
import {
  fetchNotifications,
  fetchUnreadCount,
  markAllNotificationsRead,
  markNotificationRead
} from "../api/notifications";
import type { NotificationItem } from "../api/notifications";

const router = useRouter();

const items = ref<NotificationItem[]>([]);
const total = ref(0);
const page = ref(1);
const size = 20;
const loading = ref(false);
const error = ref("");
const filter = ref<"all" | "unread">("all");
const unread = ref(0);
const marking = ref(false);

const typeMeta: Record<string, { icon: string; label: string; cls: string }> = {
  REPLY: { icon: "💬", label: "回复", cls: "reply" },
  POST_LIKE: { icon: "👍", label: "点赞", cls: "like" },
  COMMENT_LIKE: { icon: "❤️", label: "点赞", cls: "like" },
  CONTEST: { icon: "🏆", label: "比赛", cls: "contest" },
  CONTEST_REMINDER: { icon: "⏰", label: "开赛提醒", cls: "contest" },
  SYSTEM: { icon: "📢", label: "系统", cls: "system" }
};

function metaOf(type: string) {
  return typeMeta[type] || { icon: "🔔", label: "消息", cls: "system" };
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

async function load(reset = true) {
  loading.value = true;
  error.value = "";
  try {
    const data = await fetchNotifications(reset ? 1 : page.value + 1, size, filter.value === "unread");
    items.value = reset ? data.items : [...items.value, ...data.items];
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = errorText(ex, "消息加载失败");
  } finally {
    loading.value = false;
  }
}

async function refreshUnread() {
  try {
    unread.value = (await fetchUnreadCount()).unread;
  } catch {
    /* 未登录或网络异常时静默处理 */
  }
}

function switchFilter(next: "all" | "unread") {
  if (filter.value === next) return;
  filter.value = next;
  load(true);
}

async function open(item: NotificationItem) {
  if (!item.read) {
    item.read = true;
    unread.value = Math.max(0, unread.value - 1);
    markNotificationRead(item.id)
      .then(() => window.dispatchEvent(new Event("notifications:refresh")))
      .catch(() => undefined);
  }
  if (item.link) {
    router.push(item.link);
  }
}

async function readAll() {
  if (marking.value) return;
  marking.value = true;
  error.value = "";
  try {
    await markAllNotificationsRead();
    items.value.forEach((item) => {
      item.read = true;
    });
    unread.value = 0;
    window.dispatchEvent(new Event("notifications:refresh"));
    if (filter.value === "unread") {
      items.value = [];
      total.value = 0;
    }
  } catch (ex) {
    error.value = errorText(ex, "操作失败");
  } finally {
    marking.value = false;
  }
}

onMounted(() => {
  load(true);
  refreshUnread();
});
</script>

<template>
  <AppLayout hide-nav>
    <main class="container msg-page">
      <router-link class="back-link" to="/">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5" /><path d="m12 19-7-7 7-7" /></svg>
        返回首页
      </router-link>
      <div class="msg-head">
        <div>
          <h1>消息中心</h1>
          <p>回复、点赞与比赛公告都会出现在这里</p>
        </div>
        <div class="msg-head-actions">
          <div class="msg-tabs">
            <button type="button" :class="{ active: filter === 'all' }" @click="switchFilter('all')">全部</button>
            <button type="button" :class="{ active: filter === 'unread' }" @click="switchFilter('unread')">
              未读<span v-if="unread" class="msg-tab-count">{{ unread > 99 ? "99+" : unread }}</span>
            </button>
          </div>
          <button
            class="btn btn-ghost btn-sm"
            type="button"
            :disabled="marking || !unread"
            @click="readAll"
          >
            {{ marking ? "处理中…" : "全部已读" }}
          </button>
        </div>
      </div>

      <div v-if="error" class="form-error">{{ error }}</div>

      <div class="msg-card">
        <div v-if="loading && !items.length" class="msg-empty">加载中…</div>
        <div v-else-if="!items.length" class="msg-empty">
          {{ filter === "unread" ? "没有未读消息了" : "暂时没有消息，去题库逛逛吧" }}
        </div>
        <ul v-else class="msg-list">
          <li
            v-for="item in items"
            :key="item.id"
            class="msg-item"
            :class="{ unread: !item.read, clickable: !!item.link }"
            @click="open(item)"
          >
            <span class="msg-icon" :class="metaOf(item.type).cls">{{ metaOf(item.type).icon }}</span>
            <div class="msg-body">
              <div class="msg-title">
                <span v-if="!item.read" class="msg-dot"></span>
                {{ item.title }}
              </div>
              <p v-if="item.content" class="msg-content">{{ item.content }}</p>
              <div class="msg-meta">
                <span class="msg-type">{{ metaOf(item.type).label }}</span>
                <span>{{ fmtDate(item.createdAt) }}</span>
                <span v-if="item.link" class="msg-link">查看详情 →</span>
              </div>
            </div>
          </li>
        </ul>
        <div v-if="items.length < total" class="msg-more">
          <button class="btn btn-ghost btn-sm" type="button" :disabled="loading" @click="load(false)">
            {{ loading ? "加载中…" : `加载更多（${items.length}/${total}）` }}
          </button>
        </div>
      </div>
    </main>
  </AppLayout>
</template>

<style scoped>
.msg-page { padding: 28px 0 64px; max-width: 860px; }
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 18px;
  font-size: 13px;
  color: #6b7280;
  text-decoration: none;
}
.back-link:hover { color: #2563eb; }
.msg-head { display: flex; align-items: flex-end; justify-content: space-between; gap: 16px; flex-wrap: wrap; margin-bottom: 16px; }
.msg-head h1 { margin: 0; font-size: 22px; color: #101828; letter-spacing: -.01em; }
.msg-head p { margin: 5px 0 0; font-size: 12.5px; color: #98a2b3; }
.msg-head-actions { display: flex; align-items: center; gap: 10px; }
.msg-tabs { display: inline-flex; background: #f2f4f7; border-radius: 8px; padding: 2px; }
.msg-tabs button { border: none; background: none; padding: 5px 14px; border-radius: 6px; font-size: 12.5px; color: #475467; cursor: pointer; display: inline-flex; align-items: center; gap: 5px; }
.msg-tabs button.active { background: #fff; color: #2563eb; font-weight: 600; box-shadow: 0 1px 2px rgba(16, 24, 40, .12); }
.msg-tab-count { min-width: 16px; height: 16px; padding: 0 4px; border-radius: 8px; background: #dc2626; color: #fff; font-size: 10px; font-weight: 700; display: inline-grid; place-items: center; }

.msg-card { background: #fff; border: 1px solid #eaecf0; border-radius: 14px; overflow: hidden; }
.msg-list { list-style: none; margin: 0; padding: 0; }
.msg-item { display: flex; gap: 12px; padding: 16px 20px; border-bottom: 1px solid #f2f4f7; transition: background .15s; }
.msg-item:last-child { border-bottom: none; }
.msg-item.clickable { cursor: pointer; }
.msg-item.clickable:hover { background: #fbfdff; }
.msg-item.unread { background: #f8fbff; }
.msg-icon { flex: none; width: 36px; height: 36px; border-radius: 10px; display: grid; place-items: center; font-size: 17px; }
.msg-icon.reply { background: #eff4ff; }
.msg-icon.like { background: #fdf2f8; }
.msg-icon.contest { background: #fffaeb; }
.msg-icon.system { background: #f2f4f7; }
.msg-body { flex: 1; min-width: 0; }
.msg-title { display: flex; align-items: center; gap: 7px; font-size: 13.5px; font-weight: 650; color: #101828; line-height: 1.5; }
.msg-dot { width: 7px; height: 7px; border-radius: 50%; background: #2563eb; flex: none; }
.msg-content { margin: 5px 0 0; font-size: 12.5px; color: #667085; line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.msg-meta { display: flex; align-items: center; gap: 12px; margin-top: 7px; font-size: 11.5px; color: #98a2b3; }
.msg-type { padding: 1px 7px; border-radius: 5px; background: #f2f4f7; color: #667085; font-weight: 600; }
.msg-link { color: #2563eb; font-weight: 600; }
.msg-empty { padding: 64px 0; text-align: center; color: #98a2b3; font-size: 13px; }
.msg-more { display: flex; justify-content: center; padding: 12px 0 16px; }

@media (max-width: 720px) {
  .msg-head-actions { width: 100%; justify-content: space-between; }
}
</style>
