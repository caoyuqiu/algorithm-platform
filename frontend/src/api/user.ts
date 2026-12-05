import { request } from "./http";
import type { User } from "./types";

export interface UpdateProfilePayload {
  nickname?: string;
  avatarUrl?: string;
  bio?: string;
  location?: string;
  school?: string;
}

export function updateProfile(payload: UpdateProfilePayload): Promise<User> {
  return request<User>("/users/me", {
    method: "PATCH",
    body: JSON.stringify(payload)
  });
}

export interface ChangePasswordPayload {
  currentPassword: string;
  newPassword: string;
}

export interface ChangeEmailPayload {
  currentPassword: string;
  email: string;
}

export interface ChangePhonePayload {
  currentPassword: string;
  phone: string;
  smsCode: string;
}

export function changePassword(payload: ChangePasswordPayload): Promise<void> {
  return request<void>("/users/me/password", {
    method: "PUT",
    body: JSON.stringify(payload)
  });
}

export function changeEmail(payload: ChangeEmailPayload): Promise<User> {
  return request<User>("/users/me/email", {
    method: "PUT",
    body: JSON.stringify(payload)
  });
}

export function changePhone(payload: ChangePhonePayload): Promise<User> {
  return request<User>("/users/me/phone", {
    method: "PUT",
    body: JSON.stringify(payload)
  });
}

export async function uploadAvatar(file: File): Promise<{ url: string }> {
  const form = new FormData();
  form.append("file", file);
  return request<{ url: string }>("/upload/avatar", {
    method: "POST",
    body: form
  });
}
