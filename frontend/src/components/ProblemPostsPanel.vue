<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useRoute } from "vue-router";
import MarkdownView from "./MarkdownView.vue";
import { useAuthStore } from "../stores/auth";
import { ApiError } from "../api/http";
import type { PageResult } from "../api/types";
import {
  createComment,
  createPost,
  deleteComment,
  deletePost,
  fetchComments,
  fetchPost,
  fetchPosts,
  likeComment,
  markPostViewed,
  moderatePost,
  votePost
} from "../api/community";
import type {
  PostAuthor,
  PostComment,
  PostDetail,
  PostSort,
  PostSummary,
  PostType
} from "../api/community";

const props = defineProps<{
  problemNo: number;
  type: PostType;
  problemTitle?: string;
  focusPostId?: number | null;
}>();

const auth = useAuthStore();
const route = useRoute();

const isSolution = computed(() => props.type === "SOLUTION");
const typeLabel = computed(() => (isSolution.value ? "题解" : "讨论"));
const loginLink = computed(() => ({ path: "/login", query: { redirect: route.fullPath } }));
const isAdmin = computed(() => auth.user?.role === "ADMIN");

const sort = ref<PostSort>("new");
const items = ref<PostSummary[]>([]);
const total = ref(0);
const page = ref(1);
const size = 10;
const loading = ref(false);
const error = ref("");

const composing = ref(false);
const preview = ref(false);
const formTitle = ref("");
const formContent = ref("");
const formLanguage = ref("CPP");
const submitting = ref(false);
const formError = ref("");

const activePost = ref<PostDetail | null>(null);
const detailLoading = ref(false);
const voting = ref(false);

const comments = ref<PostComment[]>([]);
const commentsTotal = ref(0);
const commentsPage = ref(1);
const commentsLoading = ref(false);
const commentError = ref("");
const commentText = ref("");
const commentSubmitting = ref(false);
const replyTo = ref<{ topId: number; target: PostComment } | null>(null);
const replyText = ref("");

const languageOptions = ["CPP", "C", "JAVA", "PYTHON"];
const languageLabels: Record<string, string> = {
  CPP: "C++17",
  C: "C17",
  JAVA: "Java 17",
  PYTHON: "Python 3.12"
};

function fmtDate(value: string) {
  if (!value) return "-";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  const diff = (Date.now() - date.getTime()) / 1000;
  if (diff < 60) return "刚刚";
  if (diff < 3600) return `${Math.floor(diff / 60)} 分钟前`;
  if (diff < 86400) return `${Math.floor(diff / 3600)} 小时前`;
  if (diff < 86400 * 7) return `${Math.floor(diff / 86400)} 天前`;
  return value.replace("T", " ").slice(0, 16);
}

function initial(author: PostAuthor) {
  return (author?.nickname || author?.username || "?").slice(0, 1).toUpperCase();
}

function langLabel(language: string | null) {
  if (!language) return "";
  return languageLabels[language] || language;
}

function errorText(ex: unknown, fallback: string) {
  return ex instanceof ApiError ? ex.message : fallback;
}

/* ---------------- 列表 ---------------- */
async function loadList(targetPage = 1, append = false) {
  if (!props.problemNo) return;
  loading.value = true;
  error.value = "";
  try {
    const data: PageResult<PostSummary> = await fetchPosts(props.problemNo, props.type, sort.value, targetPage, size);
    items.value = append ? [...items.value, ...data.items] : data.items;
    total.value = data.total;
    page.value = data.page;
  } catch (ex) {
    error.value = errorText(ex, `${typeLabel.value}加载失败`);
  } finally {
    loading.value = false;
  }
}

function switchSort(next: PostSort) {
  if (sort.value === next) return;
  sort.value = next;
  loadList(1);
}

function loadMore() {
  if (loading.value) return;
  loadList(page.value + 1, true);
}

async function resetPanel() {
  items.value = [];
  total.value = 0;
  page.value = 1;
  activePost.value = null;
  comments.value = [];
  commentsTotal.value = 0;
  composing.value = false;
  formError.value = "";
  commentError.value = "";
  replyTo.value = null;
  await loadList(1);
  if (props.focusPostId) {
    await openPost(props.focusPostId);
  }
}

