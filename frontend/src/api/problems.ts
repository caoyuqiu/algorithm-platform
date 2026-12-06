import { request } from "./http";
import type { CategoryNode, PageResult, ProblemDetail, ProblemSummary } from "./types";

export interface ProblemQuery {
  page?: number;
  size?: number;
  keyword?: string;
  difficulty?: string;
  category?: string;
  subcategory?: string;
}

export function fetchProblems(query: ProblemQuery = {}): Promise<PageResult<ProblemSummary>> {
  const params = new URLSearchParams();
  params.set("page", String(query.page ?? 1));
  params.set("size", String(query.size ?? 20));
  if (query.keyword?.trim()) params.set("keyword", query.keyword.trim());
  if (query.difficulty) params.set("difficulty", query.difficulty);
  if (query.category) params.set("category", query.category);
  if (query.subcategory) params.set("subcategory", query.subcategory);
  return request<PageResult<ProblemSummary>>(`/problems?${params.toString()}`);
}

export function fetchProblemCategories(): Promise<CategoryNode[]> {
  return request<CategoryNode[]>("/problems/categories");
}

export function fetchProblem(problemNo: number | string, contestId?: number | null): Promise<ProblemDetail> {
  const suffix = contestId ? `?contestId=${contestId}` : "";
  return request<ProblemDetail>(`/problems/${problemNo}${suffix}`);
}

export interface ProblemNavigation {
  prevNo: number | null;
  prevTitle: string | null;
  nextNo: number | null;
  nextTitle: string | null;
}

export function fetchProblemNavigation(problemNo: number | string): Promise<ProblemNavigation> {
  return request<ProblemNavigation>(`/problems/${problemNo}/navigation`);
}

export function fetchDaily(): Promise<ProblemDetail> {
  return request<ProblemDetail>("/problems/daily");
}

export interface RandomProblemQuery {
  keyword?: string;
  difficulty?: string;
  category?: string;
  subcategory?: string;
  /** 最近抽过的题号，后端会尽量避开。 */
  exclude?: number[];
}

export function fetchRandomProblem(query: RandomProblemQuery = {}): Promise<ProblemDetail> {
  const params = new URLSearchParams();
  if (query.keyword?.trim()) params.set("keyword", query.keyword.trim());
  if (query.difficulty) params.set("difficulty", query.difficulty);
  if (query.category) params.set("category", query.category);
  if (query.subcategory) params.set("subcategory", query.subcategory);
  if (query.exclude?.length) params.set("exclude", query.exclude.join(","));
  const qs = params.toString();
  return request<ProblemDetail>(`/problems/random${qs ? `?${qs}` : ""}`);
}
