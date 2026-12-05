<script setup lang="ts">
import { onBeforeUnmount, onMounted, ref } from "vue";
import { useRouter } from "vue-router";
import { sendSmsCode } from "../api/auth";
import { ApiError } from "../api/http";
import AuthShell from "../layouts/AuthShell.vue";
import { useAuthStore } from "../stores/auth";

const router = useRouter();
const auth = useAuthStore();

const phone = ref("");
const smsCode = ref("");
const nickname = ref("");
const password = ref("");
const password2 = ref("");
const agreed = ref(true);
const error = ref("");
const info = ref("");
const submitting = ref(false);
const sending = ref(false);
const countdown = ref(0);
let timer: number | undefined;

const PHONE_RE = /^1[3-9]\d{9}$/;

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

function startCountdown(seconds: number) {
  countdown.value = seconds;
  window.clearInterval(timer);
  timer = window.setInterval(() => {
    countdown.value -= 1;
    if (countdown.value <= 0) window.clearInterval(timer);
  }, 1000);
}

async function requestCode() {
  error.value = "";
  info.value = "";
  if (!PHONE_RE.test(phone.value.trim())) {
    error.value = "请输入正确的手机号";
    return;
  }
  sending.value = true;
  try {
    await sendSmsCode(phone.value.trim(), "register");
    info.value = "验证码已发送，当前为演示环境，验证码固定为 123456";
    startCountdown(60);
  } catch (ex) {
    error.value = messageOf(ex);
  } finally {
    sending.value = false;
  }
}

async function submit() {
  error.value = "";
  if (!PHONE_RE.test(phone.value.trim())) {
    error.value = "请输入正确的手机号";
    return;
  }
  if (!smsCode.value.trim()) {
    error.value = "请输入短信验证码";
    return;
  }
  if (password.value.length < 8 || !/[A-Za-z]/.test(password.value) || !/\d/.test(password.value)) {
    error.value = "密码至少 8 位，且需同时包含字母和数字";
    return;
  }
  if (password.value !== password2.value) {
    error.value = "两次输入的密码不一致";
    return;
  }
  if (!agreed.value) {
    error.value = "请先阅读并同意用户协议";
    return;
  }
  submitting.value = true;
  try {
    await auth.register({
      phone: phone.value.trim(),
      password: password.value,
      nickname: nickname.value.trim() || undefined,
      smsCode: smsCode.value.trim()
    });
    router.push("/");
  } catch (ex) {
    error.value = messageOf(ex);
  } finally {
    submitting.value = false;
  }
}

onMounted(() => {
  auth.loadBootstrapStatus();
});

onBeforeUnmount(() => window.clearInterval(timer));
</script>

<template>
  <AuthShell>
    <div class="auth-head">
      <h1>注册账号</h1>
      <p>使用手机号注册 AlgoJudge</p>
    </div>

    <div v-if="!auth.registrationEnabled" class="empty">
      <p>当前为个人模式，已关闭自主注册。</p>
      <p class="text-muted text-xs">如需开通账号，请让管理员在用户管理中创建，或在设置里切换为共享模式。</p>
      <router-link class="btn btn-ghost btn-sm" to="/login">返回登录</router-link>
    </div>

    <form v-else @submit.prevent="submit">
      <div class="field">
        <label class="label">手机号</label>
        <input v-model="phone" class="input" type="tel" maxlength="11" autocomplete="tel" placeholder="请输入 11 位手机号" />
      </div>
      <div class="field mt-14">
        <label class="label">短信验证码</label>
        <div class="captcha-row">
          <input v-model="smsCode" class="input" maxlength="6" autocomplete="one-time-code" placeholder="请输入 6 位验证码" />
          <button class="btn btn-ghost code-btn" type="button" :disabled="sending || countdown > 0" @click="requestCode">
            {{ countdown > 0 ? countdown + " 秒后重发" : sending ? "发送中…" : "获取验证码" }}
          </button>
        </div>
        <p class="text-muted text-xs mt-8">演示环境未接入短信服务，验证码固定为 123456</p>
      </div>
      <div class="field mt-14">
        <label class="label">昵称</label>
        <input v-model="nickname" class="input" maxlength="50" placeholder="展示名称，可稍后修改" />
      </div>
      <div class="field mt-14">
        <label class="label">密码</label>
        <input v-model="password" class="input" type="password" autocomplete="new-password" placeholder="8~64 位，至少含字母和数字" />
      </div>
      <div class="field mt-14">
        <label class="label">确认密码</label>
        <input v-model="password2" class="input" type="password" autocomplete="new-password" placeholder="再次输入密码" />
      </div>
      <label class="auth-agree mt-16"><input v-model="agreed" type="checkbox" /> 我已阅读并同意《用户协议》和《隐私政策》</label>
      <p v-if="info" class="form-info">{{ info }}</p>
      <p v-if="error" class="form-error">{{ error }}</p>
      <button class="btn btn-primary btn-block auth-submit" type="submit" :disabled="submitting">
        {{ submitting ? "注册中…" : "注册并登录" }}
      </button>
    </form>

    <div class="auth-links">
      <span>已有账号？</span>
      <router-link to="/login">返回登录</router-link>
    </div>
  </AuthShell>
</template>

<style scoped>
.code-btn {
  flex: 0 0 116px;
  white-space: nowrap;
}
</style>