watch(
  () => [props.problemNo, props.type],
  () => resetPanel(),
  { immediate: true }
);

/* ---------------- 发布 ---------------- */
function openCompose() {
  if (!auth.isLoggedIn) return;
  composing.value = true;
  formError.value = "";
}

function closeCompose() {
  composing.value = false;
  preview.value = false;
  formError.value = "";
}

async function submitPost() {
  if (!formTitle.value.trim()) {
    formError.value = "请填写标题";
    return;
  }
  if (!formContent.value.trim()) {
    formError.value = "请填写正文";
    return;
  }
  submitting.value = true;
  formError.value = "";
  try {
    const created = await createPost(props.problemNo, props.type, {
      title: formTitle.value.trim(),
      content: formContent.value,
      language: isSolution.value ? formLanguage.value : null
    });
    formTitle.value = "";
    formContent.value = "";
    closeCompose();
    await loadList(1);
    await openPost(created.id);
  } catch (ex) {
    formError.value = errorText(ex, "发布失败，请稍后再试");
  } finally {
    submitting.value = false;
  }
}

/* ---------------- 详情 ---------------- */
async function openPost(postId: number) {
  detailLoading.value = true;
  commentError.value = "";
  comments.value = [];
  commentsTotal.value = 0;
  commentsPage.value = 1;
  replyTo.value = null;
  commentText.value = "";
  try {
    const detail = await fetchPost(postId);
    activePost.value = detail;
    markPostViewed(postId).then(() => {
      detail.viewCount += 1;
      const row = items.value.find((item) => item.id === postId);
      if (row) row.viewCount += 1;
    }).catch(() => undefined);
    await loadComments(1);
  } catch (ex) {
    error.value = errorText(ex, "内容加载失败");
    activePost.value = null;
  } finally {
    detailLoading.value = false;
  }
}

function backToList() {
  activePost.value = null;
  comments.value = [];
  loadList(1);
}

async function vote(value: number) {
  if (!activePost.value || !auth.isLoggedIn || voting.value) return;
  voting.value = true;
  try {
    const result = await votePost(activePost.value.id, value);
    activePost.value.likeCount = result.likeCount;
    activePost.value.dislikeCount = result.dislikeCount;
    activePost.value.myVote = result.myVote;
    const row = items.value.find((item) => item.id === activePost.value?.id);
    if (row) {
      row.likeCount = result.likeCount;
      row.dislikeCount = result.dislikeCount;
      row.myVote = result.myVote;
    }
  } catch (ex) {
    error.value = errorText(ex, "操作失败");
  } finally {
    voting.value = false;
  }
}

async function removePost() {
  if (!activePost.value) return;
  if (!window.confirm(`确定删除这条${typeLabel.value}吗？删除后不可恢复。`)) return;
  try {
    await deletePost(activePost.value.id);
    activePost.value = null;
    await loadList(1);
  } catch (ex) {
    error.value = errorText(ex, "删除失败");
  }
}

async function toggleModeration(field: "pinned" | "featured" | "hidden") {
  if (!activePost.value) return;
  const current = activePost.value[field];
  try {
    const updated = await moderatePost(activePost.value.id, { [field]: !current });
    activePost.value = updated;
    await loadList(1);
  } catch (ex) {
    error.value = errorText(ex, "操作失败");
  }
}

/* ---------------- 评论 ---------------- */
async function loadComments(targetPage: number, append = false) {
  if (!activePost.value) return;
  commentsLoading.value = true;
  commentError.value = "";
  try {
    const data = await fetchComments(activePost.value.id, targetPage, 20);
    comments.value = append ? [...comments.value, ...data.items] : data.items;
    commentsTotal.value = data.total;
    commentsPage.value = data.page;
  } catch (ex) {
    commentError.value = errorText(ex, "评论加载失败");
  } finally {
    commentsLoading.value = false;
  }
}

