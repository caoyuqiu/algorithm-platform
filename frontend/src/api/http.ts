import type { ApiResponse } from "./types";

export const TOKEN_KEY = "algojudge_token_v2";
export const API_BASE_STORAGE_KEY = "algojudge_api_base";

interface RuntimeConfig {
  apiBase?: string;
}

function runtimeApiBase(): string {
  const runtime = (window as unknown as { __ALGOJUDGE_CONFIG__?: RuntimeConfig }).__ALGOJUDGE_CONFIG__;
  return runtime?.apiBase || "";
}

/** 把用户填写的服务器地址规范成以 /api/v1 结尾的基址；留空表示同源。 */
export function normalizeApiBase(value: string): string {
  const trimmed = value.trim().replace(/\/+$/, "");
  if (!trimmed || trimmed === "/") return "/api/v1";
  if (trimmed.endsWith("/api/v1")) return trimmed;
  return `${trimmed}/api/v1`;
}

/** 实际生效的接口基址：本机设置 > 部署配置 > 同源。 */
export function getApiBase(): string {
  const stored = localStorage.getItem(API_BASE_STORAGE_KEY) || "";
  return normalizeApiBase(stored || runtimeApiBase());
}

/** 用于设置页回显的原始地址。 */
export function getStoredApiBase(): string {
  return localStorage.getItem(API_BASE_STORAGE_KEY) || runtimeApiBase();
}

export function setApiBase(value: string): void {
  const trimmed = value.trim();
  if (trimmed) {
    localStorage.setItem(API_BASE_STORAGE_KEY, trimmed);
  } else {
    localStorage.removeItem(API_BASE_STORAGE_KEY);
  }
}

/** 后端返回的相对资源路径（如头像）转成当前服务器可访问的 URL。 */
export function assetUrl(path?: string | null): string {
  if (!path) return "";
  if (/^(https?:|data:|blob:)/i.test(path)) return path;
  const base = getApiBase();
  if (base.startsWith("/")) return path;
  return base.replace(/\/api\/v1$/, "") + path;
}

export class ApiError extends Error {
  status: number;
  code: number;
  data: unknown;

  constructor(message: string, status: number, code: number, data: unknown) {
    super(message);
    this.status = status;
    this.code = code;
    this.data = data;
  }
}

export function getToken(): string {
  return localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY) || "";
}

/** 默认只存 sessionStorage：关闭浏览器或新开标签页都需要重新登录，勾选“记住我”才长期保留。 */
export function setToken(token: string, remember = false): void {
  clearToken();
  (remember ? localStorage : sessionStorage).setItem(TOKEN_KEY, token);
}

export function clearToken(): void {
  localStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(TOKEN_KEY);
}

export async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const headers = new Headers(init.headers);
  if (init.body && !(init.body instanceof FormData) && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }
  const token = getToken();
  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(getApiBase() + path, { ...init, headers });
  let body: ApiResponse<T> | null = null;
  try {
    body = (await response.json()) as ApiResponse<T>;
  } catch {
    body = null;
  }

  if (!response.ok || !body || body.code !== 0) {
    if (response.status === 401) {
      clearToken();
      window.dispatchEvent(new Event("auth:unauthorized"));
    }
    throw new ApiError(
      body?.message || `请求失败（${response.status}）`,
      response.status,
      body?.code ?? -1,
      body?.data ?? null
    );
  }
  return body.data;
}
