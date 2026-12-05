<script setup lang="ts">
import { computed, ref } from "vue";
import { useRoute } from "vue-router";
import { ApiError } from "../api/http";
import AuthShell from "../layouts/AuthShell.vue";
import { useAuthStore } from "../stores/auth";

const route = useRoute();
const auth = useAuthStore();

const step = ref<1 | 2 | 3>(1);
const username = ref("");
const nickname = ref("");
const password = ref("");
const password2 = ref("");
const error = ref("");
const submitting = ref(false);

/** 启动器会把自检结果通过查询参数带进来：ok / warn。缺省按 ok 处理。 */
function flag(name: string): "ok" | "warn" {
  const raw = route.query[name];
  const value = Array.isArray(raw) ? raw[0] : raw;
  return value === "warn" ? "warn" : "ok";
}

const checks = computed(() => [
  { key: "db", label: "数据库", hint: "MySQL 已启动，题库可正常读取", state: flag("db") },
  { key: "server", label: "后端服务", hint: "接口已响应，可以创建账号", state: "ok" as const },
  {
    key: "judge",
    label: "判题环境",
    hint:
      flag("judge") === "ok"
        ? "Docker 与判题镜像已就绪"
        : "未检测到 Docker 或判题镜像，可先完成安装，稍后在托盘修复",
    state: flag("judge")
  }
]);

const allOk = computed(() => checks.value.every((item) => item.state === "ok"));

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

async function createAdmin() {
  error.value = "";
  if (!/^[A-Za-z0-9_]{3,32}$/.test(username.value.trim())) {
    error.value = "用户名为 3~32 位字母、数字或下划线";
    return;
  }
  if (!nickname.value.trim()) {
    error.value = "请填写昵称";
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
  submitting.value = true;
  try {
    await auth.bootstrap({
      username: username.value.trim(),
      nickname: nickname.value.trim(),
      password: password.value
    });
    step.value = 3;
  } catch (ex) {
    error.value = messageOf(ex);
  } finally {
    submitting.value = false;
  }
}

/** 初始化后整页刷新，让路由重新探测初始化状态。 */
function goHome() {
  window.location.assign("/");
}
</script>

<template>
  <AuthShell>
    <div class="auth-head">
      <h1>{{ step === 3 ? "初始化完成" : "欢迎使用 AlgoJudge" }}</h1>
      <p>
        {{
          step === 1
            ? "首次启动需要做一次环境检查，然后创建管理员账号"
            : step === 2
              ? "创建管理员账号，之后可用它登录并管理题库与比赛"
              : "管理员已创建并自动登录，可以开始使用了"
        }}
      </p>
    </div>

    <div class="setup-steps">
      <span :class="{ active: step >= 1 }">1 环境检查</span>
      <span :class="{ active: step >= 2 }">2 创建管理员</span>
      <span :class="{ active: step >= 3 }">3 完成</span>
    </div>

    <template v-if="step === 1">
      <ul class="setup-checks">
        <li v-for="item in checks" :key="item.key">
          <span class="setup-check-name">{{ item.label }}</span>
          <span class="badge" :class="item.state === 'ok' ? 'badge-green' : 'badge-amber'">
            {{ item.state === "ok" ? "就绪" : "待修复" }}
          </span>
          <span class="setup-check-hint">{{ item.hint }}</span>
        </li>
      </ul>
      <p v-if="!allOk" class="form-info">部分环境未就绪，不影响完成初始化，判题功能可稍后修复。</p>
      <button class="btn btn-primary btn-block auth-submit" type="button" @click="step = 2">下一步</button>
    </template>

    <form v-else-if="step === 2" @submit.prevent="createAdmin">
      <div class="field">
        <label class="label">管理员用户名</label>
        <input v-model="username" class="input" autocomplete="username" placeholder="3~32 位字母、数字或下划线" />
      </div>
      <div class="field mt-12">
        <label class="label">昵称</label>
        <input v-model="nickname" class="input" placeholder="显示在排名与题解里" />
      </div>
      <div class="field mt-12">
        <label class="label">密码</label>
        <input v-model="password" class="input" type="password" autocomplete="new-password" placeholder="至少 8 位，含字母和数字" />
      </div>
      <div class="field mt-12">
        <label class="label">确认密码</label>
        <input v-model="password2" class="input" type="password" autocomplete="new-password" placeholder="再次输入密码" />
      </div>
      <p v-if="error" class="form-error">{{ error }}</p>
      <div class="setup-actions">
        <button class="btn btn-ghost" type="button" @click="step = 1">上一步</button>
        <button class="btn btn-primary" type="submit" :disabled="submitting">
          {{ submitting ? "创建中…" : "创建并进入" }}
        </button>
      </div>
    </form>

    <template v-else>
      <ul class="setup-checks">
        <li>
          <span class="setup-check-name">管理员</span>
          <span class="badge badge-green">已创建</span>
          <span class="setup-check-hint">{{ auth.user?.nickname || username }}</span>
        </li>
      </ul>
      <button class="btn btn-primary btn-block auth-submit" type="button" @click="goHome">
        进入首页
      </button>
    </template>
  </AuthShell>
</template>

<style scoped>
.setup-steps {
  display: flex;
  gap: 8px;
  font-size: 12px;
  color: var(--text-muted, #6b7280);
  margin-bottom: 18px;
}
.setup-steps span {
  flex: 1;
  padding: 6px 8px;
  border-radius: 6px;
  background: rgba(148, 163, 184, 0.12);
  text-align: center;
}
.setup-steps span.active {
  background: rgba(37, 99, 235, 0.12);
  color: #2563eb;
  font-weight: 600;
}
.setup-checks {
  list-style: none;
  padding: 0;
  margin: 0 0 18px;
}
.setup-checks li {
  display: grid;
  grid-template-columns: 88px auto 1fr;
  align-items: center;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px dashed rgba(148, 163, 184, 0.25);
  font-size: 13px;
}
.setup-checks li:last-child {
  border-bottom: none;
}
.setup-check-name {
  font-weight: 600;
}
.setup-check-hint {
  color: #6b7280;
  font-size: 12px;
}
.setup-actions {
  display: flex;
  gap: 12px;
  margin-top: 16px;
}
.setup-actions .btn {
  flex: 1;
}
</style>
