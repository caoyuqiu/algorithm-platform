import { request } from "./http";

export interface HeatmapDay {
  date: string;
  total: number;
  accepted: number;
}

export interface HeatmapResponse {
  userId: number;
  startDate: string;
  endDate: string;
  days: number;
  totalSubmissions: number;
  acceptedSubmissions: number;
  activeDays: number;
  currentStreak: number;
  longestStreak: number;
  items: HeatmapDay[];
}

export interface DifficultyStat {
  difficulty: string;
  solved: number;
  attempted: number;
}

export interface CategoryStat {
  category: string;
  solved: number;
  attempted: number;
}

export interface LanguageStat {
  language: string;
  total: number;
}

export interface TrendPoint {
  date: string;
  total: number;
  accepted: number;
}

export interface StatsOverview {
  userId: number;
  days: number;
  language: string | null;
  solvedCount: number;
  attemptedCount: number;
  totalSubmissions: number;
  acceptedSubmissions: number;
  acRate: number;
  currentStreak: number;
  longestStreak: number;
  totalProblems: number;
  difficulty: DifficultyStat[];
  categories: CategoryStat[];
  languages: LanguageStat[];
  languageOptions: LanguageStat[];
  trend: TrendPoint[];
}

export interface PublicUser {
  id: number;
  username: string;
  nickname: string;
  avatarUrl?: string | null;
  bio?: string | null;
  location?: string | null;
  school?: string | null;
  website?: string | null;
  role: string;
  solvedCount: number;
  submitCount: number;
  acceptedCount: number;
  createdAt: string;
}

export function fetchHeatmap(userId: number, days = 365, language?: string): Promise<HeatmapResponse> {
  const qs = new URLSearchParams({ days: String(days) });
  if (language) qs.set("language", language);
  return request<HeatmapResponse>(`/users/${userId}/stats/heatmap?${qs.toString()}`);
}

export function fetchStatsOverview(userId: number, days = 365, language?: string): Promise<StatsOverview> {
  const qs = new URLSearchParams({ days: String(days) });
  if (language) qs.set("language", language);
  return request<StatsOverview>(`/users/${userId}/stats/overview?${qs.toString()}`);
}

export function fetchPublicUser(userId: number): Promise<PublicUser> {
  return request<PublicUser>(`/users/${userId}/profile`);
}
