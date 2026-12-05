<script setup lang="ts">
import { computed, onUnmounted, ref, watch } from "vue";
import AppLayout from "../layouts/AppLayout.vue";
import { useAuthStore } from "../stores/auth";
import { ApiError, assetUrl, clearToken, getApiBase, getStoredApiBase, normalizeApiBase, setApiBase } from "../api/http";
import { changeEmail, changePassword, changePhone, updateProfile, uploadAvatar } from "../api/user";
import { sendSmsCode } from "../api/auth";

const auth = useAuthStore();

type Section = "profile" | "security" | "connection";
const section = ref<Section>("profile");

function messageOf(ex: unknown): string {
  if (ex instanceof ApiError) {
    if (ex.data && typeof ex.data === "object") {
      const first = Object.values(ex.data as Record<string, string>)[0];
      if (first) return first;
    }
    return ex.message;
  }
  return "网络异常，请稍后重试";
}

function initials() {
  const name = auth.user?.nickname || auth.user?.username || "?";
  return name.slice(0, 1).toUpperCase();
}

/* ---------- 基本资料 ---------- */
const profileForm = ref({
  nickname: "",
  bio: "",
  location: "",
  school: "",
  avatarUrl: ""
});

watch(
  () => auth.user,
  (u) => {
    if (!u) return;
    profileForm.value = {
      nickname: u.nickname || "",
      bio: u.bio || "",
      location: u.location || "",
      school: u.school || "",
      avatarUrl: u.avatarUrl || ""
    };
  },
  { immediate: true }
);

const fileInput = ref<HTMLInputElement | null>(null);
const avatarUploading = ref(false);
const profileSaving = ref(false);
const profileError = ref("");
const profileNotice = ref("");

function triggerFile() {
  fileInput.value?.click();
}

async function onFilePick(e: Event) {
  const input = e.target as HTMLInputElement;
  const file = input.files?.[0];
  if (!file) return;
  profileError.value = "";
  profileNotice.value = "";
  if (!/^image\/(jpeg|png|gif|webp)$/.test(file.type)) {
    profileError.value = "仅支持 JPG / PNG / GIF / WebP 格式";
    input.value = "";
    return;
  }
  if (file.size > 2 * 1024 * 1024) {
    profileError.value = "图片大小不能超过 2MB";
    input.value = "";
    return;
  }
  avatarUploading.value = true;
  try {
    const res = await uploadAvatar(file);
    profileForm.value.avatarUrl = res.url;
  } catch (ex) {
    profileError.value = messageOf(ex);
  } finally {
    avatarUploading.value = false;
    input.value = "";
  }
}

async function saveProfile() {
  profileError.value = "";
  profileNotice.value = "";
  if (!profileForm.value.nickname.trim()) {
    profileError.value = "昵称不能为空";
    return;
  }
  profileSaving.value = true;
  try {
    const updated = await updateProfile({
      nickname: profileForm.value.nickname.trim(),
      avatarUrl: profileForm.value.avatarUrl || undefined,
      bio: profileForm.value.bio.trim(),
      location: profileForm.value.location.trim(),
      school: profileForm.value.school.trim()
    });
    auth.updateUser(updated);
    profileNotice.value = "资料已保存";
  } catch (ex) {
    profileError.value = messageOf(ex);
  } finally {
    profileSaving.value = false;
  }
}

/* ---------- 账号安全 ---------- */
type DialogKind = "phone" | "email" | "password";

const dialog = ref<DialogKind | null>(null);
const dialogError = ref("");
const dialogInfo = ref("");
const saving = ref(false);
const securityNotice = ref("");

const phoneForm = ref({ currentPassword: "", phone: "", smsCode: "" });
const emailForm = ref({ currentPassword: "", email: "" });
const passwordForm = ref({ currentPassword: "", newPassword: "", confirm: "" });

const dialogTitle = computed(() => {
  if (dialog.value === "phone") return "更换手机号";
  if (dialog.value === "email") return auth.user?.email ? "修改邮箱" : "绑定邮箱";
  return "修改密码";
});

function maskPhone(phone?: string | null) {
  if (!phone) return "未绑定";
  return phone.length >= 7 ? `${phone.slice(0, 3)}****${phone.slice(-4)}` : phone;
}

function openDialog(kind: DialogKind) {
  dialog.value = kind;
  dialogError.value = "";
  dialogInfo.value = "";
  securityNotice.value = "";
  phoneForm.value = { currentPassword: "", phone: "", smsCode: "" };
  emailForm.value = { currentPassword: "", email: "" };
  passwordForm.value = { currentPassword: "", newPassword: "", confirm: "" };
}

