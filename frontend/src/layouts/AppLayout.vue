<script setup lang="ts">
import { onMounted, onUnmounted, ref, watch } from "vue";
import { useRoute, useRouter } from "vue-router";
import { useAuthStore } from "../stores/auth";
import { fetchUnreadCount } from "../api/notifications";

withDefaults(defineProps<{ hideNav?: boolean }>(), { hideNav: false });

const auth = useAuthStore();
const router = useRouter();
const route = useRoute();
const menuOpen = ref(false);
const menuRef = ref<HTMLElement | null>(null);
const unread = ref(0);
let unreadTimer: number | undefined;

async function refreshUnread() {
  if (!auth.isLoggedIn) {
    unread.value = 0;
    return;
  }
  try {
    unread.value = (await fetchUnreadCount()).unread;
  } catch {
    /* 网络异常时保留上一次数值 */
  }
}

function logout() {
  auth.logout();
  menuOpen.value = false;
  router.push({ path: "/login" });
}

function onDocumentClick(event: MouseEvent) {
  if (menuRef.value && !menuRef.value.contains(event.target as Node)) {
    menuOpen.value = false;
  }
}

watch(
  () => route.fullPath,
  () => refreshUnread()
);

watch(
  () => auth.isLoggedIn,
  () => refreshUnread()
);

onMounted(() => {
  document.addEventListener("click", onDocumentClick);
  window.addEventListener("notifications:refresh", refreshUnread);
  refreshUnread();
  unreadTimer = window.setInterval(refreshUnread, 60000);
});

onUnmounted(() => {
  document.removeEventListener("click", onDocumentClick);
  window.removeEventListener("notifications:refresh", refreshUnread);
  if (unreadTimer) window.clearInterval(unreadTimer);
});
</script>

<template>
  <div class="app-shell">
    <header class="topbar">
      <div class="container topbar-inner">
        <router-link class="brand" to="/">
          <div class="brand-mark">A</div>
          <span>AlgoJudge<small>算法在线评测</small></span>
        </router-link>

        <nav v-if="!hideNav" class="nav">
          <router-link to="/" :class="{ active: route.path === '/' }">首页</router-link>
          <router-link to="/problems" active-class="active">题库</router-link>
          <router-link to="/contests" active-class="active">比赛</router-link>
          <router-link to="/ranking" active-class="active">排名</router-link>
          <router-link to="/community" active-class="active">社区</router-link>
        </nav>

        <div class="topbar-right">
          <template v-if="auth.isLoggedIn">
            <router-link class="topbar-msg" to="/messages" title="消息中心" aria-label="消息中心">
              <svg width="19" height="19" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">
                <path d="M18 8a6 6 0 1 0-12 0c0 7-3 9-3 9h18s-3-2-3-9" />
                <path d="M13.7 21a2 2 0 0 1-3.4 0" />
              </svg>
              <span v-if="unread" class="topbar-msg-count">{{ unread > 99 ? "99+" : unread }}</span>
            </router-link>
            <div ref="menuRef" class="user-menu" :class="{ open: menuOpen }">
              <div class="avatar" @click.stop="menuOpen = !menuOpen">{{ auth.initial }}</div>
              <div class="dropdown" v-show="menuOpen">
                <div class="menu-user">
                  <b>{{ auth.displayName }}</b>
                  <div class="text-xs text-muted">{{ auth.user?.phone || auth.user?.email || auth.user?.username }}</div>
                </div>
                <div class="divider"></div>
                <button type="button" @click="menuOpen = false; router.push('/profile')">个人中心</button>
                <button type="button" @click="menuOpen = false; router.push('/messages')">
                  消息中心
                  <span v-if="unread" class="menu-unread">{{ unread > 99 ? "99+" : unread }}</span>
                </button>
                <template v-if="auth.user?.role === 'ADMIN'">
                  <button type="button" @click="menuOpen = false; router.push('/admin/contests')">比赛管理</button>
                </template>
                <button type="button" @click="logout">退出登录</button>
              </div>
            </div>
          </template>
          <template v-else>
            <router-link class="topbar-auth-link" to="/login">登录</router-link>
            <router-link class="btn btn-primary btn-sm topbar-register" to="/register">注册</router-link>
          </template>
        </div>
      </div>
    </header>

    <main class="app-main">
      <slot />
    </main>

    <footer class="app-footer">AlgoJudge · 算法在线评测系统</footer>
  </div>
</template>

<style scoped>
.menu-unread {
  margin-left: auto;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  border-radius: 9px;
  background: #dc2626;
  color: #fff;
  font-size: 10px;
  font-weight: 700;
  display: inline-grid;
  place-items: center;
}
</style>
