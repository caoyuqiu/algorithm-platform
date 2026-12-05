import { request } from "./http";
import type { PageResult } from "./types";

export type PostType = "SOLUTION" | "DISCUSSION";
export type PostSort = "new" | "hot";

export interface PostAuthor {
  id: number | null;
  username: string;
  nickname: string;
  avatarUrl?: string | null;
}

export interface PostSummary {
  id: number;
  problemNo: number | null;
  problemTitle?: string | null;
  type: PostType;
  title: string;
  excerpt: string;
  language: string | null;
  author: PostAuthor;
  likeCount: number;
  dislikeCount: number;
  commentCount: number;
  viewCount: number;
  pinned: boolean;
  featured: boolean;
  myVote: number;
  createdAt: string;
}

export interface PostDetail extends Omit<PostSummary, "excerpt"> {
  problemTitle: string | null;
  content: string;
  hidden: boolean;
  updatedAt: string | null;
}

export interface PostComment {
  id: number;
  content: string;
  author: PostAuthor;
  likeCount: number;
  liked: boolean;
  replyToNickname: string | null;
  createdAt: string;
  replies: PostComment[];
}

export interface CreatePostPayload {
  title: string;
  content: string;
  language?: string | null;
}

export interface PostVoteResult {
  likeCount: number;
  dislikeCount: number;
  myVote: number;
}

export interface CommentLikeResult {
  liked: boolean;
  likeCount: number;
}

export interface CommunityQuery {
  type?: PostType | "";
  sort: PostSort;
  problemNo?: number | null;
  keyword?: string;
  page?: number;
  size?: number;
}

export function fetchCommunityPosts(query: CommunityQuery): Promise<PageResult<PostSummary>> {
  const qs = new URLSearchParams({
    sort: query.sort,
    page: String(query.page ?? 1),
    size: String(query.size ?? 12)
  });
  if (query.type) qs.set("type", query.type);
  if (query.problemNo) qs.set("problemNo", String(query.problemNo));
  if (query.keyword?.trim()) qs.set("keyword", query.keyword.trim());
  return request<PageResult<PostSummary>>(`/posts?${qs.toString()}`);
}

export function fetchPosts(
  problemNo: number,
  type: PostType,
  sort: PostSort,
  page = 1,
  size = 10
): Promise<PageResult<PostSummary>> {
  const path = type === "SOLUTION" ? "solutions" : "discussions";
  const qs = new URLSearchParams({ sort, page: String(page), size: String(size) });
  return request<PageResult<PostSummary>>(`/problems/${problemNo}/${path}?${qs.toString()}`);
}

export function fetchPost(postId: number): Promise<PostDetail> {
  return request<PostDetail>(`/posts/${postId}`);
}

export function createPost(problemNo: number, type: PostType, payload: CreatePostPayload): Promise<PostDetail> {
  const path = type === "SOLUTION" ? "solutions" : "discussions";
  return request<PostDetail>(`/problems/${problemNo}/${path}`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function deletePost(postId: number): Promise<void> {
  return request<void>(`/posts/${postId}`, { method: "DELETE" });
}

export function votePost(postId: number, value: number): Promise<PostVoteResult> {
  return request<PostVoteResult>(`/posts/${postId}/vote`, {
    method: "POST",
    body: JSON.stringify({ value })
  });
}

export function markPostViewed(postId: number): Promise<void> {
  return request<void>(`/posts/${postId}/view`, { method: "POST" });
}

export function moderatePost(
  postId: number,
  payload: { pinned?: boolean; featured?: boolean; hidden?: boolean }
): Promise<PostDetail> {
  return request<PostDetail>(`/posts/${postId}/moderation`, {
    method: "PATCH",
    body: JSON.stringify(payload)
  });
}

export function fetchComments(postId: number, page = 1, size = 20): Promise<PageResult<PostComment>> {
  return request<PageResult<PostComment>>(`/posts/${postId}/comments?page=${page}&size=${size}`);
}

export function createComment(
  postId: number,
  payload: { content: string; parentId?: number | null }
): Promise<PostComment> {
  return request<PostComment>(`/posts/${postId}/comments`, {
    method: "POST",
    body: JSON.stringify(payload)
  });
}

export function deleteComment(commentId: number): Promise<void> {
  return request<void>(`/comments/${commentId}`, { method: "DELETE" });
}

export function likeComment(commentId: number): Promise<CommentLikeResult> {
  return request<CommentLikeResult>(`/comments/${commentId}/like`, { method: "POST" });
}