function closeDialog() {
  dialog.value = null;
  dialogError.value = "";
  dialogInfo.value = "";
}

/* 换手机号验证码 */
const smsSending = ref(false);
const smsCountdown = ref(0);
let smsTimer: number | undefined;

function startCountdown(seconds: number) {
  smsCountdown.value = seconds;
  if (smsTimer) window.clearInterval(smsTimer);
  smsTimer = window.setInterval(() => {
    smsCountdown.value -= 1;
    if (smsCountdown.value <= 0 && smsTimer) {
      window.clearInterval(smsTimer);
      smsTimer = undefined;
    }
  }, 1000);
}

async function sendChangePhoneSms() {
  dialogError.value = "";
  dialogInfo.value = "";
  if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone.trim())) {
    dialogError.value = "请先输入正确的 11 位新手机号";
    return;
  }
  if (smsCountdown.value > 0) return;
  smsSending.value = true;
  try {
    const result = await sendSmsCode(phoneForm.value.phone.trim(), "change-phone");
    dialogInfo.value = result.message + "，演示环境固定验证码为 123456";
    startCountdown(result.cooldownSeconds);
  } catch (ex) {
    dialogError.value = messageOf(ex);
  } finally {
    smsSending.value = false;
  }
}

function validateDialog(kind: DialogKind): boolean {
  if (kind === "phone") {
    if (!phoneForm.value.currentPassword) return fail("请输入当前密码");
    if (!/^1[3-9]\d{9}$/.test(phoneForm.value.phone.trim())) return fail("请输入正确的 11 位新手机号");
    if (!phoneForm.value.smsCode.trim()) return fail("请输入短信验证码");
    return true;
  }
  if (kind === "email") {
    if (!emailForm.value.currentPassword) return fail("请输入当前密码");
    if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(emailForm.value.email.trim())) return fail("请输入正确的邮箱地址");
    return true;
  }
  if (!passwordForm.value.currentPassword) return fail("请输入当前密码");
  if (
    passwordForm.value.newPassword.length < 8 ||
    !/[A-Za-z]/.test(passwordForm.value.newPassword) ||
    !/\d/.test(passwordForm.value.newPassword)
  ) {
    return fail("新密码至少 8 位，且需同时包含字母和数字");
  }
  if (passwordForm.value.newPassword !== passwordForm.value.confirm) return fail("两次输入的新密码不一致");
  if (passwordForm.value.newPassword === passwordForm.value.currentPassword) return fail("新密码不能与当前密码相同");
  return true;
}

function fail(message: string) {
  dialogError.value = message;
  return false;
}

async function submitDialog() {
  if (!dialog.value) return;
  const kind = dialog.value;
  dialogError.value = "";
  if (!validateDialog(kind)) return;

  saving.value = true;
  try {
    if (kind === "phone") {
      const updated = await changePhone({
        currentPassword: phoneForm.value.currentPassword,
        phone: phoneForm.value.phone.trim(),
        smsCode: phoneForm.value.smsCode.trim()
      });
      auth.updateUser(updated);
      securityNotice.value = "手机号已更新";
    } else if (kind === "email") {
      const updated = await changeEmail({
        currentPassword: emailForm.value.currentPassword,
        email: emailForm.value.email.trim()
      });
      auth.updateUser(updated);
      securityNotice.value = "邮箱已更新";
    } else {
      await changePassword({
        currentPassword: passwordForm.value.currentPassword,
        newPassword: passwordForm.value.newPassword
      });
      securityNotice.value = "密码已更新";
    }
    closeDialog();
  } catch (ex) {
    dialogError.value = messageOf(ex);
  } finally {
    saving.value = false;
  }
}

onUnmounted(() => {
  if (smsTimer) window.clearInterval(smsTimer);
});

/* ---------- 连接设置 ---------- */
const connectionForm = ref({ apiBase: getStoredApiBase() });
const connectionError = ref("");
const connectionNotice = ref("");
const connectionTesting = ref(false);
const currentApiBase = getApiBase();

async function testConnection() {
  connectionError.value = "";
  connectionNotice.value = "";
  connectionTesting.value = true;
  try {
    const base = normalizeApiBase(connectionForm.value.apiBase);
    const response = await fetch(`${base}/ping`);
    const body = (await response.json().catch(() => null)) as { code?: number } | null;
    if (response.ok && body && body.code === 0) {
      connectionNotice.value = `连接成功：${base}`;
    } else {
      connectionError.value = `连接失败（HTTP ${response.status}）`;
    }
  } catch {
    connectionError.value = "无法连接，请检查地址、端口与网络";
  } finally {
    connectionTesting.value = false;
  }
}

