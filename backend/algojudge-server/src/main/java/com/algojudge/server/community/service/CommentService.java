package com.algojudge.server.community.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.community.dto.AuthorBrief;
import com.algojudge.server.community.dto.CommentCreateRequest;
import com.algojudge.server.community.dto.CommentLikeResponse;
import com.algojudge.server.community.dto.CommentView;
import com.algojudge.server.community.entity.ProblemComment;
import com.algojudge.server.community.entity.ProblemCommentVote;
import com.algojudge.server.community.entity.ProblemPost;
import com.algojudge.server.community.mapper.ProblemCommentMapper;
import com.algojudge.server.community.mapper.ProblemCommentVoteMapper;
import com.algojudge.server.community.mapper.ProblemPostMapper;
import com.algojudge.server.notification.service.NotificationService;
import com.algojudge.server.security.AuthUser;
import com.algojudge.server.user.entity.User;
import com.algojudge.server.user.mapper.UserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.dao.DuplicateKeyException;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.LocalDateTime;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class CommentService {

    private static final String STATUS_PUBLISHED = "PUBLISHED";
    private static final int MAX_PAGE_SIZE = 50;

    private final ProblemCommentMapper commentMapper;
    private final ProblemCommentVoteMapper commentVoteMapper;
    private final ProblemPostMapper postMapper;
    private final PostService postService;
    private final UserMapper userMapper;
    private final NotificationService notificationService;

    /** 顶层评论分页返回，每条顶层评论附带全部回复。 */
    public PageResult<CommentView> list(Long postId, int page, int size, Long viewerId) {
        postService.requirePost(postId);
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        Page<ProblemComment> result = commentMapper.selectPage(new Page<>(safePage, safeSize),
                new LambdaQueryWrapper<ProblemComment>()
                        .eq(ProblemComment::getPostId, postId)
                        .isNull(ProblemComment::getParentId)
                        .eq(ProblemComment::getStatus, STATUS_PUBLISHED)
                        .orderByDesc(ProblemComment::getLikeCount)
                        .orderByAsc(ProblemComment::getId));
        List<ProblemComment> tops = result.getRecords();
        if (tops.isEmpty()) {
            return PageResult.of(List.of(), result.getTotal(), safePage, safeSize);
        }
        List<Long> topIds = tops.stream().map(ProblemComment::getId).toList();
        List<ProblemComment> replies = commentMapper.selectList(new LambdaQueryWrapper<ProblemComment>()
                .in(ProblemComment::getParentId, topIds)
                .eq(ProblemComment::getStatus, STATUS_PUBLISHED)
                .orderByAsc(ProblemComment::getId));
        Map<Long, List<ProblemComment>> repliesByTop = new HashMap<>();
        for (ProblemComment reply : replies) {
            repliesByTop.computeIfAbsent(reply.getParentId(), key -> new ArrayList<>()).add(reply);
        }
        Set<Long> userIds = new LinkedHashSet<>();
        tops.forEach(comment -> userIds.add(comment.getUserId()));
        replies.forEach(comment -> {
            userIds.add(comment.getUserId());
            if (comment.getReplyToUserId() != null) {
                userIds.add(comment.getReplyToUserId());
            }
        });
        Map<Long, User> users = loadUsers(new ArrayList<>(userIds));
        Map<Long, Boolean> likedIds = loadLiked(concatIds(tops, replies), viewerId);
        List<CommentView> items = new ArrayList<>(tops.size());
        for (ProblemComment top : tops) {
            List<CommentView> childViews = new ArrayList<>();
            for (ProblemComment reply : repliesByTop.getOrDefault(top.getId(), List.of())) {
                childViews.add(toView(reply, users, likedIds));
            }
            items.add(toView(top, users, likedIds, childViews));
        }
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    @Transactional
    public CommentView create(Long postId, Long userId, CommentCreateRequest request) {
        ProblemPost post = postService.requirePost(postId);
        if (!STATUS_PUBLISHED.equals(post.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "内容不存在或已隐藏");
        }
        ProblemComment comment = new ProblemComment();
        comment.setPostId(postId);
        comment.setUserId(userId);
        comment.setContent(request.content().trim());
        comment.setLikeCount(0);
        comment.setStatus(STATUS_PUBLISHED);
        comment.setCreatedAt(LocalDateTime.now());
        if (request.parentId() != null) {
            ProblemComment parent = commentMapper.selectById(request.parentId());
            if (parent == null || !postId.equals(parent.getPostId())
                    || !STATUS_PUBLISHED.equals(parent.getStatus())) {
                throw new BizException(ErrorCode.BAD_REQUEST, "被回复的评论不存在");
            }
            Long topId = parent.getParentId() == null ? parent.getId() : parent.getParentId();
            comment.setParentId(topId);
            comment.setReplyToUserId(parent.getUserId());
        }
        commentMapper.insert(comment);
        postMapper.update(null, new LambdaUpdateWrapper<ProblemPost>()
                .eq(ProblemPost::getId, postId)
                .setSql("comment_count = comment_count + 1"));

        notificationService.replyOnComment(post, comment.getReplyToUserId(), userId, comment.getContent());
        notificationService.replyOnPost(post, userId, comment.getContent(), comment.getReplyToUserId());

        Map<Long, User> users = loadUsers(replyTargetIds(comment));
        CommentView view = toView(comment, users, Map.of());
        return view;
    }

    @Transactional
    public void delete(Long commentId, AuthUser viewer) {
        ProblemComment comment = commentMapper.selectById(commentId);
        if (comment == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "评论不存在");
        }
        postService.requireOwnerOrAdmin(comment.getUserId(), viewer, "只能删除自己的评论");
        List<ProblemComment> toDelete = new ArrayList<>();
        toDelete.add(comment);
        if (comment.getParentId() == null) {
            toDelete.addAll(commentMapper.selectList(new LambdaQueryWrapper<ProblemComment>()
                    .eq(ProblemComment::getParentId, commentId)));
        }
        List<Long> ids = toDelete.stream().map(ProblemComment::getId).toList();
        commentVoteMapper.delete(new LambdaQueryWrapper<ProblemCommentVote>()
                .in(ProblemCommentVote::getCommentId, ids));
        commentMapper.deleteBatchIds(ids);
        postMapper.update(null, new LambdaUpdateWrapper<ProblemPost>()
                .eq(ProblemPost::getId, comment.getPostId())
                .setSql("comment_count = GREATEST(comment_count - " + ids.size() + ", 0)"));
    }

    @Transactional
    public CommentLikeResponse like(Long commentId, Long userId) {
        ProblemComment comment = commentMapper.selectById(commentId);
        if (comment == null || !STATUS_PUBLISHED.equals(comment.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "评论不存在");
        }
        ProblemCommentVote existing = commentVoteMapper.selectOne(new LambdaQueryWrapper<ProblemCommentVote>()
                .eq(ProblemCommentVote::getCommentId, commentId)
                .eq(ProblemCommentVote::getUserId, userId));
        boolean liked;
        if (existing != null) {
            commentVoteMapper.deleteById(existing.getId());
            adjustLike(commentId, -1);
            liked = false;
        } else {
            ProblemCommentVote vote = new ProblemCommentVote();
            vote.setCommentId(commentId);
            vote.setUserId(userId);
            vote.setCreatedAt(LocalDateTime.now());
            try {
                commentVoteMapper.insert(vote);
                adjustLike(commentId, 1);
            } catch (DuplicateKeyException ex) {
                // 并发重复点赞，忽略
            }
            liked = true;
        }
        if (liked) {
            ProblemPost post = postMapper.selectById(comment.getPostId());
            if (post != null) {
                notificationService.commentLiked(post, comment.getUserId(), userId, comment.getContent());
            }
        }
        ProblemComment latest = commentMapper.selectById(commentId);
        return new CommentLikeResponse(liked, latest.getLikeCount() == null ? 0 : latest.getLikeCount());
    }

    private void adjustLike(Long commentId, int delta) {
        commentMapper.update(null, new LambdaUpdateWrapper<ProblemComment>()
                .eq(ProblemComment::getId, commentId)
                .setSql("like_count = GREATEST(like_count + " + delta + ", 0)"));
    }

    private List<Long> replyTargetIds(ProblemComment comment) {
        List<Long> ids = new ArrayList<>();
        ids.add(comment.getUserId());
        if (comment.getReplyToUserId() != null) {
            ids.add(comment.getReplyToUserId());
        }
        return ids;
    }

    private List<Long> concatIds(List<ProblemComment> tops, List<ProblemComment> replies) {
        List<Long> ids = new ArrayList<>(tops.size() + replies.size());
        tops.forEach(comment -> ids.add(comment.getId()));
        replies.forEach(comment -> ids.add(comment.getId()));
        return ids;
    }

    private Map<Long, User> loadUsers(List<Long> userIds) {
        Map<Long, User> users = new HashMap<>();
        if (userIds.isEmpty()) {
            return users;
        }
        for (User user : userMapper.selectBatchIds(new LinkedHashSet<>(userIds))) {
            users.put(user.getId(), user);
        }
        return users;
    }

    private Map<Long, Boolean> loadLiked(List<Long> commentIds, Long viewerId) {
        Map<Long, Boolean> liked = new LinkedHashMap<>();
        if (viewerId == null || commentIds.isEmpty()) {
            return liked;
        }
        for (ProblemCommentVote vote : commentVoteMapper.selectList(new LambdaQueryWrapper<ProblemCommentVote>()
                .eq(ProblemCommentVote::getUserId, viewerId)
                .in(ProblemCommentVote::getCommentId, commentIds))) {
            liked.put(vote.getCommentId(), true);
        }
        return liked;
    }

    private CommentView toView(ProblemComment comment, Map<Long, User> users, Map<Long, Boolean> likedIds) {
        return toView(comment, users, likedIds, List.of());
    }

    private CommentView toView(ProblemComment comment, Map<Long, User> users,
                               Map<Long, Boolean> likedIds, List<CommentView> replies) {
        User author = users.get(comment.getUserId());
        String replyToNickname = null;
        if (comment.getReplyToUserId() != null) {
            User target = users.get(comment.getReplyToUserId());
            if (target != null) {
                replyToNickname = target.getNickname();
            }
        }
        return new CommentView(
                comment.getId(),
                comment.getContent(),
                AuthorBrief.from(author),
                comment.getLikeCount() == null ? 0 : comment.getLikeCount(),
                Boolean.TRUE.equals(likedIds.get(comment.getId())),
                replyToNickname,
                comment.getCreatedAt(),
                replies);
    }
}
