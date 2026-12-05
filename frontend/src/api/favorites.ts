import { request } from "./http";
import type { PageResult, ProblemSummary } from "./types";

export interface FavoriteStatus {
  favorited: boolean;
}

export function toggleFavorite(problemNo: number): Promise<FavoriteStatus> {
  return request<FavoriteStatus>(`/favorites/${problemNo}`, { method: "POST" });
}

export function fetchFavoriteStatus(problemNo: number): Promise<FavoriteStatus> {
  return request<FavoriteStatus>(`/favorites/status?problemNo=${problemNo}`);
}

export function fetchFavorites(page = 1, size = 20): Promise<PageResult<ProblemSummary>> {
  return request<PageResult<ProblemSummary>>(`/favorites?page=${page}&size=${size}`);
}
