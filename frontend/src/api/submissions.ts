import { request } from "./http";
import type { PageResult } from "./types";

export interface SubmissionCase {
  index: number;
  status: string;
  timeUsedMs: number | null;
  memoryUsedKb: number | null;
  message: string | null;
}

export interface Submission {
  id: number;
  problemNo: number | null;
  problemTitle: string | null;
  language: string;
  status: string;
  score: number | null;
  timeUsedMs: number | null;
  memoryUsedKb: number | null;
  compileMessage: string | null;
  sourceCode: string;
  createdAt: string;
  contestId?: number | null;
  cases: SubmissionCase[];
}

export interface CreateSubmissionPayload {
  problemNo: number;
  language: string;
  sourceCode: string;
  /** 比赛提交时传入比赛 ID */
  contestId?: number;
}

export function createSubmission(payload: CreateSubmissionPayload): Promise<Submission> {
  return request<Submission>("/submissions", {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function fetchSubmission(id: number | string): Promise<Submission> {
  return request<Submission>(`/submissions/${id}`);
}

export interface SubmissionSummary {
  id: number;
  problemNo: number | null;
  problemTitle: string | null;
  status: string;
  language: string;
  score: number | null;
  timeUsedMs: number | null;
  memoryUsedKb: number | null;
  createdAt: string;
  contestId?: number | null;
}

export function fetchMySubmissions(problemNo: number | string, contestId?: number | null): Promise<SubmissionSummary[]> {
  const suffix = contestId ? `&contestId=${contestId}` : "";
  return request<SubmissionSummary[]>(`/submissions?problemNo=${problemNo}${suffix}`);
}

export interface MineSubmissionsParams {
  page?: number;
  size?: number;
  status?: string;
  problemNo?: number | string;
}

export function fetchMySubmissionsPage(params: MineSubmissionsParams): Promise<PageResult<SubmissionSummary>> {
  const qs = new URLSearchParams();
  qs.set("page", String(params.page ?? 1));
  qs.set("size", String(params.size ?? 20));
  if (params.status) qs.set("status", params.status);
  if (params.problemNo != null && params.problemNo !== "") qs.set("problemNo", String(params.problemNo));
  return request<PageResult<SubmissionSummary>>(`/submissions/mine?${qs.toString()}`);
}
