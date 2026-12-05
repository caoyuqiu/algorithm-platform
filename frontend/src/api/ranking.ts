import { request } from "./http";
import type { PageResult } from "./types";

export interface RankingItem {
  rank: number;
  userId: number;
  username?: string | null;
  nickname: string;
  avatarUrl?: string | null;
  solvedCount: number;
  acceptedCount: number;
  submitCount: number;
}

export type RankingType = "total" | "weekly";

export function fetchRanking(type: RankingType, page = 1, size = 50): Promise<PageResult<RankingItem>> {
  const params = new URLSearchParams({ type, page: String(page), size: String(size) });
  return request<PageResult<RankingItem>>(`/ranking?${params.toString()}`);
}
