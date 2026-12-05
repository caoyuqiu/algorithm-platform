import { defineStore } from "pinia";
import {
  bootstrapAdmin,
  fetchBootstrapStatus,
  getMe,
  login as apiLogin,
  register as apiRegister,
  registerLocal as apiRegisterLocal,
  smsLogin as apiSmsLogin
} from "../api/auth";
import type { BootstrapPayload, LocalRegisterPayload, RegisterPayload } from "../api/auth";
import { clearToken, getToken, setToken } from "../api/http";
import type { AuthResponse, User } from "../api/types";

export const useAuthStore = defineStore("auth", {
  state: () => ({
    token: getToken(),
    user: null as User | null,
    loading: false,
    /** 系统是否已完成初始化（存在管理员）。 */
    initialized: true,
    /** 是否开放自主注册，随模式变化。 */
    registrationEnabled: true
  }),
  getters: {
    isLoggedIn: (state) => Boolean(state.token),
    displayName: (state) => state.user?.nickname || state.user?.username || "用户",
    initial: (state) => (state.user?.nickname || state.user?.username || "U").slice(0, 1)
  },
  actions: {
    setSession(data: AuthResponse, remember = true) {
      this.token = data.accessToken;
      this.user = data.user;
      setToken(data.accessToken, remember);
    },
    async login(account: string, password: string, remember: boolean, captchaId: string, captchaCode: string) {
      this.loading = true;
      try {
        const data = await apiLogin({ account, password, captchaId, captchaCode });
        this.setSession(data, remember);
      } finally {
        this.loading = false;
      }
    },
    async loginBySms(phone: string, smsCode: string, remember = true) {
      this.loading = true;
      try {
        const data = await apiSmsLogin(phone, smsCode);
        this.setSession(data, remember);
      } finally {
        this.loading = false;
      }
    },
    async register(payload: RegisterPayload) {
      this.loading = true;
      try {
        const data = await apiRegister(payload);
        this.setSession(data, false);
      } finally {
        this.loading = false;
      }
    },
    /** 拉取初始化状态；失败时保持默认值，避免后端未就绪时把用户锁在引导页。 */
    async loadBootstrapStatus() {
      try {
        const status = await fetchBootstrapStatus();
        this.initialized = status.initialized;
        this.registrationEnabled = status.registrationEnabled;
      } catch {
        /* 后端不可用时保持默认 */
      }
      return this.initialized;
    },
    async bootstrap(payload: BootstrapPayload) {
      this.loading = true;
      try {
        const data = await bootstrapAdmin(payload);
        this.setSession(data, false);
        this.initialized = true;
      } finally {
        this.loading = false;
      }
    },
    async registerLocal(payload: LocalRegisterPayload) {
      this.loading = true;
      try {
        const data = await apiRegisterLocal(payload);
        this.setSession(data, false);
      } finally {
        this.loading = false;
      }
    },
    async fetchMe() {
      if (!this.token) return;
      this.user = await getMe();
    },
    updateUser(updated: User) {
      this.user = updated;
    },
    logout() {
      this.token = "";
      this.user = null;
      clearToken();
    }
  }
});