function myAuthor(): PostAuthor {
  return {
    id: auth.user?.id ?? null,
    username: auth.user?.username ?? "",
    nickname: auth.user?.nickname ?? "我",
    avatarUrl: auth.user?.avatarUrl ?? null
  };
}

async function submitComment() {
  if (!activePost.value || !commentText.value.trim() || commentSubmitting.value) return;
  commentSubmitting.value = true;
  commentError.value = "";
  try {
    const created = await createComment(activePost.value.id, { content: commentText.value.trim() });
    comments.value = [{ ...created, author: myAuthor(), replies: created.replies ?? [] }, ...comments.value];
    commentsTotal.value += 1;
    activePost.value.commentCount += 1;
    commentText.value = "";
  } catch (ex) {
    commentError.value = errorText(ex, "评论失败");
  } finally {
    commentSubmitting.value = false;
  }
}

function startReply(top: PostComment, target: PostComment) {
  if (!auth.isLoggedIn) return;
  replyTo.value = { topId: top.id, target };
  replyText.value = "";
}

function cancelReply() {
  replyTo.value = null;
  replyText.value = "";
}

async function submitReply() {
  if (!activePost.value || !replyTo.value || !replyText.value.trim() || commentSubmitting.value) return;
  commentSubmitting.value = true;
  commentError.value = "";
  const { topId, target } = replyTo.value;
  try {
    const created = await createComment(activePost.value.id, {
      content: replyText.value.trim(),
      parentId: target.id
    });
    const top = comments.value.find((item) => item.id === topId);
    if (top) {
      top.replies = [...top.replies, { ...created, author: myAuthor(), replies: [] }];
    }
    commentsTotal.value += 1;
    activePost.value.commentCount += 1;
    cancelReply();
  } catch (ex) {
    commentError.value = errorText(ex, "回复失败");
  } finally {
    commentSubmitting.value = false;
  }
}

async function toggleCommentLike(comment: PostComment) {
  if (!auth.isLoggedIn) return;
  try {
    const result = await likeComment(comment.id);
    comment.liked = result.liked;
    comment.likeCount = result.likeCount;
  } catch (ex) {
    commentError.value = errorText(ex, "操作失败");
  }
}

function canDeleteComment(comment: PostComment) {
  return auth.isLoggedIn && (isAdmin.value || comment.author.id === auth.user?.id);
}

async function removeComment(top: PostComment | null, comment: PostComment) {
  if (!activePost.value) return;
  if (!window.confirm("确定删除这条评论吗？")) return;
  try {
    await deleteComment(comment.id);
    if (top) {
      top.replies = top.replies.filter((item) => item.id !== comment.id);
      commentsTotal.value = Math.max(0, commentsTotal.value - 1);
      activePost.value.commentCount = Math.max(0, activePost.value.commentCount - 1);
    } else {
      const removed = comments.value.find((item) => item.id === comment.id);
      const removedCount = 1 + (removed?.replies.length ?? 0);
      comments.value = comments.value.filter((item) => item.id !== comment.id);
      commentsTotal.value = Math.max(0, commentsTotal.value - removedCount);
      activePost.value.commentCount = Math.max(0, activePost.value.commentCount - removedCount);
    }
  } catch (ex) {
    commentError.value = errorText(ex, "删除失败");
  }
}
</script>