function saveConnection() {
  connectionError.value = "";
  connectionNotice.value = "";
  const before = getApiBase();
  setApiBase(connectionForm.value.apiBase);
  const after = getApiBase();
  if (before !== after) {
    clearToken();
    connectionNotice.value = "服务器地址已更新，正在返回登录页…";
    window.setTimeout(() => {
      window.location.href = "/login";
    }, 700);
    return;
  }
  connectionNotice.value = "已保存";
}

function useDefaultConnection() {
  connectionForm.value.apiBase = "";
  connectionError.value = "";
  connectionNotice.value = "将使用当前站点的默认服务器，点击「保存地址」生效";
}

</script>

<template>
  <AppLayout hide-nav>
    <main class="settings-page">
      <router-link class="back-link" to="/profile">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 12H5" /><path d="m12 19-7-7 7-7" /></svg>
        返回个人中心
      </router-link>

      <header class="settings-head">
        <h1>账号设置</h1>
        <p>管理你的个人资料与账号安全</p>
      </header>

      <div class="settings-grid">
        <aside class="settings-nav">
          <button type="button" :class="{ active: section === 'profile' }" @click="section = 'profile'">基本资料</button>
          <button type="button" :class="{ active: section === 'security' }" @click="section = 'security'">账号安全</button>
          <button type="button" :class="{ active: section === 'connection' }" @click="section = 'connection'">连接设置</button>
        </aside>

        <section class="settings-panel">
          <!-- 基本资料 -->
          <template v-if="section === 'profile'">
            <h2 class="panel-title">基本资料</h2>
            <p class="panel-sub">这些信息会展示在你的个人主页上</p>

            <div class="avatar-row">
              <div class="avatar-preview">
                <img v-if="profileForm.avatarUrl" :src="assetUrl(profileForm.avatarUrl)" alt="avatar" />
                <div v-else class="avatar-fallback">{{ initials() }}</div>
              </div>
              <div>
                <button class="btn btn-ghost" type="button" :disabled="avatarUploading" @click="triggerFile">
                  {{ avatarUploading ? "上传中…" : "更换头像" }}
                </button>
                <p class="hint">支持 JPG / PNG / GIF / WebP，不超过 2MB</p>
              </div>
              <input ref="fileInput" type="file" accept="image/jpeg,image/png,image/gif,image/webp" style="display:none" @change="onFilePick" />
            </div>

            <div class="field">
              <label class="label">昵称<span class="req">*</span></label>
              <input v-model="profileForm.nickname" class="input" maxlength="50" placeholder="请输入昵称" />
            </div>
            <div class="field">
              <label class="label">个人简介</label>
              <textarea v-model="profileForm.bio" class="input" rows="3" maxlength="200" placeholder="介绍一下自己吧"></textarea>
            </div>
            <div class="field-row">
              <div class="field">
                <label class="label">位置</label>
                <input v-model="profileForm.location" class="input" maxlength="100" placeholder="如：湖南" />
              </div>
              <div class="field">
                <label class="label">学校 / 公司</label>
                <input v-model="profileForm.school" class="input" maxlength="100" placeholder="如：南华大学" />
              </div>
            </div>

            <div class="form-actions">
              <span v-if="profileError" class="form-error">{{ profileError }}</span>
              <span v-else-if="profileNotice" class="form-ok">✓ {{ profileNotice }}</span>
              <button class="btn btn-primary" type="button" :disabled="profileSaving" @click="saveProfile">
                {{ profileSaving ? "保存中…" : "保存修改" }}
              </button>
            </div>
          </template>

          <!-- 账号安全 -->
          <template v-else-if="section === 'security'">
            <h2 class="panel-title">账号安全</h2>
            <p class="panel-sub">管理登录手机号、邮箱与密码</p>

            <div v-if="securityNotice" class="form-ok banner">✓ {{ securityNotice }}</div>

            <ul class="security-list">
              <li>
                <div class="security-info">
                  <b>手机号</b>
                  <p>{{ maskPhone(auth.user?.phone) }}</p>
                </div>
                <button class="btn btn-ghost" type="button" @click="openDialog('phone')">更换手机号</button>
              </li>
              <li>
                <div class="security-info">
                  <b>邮箱</b>
                  <p>{{ auth.user?.email || "未绑定" }}</p>
                </div>
                <button class="btn btn-ghost" type="button" @click="openDialog('email')">
                  {{ auth.user?.email ? "修改邮箱" : "绑定邮箱" }}
                </button>
              </li>
              <li>
                <div class="security-info">
                  <b>登录密码</b>
                  <p>已设置 · 建议定期更换</p>
                </div>
                <button class="btn btn-ghost" type="button" @click="openDialog('password')">修改密码</button>
              </li>
            </ul>
          </template>

          <!-- 连接设置 -->
          <template v-else>
            <h2 class="panel-title">连接设置</h2>
            <p class="panel-sub">指定本客户端连接的服务器；同一服务器的所有用户数据实时同步</p>

            <div v-if="connectionError" class="form-error">{{ connectionError }}</div>
            <div v-if="connectionNotice" class="form-ok banner">✓ {{ connectionNotice }}</div>

            <div class="field">
              <label class="label">服务器地址</label>
              <input
                v-model="connectionForm.apiBase"
                class="input"
                placeholder="留空使用当前站点，例如 https://oj.example.com"
              />
              <p class="hint">
                可填写域名或 IP:端口，系统会自动补全 /api/v1。当前生效：{{ currentApiBase }}
              </p>
            </div>

            <div class="form-actions">
              <button class="btn btn-ghost" type="button" @click="useDefaultConnection">使用当前站点</button>
              <button class="btn btn-ghost" type="button" :disabled="connectionTesting" @click="testConnection">
                {{ connectionTesting ? "测试中…" : "测试连接" }}
              </button>
              <button class="btn btn-primary" type="button" @click="saveConnection">保存地址</button>
            </div>

            <p class="hint">
              切换服务器后会退出当前登录，需要用该服务器上的账号重新登录。把软件发给别人时，
              他们在这里填写同一个服务器地址，就能看到你创建的比赛、题目和讨论。
            </p>
          </template>
        </section>
      </div>
    </main>

    <!-- 弹窗 -->
    <div v-if="dialog" class="mask" @click.self="closeDialog">
      <div class="modal">
        <div class="modal-hd">
          <h3>{{ dialogTitle }}</h3>
          <button class="x-btn" type="button" @click="closeDialog">✕</button>
        </div>

        <div class="modal-bd">
          <div v-if="dialogError" class="form-error">{{ dialogError }}</div>
          <div v-if="dialogInfo" class="form-info">{{ dialogInfo }}</div>

          <template v-if="dialog === 'phone'">
            <div class="field">
              <label class="label">当前密码</label>
              <input v-model="phoneForm.currentPassword" type="password" class="input" autocomplete="current-password" placeholder="用于验证身份" />
            </div>
            <div class="field">
              <label class="label">新手机号</label>
              <input v-model="phoneForm.phone" class="input" maxlength="11" inputmode="numeric" placeholder="请输入 11 位手机号" />
            </div>
            <div class="field">
              <label class="label">短信验证码</label>
              <div class="sms-row">
                <input v-model="phoneForm.smsCode" class="input" maxlength="6" inputmode="numeric" autocomplete="one-time-code" placeholder="请输入验证码" />
                <button class="btn btn-ghost sms-btn" type="button" :disabled="smsSending || smsCountdown > 0" @click="sendChangePhoneSms">
                  {{ smsSending ? "发送中…" : smsCountdown > 0 ? smsCountdown + "s 后重试" : "获取验证码" }}
                </button>
              </div>
            </div>
          </template>

          <template v-else-if="dialog === 'email'">
            <div class="field">
              <label class="label">当前密码</label>
              <input v-model="emailForm.currentPassword" type="password" class="input" autocomplete="current-password" placeholder="用于验证身份" />
            </div>
            <div class="field">
              <label class="label">新邮箱</label>
              <input v-model="emailForm.email" class="input" maxlength="128" placeholder="name@example.com" />
            </div>
            <p class="hint modal-hint">项目暂未接入邮件服务，修改邮箱只校验当前密码与格式。</p>
          </template>

          <template v-else>
            <div class="field">
              <label class="label">当前密码</label>
              <input v-model="passwordForm.currentPassword" type="password" class="input" autocomplete="current-password" placeholder="请输入当前密码" />
            </div>
            <div class="field">
              <label class="label">新密码</label>
              <input v-model="passwordForm.newPassword" type="password" class="input" autocomplete="new-password" placeholder="至少 8 位，包含字母和数字" />
            </div>
            <div class="field">
              <label class="label">确认新密码</label>
              <input v-model="passwordForm.confirm" type="password" class="input" autocomplete="new-password" placeholder="请再次输入新密码" />
            </div>
          </template>
        </div>

        <div class="modal-ft">
          <button class="btn btn-ghost" type="button" @click="closeDialog">取消</button>
          <button class="btn btn-primary" type="button" :disabled="saving" @click="submitDialog">
            {{ saving ? "提交中…" : "确认修改" }}
          </button>
        </div>
      </div>
    </div>
  </AppLayout>
