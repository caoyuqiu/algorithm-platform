<script setup lang="ts">
import { onMounted, onUnmounted } from "vue";
import { useRouter } from "vue-router";
import { useAuthStore } from "./stores/auth";

const auth = useAuthStore();
const router = useRouter();

function onUnauthorized() {
  auth.logout();
  router.push({ path: "/login" });
}

onMounted(async () => {
  window.addEventListener("auth:unauthorized", onUnauthorized);
  if (auth.token) {
    try {
      await auth.fetchMe();
    } catch {
      auth.logout();
      router.push({ path: "/login" });
    }
  }
});

onUnmounted(() => {
  window.removeEventListener("auth:unauthorized", onUnauthorized);
});
</script>

<template>
  <router-view />
</template>