<template>
  <div class="community">
    <!-- ================= 列表 ================= -->
    <template v-if="!activePost">
      <!-- ================= 发布 ================= -->
      <div v-if="composing" class="card c-compose">
        <div class="c-compose-head">
          <div>
            <h3 class="c-compose-title">写{{ typeLabel }}</h3>
            <p class="c-compose-sub">{{ problemTitle || `题目 #${problemNo}` }}</p>
          </div>
          <button class="c-back" type="button" @click="closeCompose">← 返回{{ typeLabel }}列表</button>
        </div>

        <label class="c-field">
          <span class="c-field-label">标题</span>
          <input
            v-model="formTitle"
            class="c-input"
            maxlength="120"
            :placeholder="`给这条${typeLabel}起个标题`"
          />
        </label>

        <label v-if="isSolution" class="c-field">
          <span class="c-field-label">代码语言</span>
          <select v-model="formLanguage" class="c-select">
            <option v-for="lang in languageOptions" :key="lang" :value="lang">{{ languageLabels[lang] }}</option>
          </select>
        </label>

        <div class="c-field">
          <div class="c-field-head">
            <span class="c-field-label">正文</span>
            <div class="c-compose-tabs">
              <button type="button" :class="{ active: !preview }" @click="preview = false">编辑</button>
              <button type="button" :class="{ active: preview }" @click="preview = true">预览</button>
            </div>
          </div>
          <textarea
            v-if="!preview"
            v-model="formContent"
            class="c-textarea"
            rows="14"
            maxlength="20000"
            placeholder="支持 Markdown：## 标题、**加粗**、- 列表、```cpp 代码块```"
          ></textarea>
          <div v-else class="c-preview">
            <MarkdownView :content="formContent" />
          </div>
        </div>

        <div v-if="formError" class="form-error">{{ formError }}</div>
        <div class="c-compose-actions">
          <span class="text-muted text-xs">支持 Markdown · {{ formContent.length }}/20000</span>
          <div class="c-compose-btns">
            <button class="btn btn-ghost btn-sm" type="button" @click="closeCompose">取消</button>
            <button class="btn btn-primary btn-sm" type="button" :disabled="submitting" @click="submitPost">
              {{ submitting ? "发布中…" : "发布" }}
            </button>
          </div>
        </div>
      </div>

      <!-- ================= 列表 ================= -->
      <template v-else>
      <div class="c-head">
        <div class="c-head-main">
          <h3 class="c-title">全部{{ typeLabel }}<span v-if="total" class="c-count">{{ total }}</span></h3>
          <div class="c-sort">
            <button type="button" :class="{ active: sort === 'new' }" @click="switchSort('new')">最新</button>
            <button type="button" :class="{ active: sort === 'hot' }" @click="switchSort('hot')">最热</button>
          </div>
        </div>
        <button v-if="auth.isLoggedIn" class="btn btn-primary btn-sm" type="button" @click="openCompose">
          写{{ typeLabel }}
        </button>
        <router-link v-else class="btn btn-ghost btn-sm" :to="loginLink">登录后发{{ typeLabel }}</router-link>
      </div>

      <div v-if="error" class="form-error">{{ error }}</div>

      <div v-if="loading && !items.length" class="c-empty">加载中…</div>
      <div v-else-if="!items.length" class="c-empty">
        <p>还没有{{ typeLabel }}，来发布第一条吧。</p>
      </div>
      <div v-else class="c-list">
        <article
          v-for="item in items"
          :key="item.id"
          class="c-item"
          :class="{ pinned: item.pinned }"
          @click="openPost(item.id)"
        >
          <div class="c-item-head">
            <span v-if="item.pinned" class="c-badge c-badge-blue">置顶</span>
            <span v-if="item.featured" class="c-badge c-badge-amber">精选</span>
            <h4 class="c-item-title">{{ item.title }}</h4>
            <span v-if="item.language" class="c-lang">{{ langLabel(item.language) }}</span>
          </div>
          <p class="c-excerpt">{{ item.excerpt || "（无摘要）" }}</p>
          <div class="c-item-foot">
            <span class="c-author">
              <span class="c-avatar">{{ initial(item.author) }}</span>
              {{ item.author.nickname }}
            </span>
            <span class="c-time">{{ fmtDate(item.createdAt) }}</span>
            <span class="c-meta">
              <span :class="{ 'is-on': item.myVote === 1 }">👍 {{ item.likeCount }}</span>
              <span v-if="isSolution" :class="{ 'is-on': item.myVote === -1 }">👎 {{ item.dislikeCount }}</span>
              <span>💬 {{ item.commentCount }}</span>
              <span>👁 {{ item.viewCount }}</span>
            </span>
          </div>
        </article>
      </div>

      <div v-if="items.length < total" class="c-more">
        <button class="btn btn-ghost btn-sm" type="button" :disabled="loading" @click="loadMore">
          {{ loading ? "加载中…" : `加载更多（${items.length}/${total}）` }}
        </button>
      </div>
      </template>
    </template>

    <!-- ================= 详情 ================= -->
    <template v-else>
      <div class="c-detail-head">
        <button class="c-back" type="button" @click="backToList">← 返回{{ typeLabel }}列表</button>
      </div>

      <div v-if="detailLoading" class="c-empty">加载中…</div>

      <template v-else>
        <article class="card c-detail">
          <div class="c-item-head">
            <span v-if="activePost.pinned" class="c-badge c-badge-blue">置顶</span>
            <span v-if="activePost.featured" class="c-badge c-badge-amber">精选</span>
            <h3 class="c-detail-title">{{ activePost.title }}</h3>
            <span v-if="activePost.language" class="c-lang">{{ langLabel(activePost.language) }}</span>
          </div>
          <div class="c-detail-meta">
            <span class="c-author">
              <span class="c-avatar">{{ initial(activePost.author) }}</span>
              {{ activePost.author.nickname }}
            </span>
            <span class="c-time">{{ fmtDate(activePost.createdAt) }}</span>
            <span class="c-time">👁 {{ activePost.viewCount }}</span>
          </div>

          <MarkdownView class="c-detail-body" :content="activePost.content" />

          <div class="c-detail-actions">
            <button
              v-if="isSolution"
              class="c-vote"
              :class="{ 'is-on': activePost.myVote === 1 }"
              type="button"
              :disabled="voting || !auth.isLoggedIn"
              @click="vote(1)"
            >
              👍 赞 {{ activePost.likeCount }}
            </button>
            <button
              v-if="isSolution"
              class="c-vote"
              :class="{ 'is-on': activePost.myVote === -1 }"
              type="button"
              :disabled="voting || !auth.isLoggedIn"
              @click="vote(-1)"
            >
              👎 踩 {{ activePost.dislikeCount }}
            </button>
            <button
              v-else
              class="c-vote"
              :class="{ 'is-on': activePost.myVote === 1 }"
              type="button"
              :disabled="voting || !auth.isLoggedIn"
              @click="vote(1)"
            >
              👍 点赞 {{ activePost.likeCount }}
            </button>
            <span class="c-action-gap"></span>
            <template v-if="isAdmin">
              <button class="c-mini" type="button" @click="toggleModeration('pinned')">
                {{ activePost.pinned ? "取消置顶" : "置顶" }}
              </button>
              <button class="c-mini" type="button" @click="toggleModeration('featured')">
                {{ activePost.featured ? "取消精选" : "设为精选" }}
              </button>
              <button class="c-mini danger" type="button" @click="toggleModeration('hidden')">
                {{ activePost.hidden ? "取消隐藏" : "隐藏" }}
              </button>
            </template>
            <button
              v-if="isAdmin || activePost.author.id === auth.user?.id"
              class="c-mini danger"
              type="button"
              @click="removePost"
            >
              删除
            </button>
          </div>
          <div v-if="!auth.isLoggedIn" class="c-login-tip">
            <router-link :to="loginLink">登录</router-link> 后可点赞、评论与发布{{ typeLabel }}。
          </div>
        </article>

        <!-- 评论 -->
        <section class="card c-comments">
          <div class="c-comments-head">
            <h4>评论 <span class="c-count">{{ activePost.commentCount }}</span></h4>
          </div>

          <div v-if="auth.isLoggedIn" class="c-comment-compose">
            <textarea
              v-model="commentText"
              class="c-textarea sm"
              rows="3"
              maxlength="2000"
              placeholder="友善交流，支持 Markdown"
            ></textarea>
            <div class="c-comment-actions">
              <span class="text-muted text-xs">{{ commentText.length }}/2000</span>
              <button
                class="btn btn-primary btn-sm"
                type="button"
                :disabled="commentSubmitting || !commentText.trim()"
                @click="submitComment"
              >
                {{ commentSubmitting ? "提交中…" : "发表评论" }}
              </button>
            </div>
          </div>
          <div v-else class="c-login-tip">
            <router-link :to="loginLink">登录</router-link> 后参与评论。
          </div>

          <div v-if="commentError" class="form-error">{{ commentError }}</div>

          <div v-if="!comments.length && !commentsLoading" class="c-empty sm">还没有评论，来抢沙发～</div>

          <ul class="c-comment-list">
            <li v-for="top in comments" :key="top.id" class="c-comment">
              <div class="c-comment-main">
                <span class="c-avatar sm">{{ initial(top.author) }}</span>
                <div class="c-comment-body">
                  <div class="c-comment-meta">
                    <b>{{ top.author.nickname }}</b>
                    <span class="c-time">{{ fmtDate(top.createdAt) }}</span>
                  </div>
                  <MarkdownView class="c-comment-text" :content="top.content" />
                  <div class="c-comment-ops">
                    <button type="button" :class="{ 'is-on': top.liked }" @click="toggleCommentLike(top)">
                      👍 {{ top.likeCount || "赞" }}
                    </button>
                    <button type="button" @click="startReply(top, top)">回复</button>
                    <button v-if="canDeleteComment(top)" type="button" class="danger" @click="removeComment(null, top)">
                      删除
                    </button>
                  </div>

                  <div v-if="replyTo && replyTo.topId === top.id" class="c-reply-box">
                    <div class="c-reply-target">回复 @{{ replyTo.target.author.nickname }}</div>
                    <textarea
                      v-model="replyText"
                      class="c-textarea sm"
                      rows="2"
                      maxlength="2000"
                      placeholder="写下你的回复…"
                    ></textarea>
                    <div class="c-comment-actions">
                      <button class="btn btn-ghost btn-sm" type="button" @click="cancelReply">取消</button>
                      <button
                        class="btn btn-primary btn-sm"
                        type="button"
                        :disabled="commentSubmitting || !replyText.trim()"
                        @click="submitReply"
                      >
                        {{ commentSubmitting ? "提交中…" : "回复" }}
                      </button>
                    </div>
                  </div>

                  <ul v-if="top.replies.length" class="c-reply-list">
                    <li v-for="reply in top.replies" :key="reply.id" class="c-reply">
                      <span class="c-avatar xs">{{ initial(reply.author) }}</span>
                      <div class="c-comment-body">
                        <div class="c-comment-meta">
                          <b>{{ reply.author.nickname }}</b>
                          <span v-if="reply.replyToNickname" class="c-reply-to">回复 @{{ reply.replyToNickname }}</span>
                          <span class="c-time">{{ fmtDate(reply.createdAt) }}</span>
                        </div>
                        <MarkdownView class="c-comment-text" :content="reply.content" />
                        <div class="c-comment-ops">
                          <button type="button" :class="{ 'is-on': reply.liked }" @click="toggleCommentLike(reply)">
                            👍 {{ reply.likeCount || "赞" }}
                          </button>
                          <button type="button" @click="startReply(top, reply)">回复</button>
                          <button
                            v-if="canDeleteComment(reply)"
                            type="button"
                            class="danger"
                            @click="removeComment(top, reply)"
                          >
                            删除
                          </button>
                        </div>
                      </div>
                    </li>
                  </ul>
                </div>
              </div>
            </li>
          </ul>

          <div v-if="comments.length < commentsTotal" class="c-more">
            <button
              class="btn btn-ghost btn-sm"
              type="button"
              :disabled="commentsLoading"
              @click="loadComments(commentsPage + 1, true)"
            >
              {{ commentsLoading ? "加载中…" : "加载更多评论" }}
            </button>
          </div>
        </section>
      </template>
    </template>
  </div>
