<script setup lang="ts">
import { onMounted, ref } from "vue";
import { useRoute, useRouter } from "vue-router";
import { fetchCaptcha } from "../api/auth";
import type { CaptchaResponse } from "../api/types";
import { ApiError } from "../api/http";
import AuthShell from "../layouts/AuthShell.vue";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const router = useRouter();
const auth = useAuthStore();

const account = ref("");
const password = ref("");
const remember = ref(false);
const error = ref("");
const submitting = ref(false);
const captcha = ref<CaptchaResponse | null>(null);
const captchaCode = ref("");
const captchaLoading = ref(false);

function messageOf(ex: unknown): string {
  if (ex instanceof ApiError) {
    if (ex.data && typeof ex.data === "object") {
      const first = Object.values(ex.data as Record<string, string>)[0];
      if (first) return first;
    }
    return ex.message;
  }
  return "网络异常，请确认 AlgoJudge 服务已启动";
}

async function refreshCaptcha() {
  captchaLoading.value = true;
  captchaCode.value = "";
  try {
    captcha.value = await fetchCaptcha();
  } catch {
    captcha.value = null;
  } finally {
    captchaLoading.value = false;
  }
}

function goAfterAuth() {
  const redirect = typeof route.query.redirect === "string" ? route.query.redirect : "/";
  router.push(redirect);
}

const PHONE_RE = /^1[3-9]\d{9}$/;
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

async function submit() {
  error.value = "";
  if (!account.value.trim() || !password.value) {
    error.value = "请输入手机号/邮箱和密码";
    return;
  }
  if (!PHONE_RE.test(account.value.trim()) && !EMAIL_RE.test(account.value.trim())) {
    error.value = "请输入正确的手机号或邮箱";
    return;
  }
  if (!captcha.value || !captchaCode.value.trim()) {
    error.value = "请输入图形验证码";
    return;
  }
  submitting.value = true;
  try {
    await auth.login(
      account.value.trim(),
      password.value,
      remember.value,
      captcha.value.captchaId,
      captchaCode.value.trim()
    );
    goAfterAuth();
  } catch (ex) {
    error.value = messageOf(ex);
    if (ex instanceof ApiError) refreshCaptcha();
  } finally {
    submitting.value = false;
  }
}

onMounted(async () => {
  await auth.loadBootstrapStatus();
  refreshCaptcha();
});
</script>

<template>
  <AuthShell>
    <div class="auth-head">
      <h1>登录 AlgoJudge</h1>
      <p>使用手机号或邮箱登录</p>
    </div>

    <form @submit.prevent="submit">
      <div class="field">
        <label class="label">手机号 / 邮箱</label>
        <input v-model="account" class="input" autocomplete="username" placeholder="请输入手机号或邮箱" />
      </div>
      <div class="field mt-14">
        <label class="label">密码</label>
        <input v-model="password" class="input" type="password" autocomplete="current-password" placeholder="请输入密码" />
      </div>
      <div class="field mt-14">
        <label class="label">图形验证码</label>
        <div class="captcha-row">
          <input v-model="captchaCode" class="input" maxlength="4" autocomplete="off" placeholder="输入右侧 4 位验证码" />
          <button
            class="captcha-box"
            type="button"
            :data-captcha-id="captcha?.captchaId || ''"
            title="点击刷新验证码"
            @click="refreshCaptcha"
          >
            <img v-if="captcha" :src="'data:image/png;base64,' + captcha.imageBase64" alt="验证码" />
            <span v-else>{{ captchaLoading ? "加载中…" : "点击刷新" }}</span>
          </button>
        </div>
      </div>
      <div class="row between mt-14 auth-options">
        <label class="auth-check"><input v-model="remember" type="checkbox" /> 记住我</label>
      </div>
      <p v-if="error" class="form-error">{{ error }}</p>
      <button class="btn btn-primary btn-block auth-submit" type="submit" :disabled="submitting">
        {{ submitting ? "登录中…" : "登录" }}
      </button>
    </form>

    <div class="auth-links">
      <template v-if="auth.registrationEnabled">
        <span>还没有账号？</span>
        <router-link to="/register">立即注册</router-link>
      </template>
      <span v-else class="text-muted">当前为个人模式，注册入口已关闭</span>
      <router-link to="/forgot-password">忘记密码</router-link>
    </div>
  </AuthShell>
</template>
