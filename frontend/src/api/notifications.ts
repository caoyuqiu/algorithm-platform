import { request } from "./http";
import type { PageResult } from "./types";

export type NotificationType =
  | "REPLY"
  | "POST_LIKE"
  | "COMMENT_LIKE"
  | "CONTEST"
  | "CONTEST_REMINDER"
  | "SYSTEM";

export interface NotificationItem {
  id: number;
  type: NotificationType;
  title: string;
  content: string;
  link: string | null;
  actorId: number | null;
  actorName: string | null;
  actorAvatar: string | null;
  read: boolean;
  createdAt: string;
}

export interface UnreadCount {
  unread: number;
}

export function fetchNotifications(
  page = 1,
  size = 20,
  unreadOnly = false
): Promise<PageResult<NotificationItem>> {
  const qs = new URLSearchParams({
    page: String(page),
    size: String(size),
    unreadOnly: String(unreadOnly)
  });
  return request<PageResult<NotificationItem>>(`/notifications?${qs.toString()}`);
}

export function fetchUnreadCount(): Promise<UnreadCount> {
  return request<UnreadCount>("/notifications/unread-count");
}

export function markNotificationRead(id: number): Promise<void> {
  return request<void>(`/notifications/${id}/read`, { method: "POST" });
}

export function markAllNotificationsRead(): Promise<void> {
  return request<void>("/notifications/read-all", { method: "POST" });
}