</template>

<style scoped>
.community { display: flex; flex-direction: column; gap: 14px; }
.text-muted { color: #98a2b3; }
.text-xs { font-size: 12px; }

.c-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap; }
.c-head-main { display: flex; align-items: center; gap: 16px; }
.c-title { margin: 0; font-size: 16px; color: #101828; }
.c-count { margin-left: 6px; font-size: 12px; font-weight: 600; color: #2563eb; background: #eff4ff; border-radius: 999px; padding: 1px 8px; }
.c-sort { display: inline-flex; background: #f2f4f7; border-radius: 8px; padding: 2px; }
.c-sort button { border: none; background: none; padding: 4px 12px; border-radius: 6px; font-size: 12.5px; color: #475467; cursor: pointer; }
.c-sort button.active { background: #fff; color: #2563eb; font-weight: 600; box-shadow: 0 1px 2px rgba(16, 24, 40, .12); }

.card { background: #fff; border: 1px solid #eaecf0; border-radius: 12px; padding: 18px; }
.c-compose { display: flex; flex-direction: column; gap: 16px; padding: 22px; }
.c-compose-head { display: flex; align-items: flex-start; justify-content: space-between; gap: 12px; padding-bottom: 14px; border-bottom: 1px solid #f2f4f7; }
.c-compose-title { margin: 0; font-size: 17px; color: #101828; }
.c-compose-sub { margin: 4px 0 0; font-size: 12.5px; color: #98a2b3; }
.c-field { display: flex; flex-direction: column; gap: 7px; }
.c-field-label { font-size: 12.5px; font-weight: 600; color: #475467; }
.c-field-head { display: flex; align-items: center; justify-content: space-between; }
.c-compose-tabs { display: inline-flex; gap: 4px; }
.c-compose-tabs button { border: none; background: #f2f4f7; color: #475467; font-size: 12px; padding: 4px 12px; border-radius: 6px; cursor: pointer; }
.c-compose-tabs button.active { background: #2563eb; color: #fff; }
.c-input, .c-textarea, .c-select {
  width: 100%; border: 1px solid #d0d5dd; border-radius: 8px; padding: 9px 12px;
  font-size: 13.5px; color: #101828; outline: none; background: #fff; font-family: inherit;
}
.c-input:focus, .c-textarea:focus, .c-select:focus { border-color: #2563eb; box-shadow: 0 0 0 3px rgba(37, 99, 235, .12); }
.c-textarea { resize: vertical; line-height: 1.6; }
.c-textarea.sm { padding: 8px 10px; font-size: 13px; }
.c-select { width: 180px; padding: 7px 10px; }
.c-preview { border: 1px solid #eaecf0; border-radius: 8px; padding: 6px 14px; background: #fcfcfd; min-height: 320px; }
.c-compose-actions { display: flex; align-items: center; justify-content: space-between; padding-top: 4px; }
.c-compose-btns { display: flex; gap: 8px; }

.c-list { display: flex; flex-direction: column; gap: 10px; }
.c-item { background: #fff; border: 1px solid #eaecf0; border-radius: 12px; padding: 16px 18px; cursor: pointer; transition: border-color .15s, box-shadow .15s; }
.c-item:hover { border-color: #bfdbfe; box-shadow: 0 2px 10px rgba(37, 99, 235, .08); }
.c-item.pinned { border-color: #bfdbfe; background: #fbfdff; }
.c-item-head { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
.c-item-title { margin: 0; font-size: 15px; color: #101828; font-weight: 650; }
.c-badge { font-size: 10.5px; padding: 1px 7px; border-radius: 5px; font-weight: 600; flex-shrink: 0; }
.c-badge-blue { background: #eff4ff; color: #2563eb; }
.c-badge-amber { background: #fff7e6; color: #b54708; }
.c-lang { margin-left: auto; font-size: 11px; color: #667085; background: #f2f4f7; border-radius: 5px; padding: 1px 7px; }
.c-excerpt { margin: 8px 0 10px; font-size: 13px; color: #667085; line-height: 1.6; display: -webkit-box; -webkit-line-clamp: 2; -webkit-box-orient: vertical; overflow: hidden; }
.c-item-foot { display: flex; align-items: center; gap: 12px; font-size: 12px; color: #98a2b3; }
.c-author { display: inline-flex; align-items: center; gap: 6px; color: #475467; font-weight: 500; }
.c-avatar { width: 22px; height: 22px; border-radius: 50%; background: linear-gradient(135deg, #dbeafe, #bfdbfe); color: #2563eb; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 700; flex-shrink: 0; }
.c-avatar.sm { width: 26px; height: 26px; font-size: 12px; }
.c-avatar.xs { width: 20px; height: 20px; font-size: 10px; }
.c-meta { margin-left: auto; display: flex; gap: 12px; }
.c-meta span.is-on { color: #2563eb; font-weight: 600; }

.c-more { display: flex; justify-content: center; padding: 4px 0; }
.c-empty { text-align: center; color: #98a2b3; font-size: 13px; padding: 28px 0; }
.c-empty.sm { padding: 16px 0; }

.c-detail-head { display: flex; }
.c-back { border: none; background: none; color: #667085; font-size: 13px; cursor: pointer; padding: 2px 0; }
.c-back:hover { color: #2563eb; }
.c-detail { display: flex; flex-direction: column; gap: 12px; }
.c-detail-title { margin: 0; font-size: 20px; color: #101828; line-height: 1.4; }
.c-detail-meta { display: flex; align-items: center; gap: 14px; font-size: 12.5px; color: #98a2b3; }
.c-detail-body { padding: 4px 0 8px; border-top: 1px solid #f2f4f7; }
.c-detail-actions { display: flex; align-items: center; gap: 8px; padding-top: 10px; border-top: 1px solid #f2f4f7; flex-wrap: wrap; }
.c-action-gap { flex: 1; }
.c-vote { border: 1px solid #d0d5dd; background: #fff; border-radius: 8px; padding: 6px 14px; font-size: 13px; color: #475467; cursor: pointer; }
.c-vote:hover:not(:disabled) { border-color: #2563eb; color: #2563eb; }
.c-vote.is-on { background: #eff4ff; border-color: #2563eb; color: #2563eb; font-weight: 600; }
.c-vote:disabled { opacity: .6; cursor: not-allowed; }
.c-mini { border: 1px solid #d0d5dd; background: #fff; border-radius: 7px; padding: 5px 10px; font-size: 12px; color: #475467; cursor: pointer; }
.c-mini:hover { border-color: #2563eb; color: #2563eb; }
.c-mini.danger:hover { border-color: #ef4444; color: #ef4444; }
.c-login-tip { font-size: 12.5px; color: #98a2b3; background: #f9fafb; border-radius: 8px; padding: 8px 12px; }
.c-login-tip a { color: #2563eb; text-decoration: none; }

.c-comments { display: flex; flex-direction: column; gap: 12px; }
.c-comments-head h4 { margin: 0; font-size: 15px; color: #101828; }
.c-comment-compose { display: flex; flex-direction: column; gap: 8px; }
.c-comment-actions { display: flex; align-items: center; justify-content: flex-end; gap: 10px; }
.c-comment-list { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 16px; }
.c-comment { border-top: 1px solid #f2f4f7; padding-top: 14px; }
.c-comment-main { display: flex; gap: 10px; }
.c-comment-body { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 6px; }
.c-comment-meta { display: flex; align-items: center; gap: 8px; font-size: 12.5px; color: #475467; }
.c-reply-to { color: #98a2b3; }
.c-comment-text { font-size: 13.5px; }
.c-comment-ops { display: flex; gap: 14px; }
.c-comment-ops button { border: none; background: none; padding: 0; font-size: 12px; color: #98a2b3; cursor: pointer; }
.c-comment-ops button:hover { color: #2563eb; }
.c-comment-ops button.is-on { color: #2563eb; font-weight: 600; }
.c-comment-ops button.danger:hover { color: #ef4444; }
.c-reply-list { list-style: none; margin: 4px 0 0; padding: 10px 0 0 12px; border-left: 2px solid #f2f4f7; display: flex; flex-direction: column; gap: 12px; }
.c-reply { display: flex; gap: 8px; }
.c-reply-box { background: #f9fafb; border-radius: 8px; padding: 10px; display: flex; flex-direction: column; gap: 8px; }
.c-reply-target { font-size: 12px; color: #667085; }
</style>
