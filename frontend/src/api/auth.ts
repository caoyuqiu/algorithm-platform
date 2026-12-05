import { request } from "./http";
import type { AuthResponse, CaptchaResponse, SmsCodeResponse, User } from "./types";

export interface LoginPayload {
  account: string;
  password: string;
  captchaId: string;
  captchaCode: string;
}

export interface RegisterPayload {
  phone: string;
  password: string;
  nickname?: string;
  smsCode: string;
}

export interface LocalRegisterPayload {
  username: string;
  password: string;
  nickname?: string;
}

export interface BootstrapPayload {
  username: string;
  nickname: string;
  password: string;
}

export interface BootstrapStatus {
  initialized: boolean;
  registrationEnabled: boolean;
}

export function fetchCaptcha(): Promise<CaptchaResponse> {
  return request<CaptchaResponse>("/auth/captcha");
}

export function sendSmsCode(phone: string, scene: "register" | "reset" | "login" | "change-phone"): Promise<SmsCodeResponse> {
  return request<SmsCodeResponse>("/auth/sms-code", {
    method: "POST",
    body: JSON.stringify({ phone, scene })
  });
}

export interface ResetPasswordPayload {
  phone: string;
  smsCode: string;
  newPassword: string;
}

export function resetPassword(payload: ResetPasswordPayload): Promise<void> {
  return request<void>("/auth/reset-password", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function login(payload: LoginPayload): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/login", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function register(payload: RegisterPayload): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function smsLogin(phone: string, smsCode: string): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/login/sms", {
    method: "POST",
    body: JSON.stringify({ phone, smsCode })
  });
}

export function getMe(): Promise<User> {
  return request<User>("/users/me");
}

/** 启动探测：系统是否已初始化、是否开放注册。 */
export function fetchBootstrapStatus(): Promise<BootstrapStatus> {
  return request<BootstrapStatus>("/auth/bootstrap-status");
}

/** 首次启动创建管理员。 */
export function bootstrapAdmin(payload: BootstrapPayload): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/bootstrap", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

/** 桌面版本地注册（用户名 + 密码）。 */
export function registerLocal(payload: LocalRegisterPayload): Promise<AuthResponse> {
  return request<AuthResponse>("/auth/register/local", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}