</template>

<style scoped>
.settings-page { max-width: 1000px; margin: 0 auto; padding: 20px 20px 60px; }

.back-link {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 16px;
  padding: 5px 10px 5px 6px;
  border-radius: 7px;
  color: #667085;
  font-size: 13px;
  text-decoration: none;
  transition: color .15s, background .15s;
}
.back-link:hover { color: #2563eb; background: #eff4ff; }

.settings-head h1 { margin: 0; font-size: 24px; color: #101828; letter-spacing: -.02em; }
.settings-head p { margin: 6px 0 0; color: #667085; font-size: 13px; }

.settings-grid { display: grid; grid-template-columns: 200px 1fr; gap: 24px; margin-top: 22px; align-items: start; }
@media (max-width: 760px) { .settings-grid { grid-template-columns: 1fr; } }

.settings-nav {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 8px;
  background: #fff;
  border: 1px solid #eaecf0;
  border-radius: 12px;
  position: sticky;
  top: 84px;
}
@media (max-width: 760px) { .settings-nav { flex-direction: row; position: static; } }
.settings-nav button {
  padding: 9px 12px;
  border: none;
  border-radius: 8px;
  background: transparent;
  color: #475467;
  font-size: 13.5px;
  font-weight: 500;
  text-align: left;
  cursor: pointer;
  transition: background .15s, color .15s;
}
.settings-nav button:hover { background: #f5f7fa; color: #101828; }
.settings-nav button.active { background: #eff4ff; color: #2563eb; font-weight: 600; }

.settings-panel {
  background: #fff;
  border: 1px solid #eaecf0;
  border-radius: 14px;
  padding: 28px;
  box-shadow: 0 1px 3px rgba(16,24,40,.06);
}
.panel-title { margin: 0; font-size: 18px; color: #101828; }
.panel-sub { margin: 6px 0 22px; color: #98a2b3; font-size: 12.5px; }

.avatar-row { display: flex; align-items: center; gap: 18px; margin-bottom: 22px; }
.avatar-preview {
  width: 76px; height: 76px; border-radius: 50%; overflow: hidden;
  background: #eef2f7; flex-shrink: 0; border: 2px solid #e4e7ec;
}
.avatar-preview img { width: 100%; height: 100%; object-fit: cover; }
.avatar-fallback {
  width: 100%; height: 100%; display: flex; align-items: center; justify-content: center;
  font-size: 30px; font-weight: 700; color: #2563eb;
  background: linear-gradient(135deg,#dbeafe,#bfdbfe);
}
.avatar-row .hint { margin: 7px 0 0; }

.field { margin-bottom: 16px; }
.field-row { display: grid; grid-template-columns: 1fr 1fr; gap: 16px; }
@media (max-width: 560px) { .field-row { grid-template-columns: 1fr; gap: 0; } }

.form-actions { display: flex; align-items: center; justify-content: flex-end; gap: 14px; margin-top: 22px; }
.form-actions .form-error { margin: 0; flex: 1; }
.form-ok { color: #16a34a; font-size: 12.5px; }
.form-ok.banner {
  margin-bottom: 16px; padding: 9px 12px;
  border: 1px solid #bbf7d0; border-radius: 5px; background: #f0fdf4;
}

.security-list { list-style: none; margin: 0; padding: 0; }
.security-list li {
  display: flex; align-items: center; justify-content: space-between; gap: 16px;
  padding: 16px 0; border-bottom: 1px solid #f2f4f7;
}
.security-list li:last-child { border-bottom: none; }
.security-info b { font-size: 13.5px; color: #101828; font-weight: 600; }
.security-info p { margin: 4px 0 0; color: #667085; font-size: 13px; }

.modal-bd .field:last-child { margin-bottom: 0; }
.modal-hint { margin: 4px 0 0; }
.x-btn {
  width: 28px; height: 28px; display: grid; place-items: center;
  border: none; border-radius: 6px; background: transparent;
  color: #98a2b3; font-size: 14px; cursor: pointer;
}
.x-btn:hover { background: #f2f4f7; color: #475467; }
</style>
