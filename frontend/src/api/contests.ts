import { request } from "./http";
import type { PageResult } from "./types";

export type ContestStatus = "DRAFT" | "UPCOMING" | "RUNNING" | "ENDED";
export type ContestScope = "all" | "upcoming" | "running" | "ended";

export interface ContestSummary {
  id: number;
  title: string;
  startAt: string;
  endAt: string;
  status: ContestStatus;
  ruleType: string;
  registeredCount: number;
  problemCount: number;
}

export interface ContestProblemItem {
  label: string;
  problemNo: number | null;
  title: string | null;
  difficulty: string | null;
  solvedCount: number;
  myStatus: "AC" | "TRIED" | null;
}

export interface ContestDetail extends ContestSummary {
  description: string | null;
  createdBy: number | null;
  registered: boolean;
  problems: ContestProblemItem[];
}

export interface ContestRankCell {
  label: string;
  accepted: boolean;
  wrongAttempts: number;
  acceptedMinutes: number | null;
}

export interface ContestRankItem {
  rank: number;
  userId: number;
  username: string | null;
  nickname: string;
  avatarUrl: string | null;
  solvedCount: number;
  penalty: number;
  lastAcceptedMinutes: number | null;
  cells: ContestRankCell[];
}

export interface ContestUpsertPayload {
  title: string;
  description?: string | null;
  startAt: string;
  endAt: string;
  problemNos: number[];
}

export interface ContestRegisterResult {
  registered: boolean;
  registeredCount: number;
}

export function fetchContests(scope: ContestScope = "all", page = 1, size = 12): Promise<PageResult<ContestSummary>> {
  const params = new URLSearchParams({ scope, page: String(page), size: String(size) });
  return request<PageResult<ContestSummary>>(`/contests?${params.toString()}`);
}

export function fetchContest(id: number | string): Promise<ContestDetail> {
  return request<ContestDetail>(`/contests/${id}`);
}

export function registerContest(id: number | string): Promise<ContestRegisterResult> {
  return request<ContestRegisterResult>(`/contests/${id}/register`, { method: "POST" });
}

export function fetchContestRanking(id: number | string): Promise<ContestRankItem[]> {
  return request<ContestRankItem[]>(`/contests/${id}/ranking`);
}

/** 普通用户从题库选题直接创建并发布比赛。 */
export function createUserContest(payload: ContestUpsertPayload): Promise<ContestDetail> {
  return request<ContestDetail>("/contests", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

/** 创建者删除自己尚未开始的比赛。 */
export function deleteUserContest(id: number | string): Promise<void> {
  return request<void>(`/contests/${id}`, { method: "DELETE" });
}

export function fetchAdminContests(page = 1, size = 20): Promise<PageResult<ContestSummary>> {
  const params = new URLSearchParams({ page: String(page), size: String(size) });
  return request<PageResult<ContestSummary>>(`/admin/contests?${params.toString()}`);
}

export function fetchAdminContest(id: number | string): Promise<ContestDetail> {
  return request<ContestDetail>(`/admin/contests/${id}`);
}

export function createContest(payload: ContestUpsertPayload): Promise<ContestDetail> {
  return request<ContestDetail>("/admin/contests", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function updateContest(id: number | string, payload: ContestUpsertPayload): Promise<ContestDetail> {
  return request<ContestDetail>(`/admin/contests/${id}`, {
    method: "PUT",
    body: JSON.stringify(payload)
  });
}

export function deleteContest(id: number | string): Promise<void> {
  return request<void>(`/admin/contests/${id}`, { method: "DELETE" });
}

export function publishContest(id: number | string, published: boolean): Promise<ContestSummary> {
  return request<ContestSummary>(`/admin/contests/${id}/publish`, {
    method: "POST",
    body: JSON.stringify({ published })
  });
}
