export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T;
  timestamp: string;
}

export interface PageResult<T> {
  items: T[];
  total: number;
  page: number;
  size: number;
}

export interface User {
  id: number;
  username: string;
  phone?: string | null;
  nickname: string;
  email?: string | null;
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

export interface AuthResponse {
  tokenType: string;
  accessToken: string;
  expiresIn: number;
  user: User;
}

export interface CaptchaResponse {
  captchaId: string;
  imageBase64: string;
  expiresIn: number;
}

export interface SmsCodeResponse {
  message: string;
  expiresIn: number;
  cooldownSeconds: number;
}

export interface ProblemSummary {
  id: number;
  problemNo: number;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  category?: string | null;
  subcategory?: string | null;
  tags: string[];
  timeLimitMs: number;
  memoryLimitMb: number;
  source?: string | null;
}

export interface CategoryNode {
  name: string;
  count: number;
  children: CategoryNode[];
}

export interface SampleItem {
  input: string;
  output: string;
  explanation?: string | null;
}

export interface ProblemDetail {
  id: number;
  problemNo: number;
  title: string;
  difficulty: "EASY" | "MEDIUM" | "HARD";
  category?: string | null;
  subcategory?: string | null;
  description: string;
  inputFormat?: string | null;
  outputFormat?: string | null;
  constraints?: string | null;
  expectedComplexity?: string | null;
  timeLimitMs: number;
  memoryLimitMb: number;
  source?: string | null;
  sourceUrl?: string | null;
  license?: string | null;
  tags: string[];
  samples: SampleItem[];
  templates: Record<string, string>;
}
