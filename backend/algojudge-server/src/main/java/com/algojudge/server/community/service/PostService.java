package com.algojudge.server.community.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.community.dto.AuthorBrief;
import com.algojudge.server.community.dto.ModerationRequest;
import com.algojudge.server.community.dto.PostCreateRequest;
import com.algojudge.server.community.dto.PostDetail;
import com.algojudge.server.community.dto.PostSummary;
import com.algojudge.server.community.dto.PostVoteResponse;
import com.algojudge.server.community.entity.ProblemComment;
import com.algojudge.server.community.entity.ProblemCommentVote;
import com.algojudge.server.community.entity.ProblemPost;
import com.algojudge.server.community.entity.ProblemPostVote;
import com.algojudge.server.community.mapper.ProblemCommentMapper;
import com.algojudge.server.community.mapper.ProblemCommentVoteMapper;
import com.algojudge.server.community.mapper.ProblemPostMapper;
import com.algojudge.server.community.mapper.ProblemPostVoteMapper;
import com.algojudge.server.notification.service.NotificationService;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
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
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;

@Service
@RequiredArgsConstructor
public class PostService {

    public static final String TYPE_SOLUTION = "SOLUTION";
    public static final String TYPE_DISCUSSION = "DISCUSSION";
    private static final String STATUS_PUBLISHED = "PUBLISHED";
    private static final String STATUS_HIDDEN = "HIDDEN";
    private static final int MAX_PAGE_SIZE = 50;

    private final ProblemPostMapper postMapper;
    private final ProblemPostVoteMapper postVoteMapper;
    private final ProblemCommentMapper commentMapper;
    private final ProblemCommentVoteMapper commentVoteMapper;
    private final ProblemMapper problemMapper;
    private final UserMapper userMapper;
    private final NotificationService notificationService;

    public PageResult<PostSummary> list(Integer problemNo, String type, String sort, int page, int size,
                                        AuthUser viewer) {
        String safeType = requireType(type);
        Problem problem = requireProblem(problemNo);
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        LambdaQueryWrapper<ProblemPost> wrapper = new LambdaQueryWrapper<ProblemPost>()
                .eq(ProblemPost::getProblemId, problem.getId())
                .eq(ProblemPost::getType, safeType)
                .eq(ProblemPost::getStatus, STATUS_PUBLISHED);
        if ("hot".equalsIgnoreCase(sort)) {
            wrapper.last("ORDER BY pinned DESC, (like_count * 3 - dislike_count + comment_count * 2) DESC, id DESC");
        } else {
            wrapper.orderByDesc(ProblemPost::getPinned)
                    .orderByDesc(ProblemPost::getCreatedAt)
                    .orderByDesc(ProblemPost::getId);
        }
        Page<ProblemPost> result = postMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<ProblemPost> records = result.getRecords();
        Map<Long, User> users = loadUsers(records.stream().map(ProblemPost::getUserId).toList());
        Map<Long, Integer> myVotes = loadMyVotes(records.stream().map(ProblemPost::getId).toList(),
                viewer == null ? null : viewer.id());
        List<PostSummary> items = new ArrayList<>(records.size());
        for (ProblemPost post : records) {
            items.add(toSummary(post, problem, users.get(post.getUserId()),
                    myVotes.getOrDefault(post.getId(), 0)));
        }
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    /** 社区广场：跨题目聚合题解与讨论，支持类型、题目、关键词筛选。 */
    public PageResult<PostSummary> listAll(String type, String sort, Integer problemNo, String keyword,
                                           int page, int size, AuthUser viewer) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        LambdaQueryWrapper<ProblemPost> wrapper = new LambdaQueryWrapper<ProblemPost>()
                .eq(ProblemPost::getStatus, STATUS_PUBLISHED);
        if (type != null && !type.isBlank()) {
            wrapper.eq(ProblemPost::getType, requireType(type));
        }
        if (problemNo != null) {
            wrapper.eq(ProblemPost::getProblemId, requireProblem(problemNo).getId());
        }
        if (keyword != null && !keyword.isBlank()) {
            String kw = keyword.trim();
            wrapper.and(w -> w.like(ProblemPost::getTitle, kw).or().like(ProblemPost::getContent, kw));
        }
        if ("hot".equalsIgnoreCase(sort)) {
            wrapper.last("ORDER BY pinned DESC, (like_count * 3 - dislike_count + comment_count * 2) DESC, id DESC");
        } else {
            wrapper.orderByDesc(ProblemPost::getCreatedAt).orderByDesc(ProblemPost::getId);
        }
        Page<ProblemPost> result = postMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<ProblemPost> records = result.getRecords();
        Map<Long, User> users = loadUsers(records.stream().map(ProblemPost::getUserId).toList());
        Map<Long, Integer> myVotes = loadMyVotes(records.stream().map(ProblemPost::getId).toList(),
                viewer == null ? null : viewer.id());
        Map<Long, Problem> problems = loadProblems(records.stream().map(ProblemPost::getProblemId).toList());
        List<PostSummary> items = new ArrayList<>(records.size());
        for (ProblemPost post : records) {
            items.add(toSummary(post, problems.get(post.getProblemId()), users.get(post.getUserId()),
                    myVotes.getOrDefault(post.getId(), 0)));
        }
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    public PostDetail detail(Long postId, AuthUser viewer) {
        ProblemPost post = requirePost(postId);
        boolean privileged = viewer != null
                && (viewer.id().equals(post.getUserId()) || "ADMIN".equals(viewer.role()));
        if (!STATUS_PUBLISHED.equals(post.getStatus()) && !privileged) {
            throw new BizException(ErrorCode.NOT_FOUND, "内容不存在或已隐藏");
        }
        return toDetail(post, viewer == null ? null : viewer.id());
    }

    @Transactional
    public PostDetail create(Integer problemNo, String type, Long userId, PostCreateRequest request) {
        String safeType = requireType(type);
        Problem problem = requireProblem(problemNo);
        ProblemPost post = new ProblemPost();
        post.setProblemId(problem.getId());
        post.setUserId(userId);
        post.setType(safeType);
        post.setTitle(request.title().trim());
        post.setContent(request.content());
        post.setLanguage(normalizeLanguage(request.language()));
        post.setViewCount(0);
        post.setLikeCount(0);
        post.setDislikeCount(0);
        post.setCommentCount(0);
        post.setPinned(0);
        post.setFeatured(0);
        post.setStatus(STATUS_PUBLISHED);
        post.setCreatedAt(LocalDateTime.now());
        post.setUpdatedAt(post.getCreatedAt());
        postMapper.insert(post);
        return toDetail(post, userId);
    }

    @Transactional
    public void delete(Long postId, AuthUser viewer) {
        ProblemPost post = requirePost(postId);
        requireOwnerOrAdmin(post.getUserId(), viewer, "只能删除自己发布的内容");
        List<Long> commentIds = commentMapper.selectList(new LambdaQueryWrapper<ProblemComment>()
                        .select(ProblemComment::getId)
                        .eq(ProblemComment::getPostId, postId))
                .stream().map(ProblemComment::getId).toList();
        if (!commentIds.isEmpty()) {
            commentVoteMapper.delete(new LambdaQueryWrapper<ProblemCommentVote>()
                    .in(ProblemCommentVote::getCommentId, commentIds));
            commentMapper.deleteBatchIds(commentIds);
        }
        postVoteMapper.delete(new LambdaQueryWrapper<ProblemPostVote>()
                .eq(ProblemPostVote::getPostId, postId));
        postMapper.deleteById(postId);
    }

    @Transactional
    public PostVoteResponse vote(Long postId, Long userId, int value) {
        ProblemPost post = requirePost(postId);
        if (!STATUS_PUBLISHED.equals(post.getStatus())) {
            throw new BizException(ErrorCode.NOT_FOUND, "内容不存在或已隐藏");
        }
        if (TYPE_DISCUSSION.equals(post.getType()) && value == -1) {
            throw new BizException(ErrorCode.BAD_REQUEST, "讨论仅支持点赞");
        }
        ProblemPostVote existing = postVoteMapper.selectOne(new LambdaQueryWrapper<ProblemPostVote>()
                .eq(ProblemPostVote::getPostId, postId)
                .eq(ProblemPostVote::getUserId, userId));
        int myVote = existing == null ? 0 : existing.getValue();
        int previousVote = myVote;
        if (value == 0 || value == myVote) {
            if (existing != null) {
                postVoteMapper.deleteById(existing.getId());
                adjustCounter(postId, myVote, -1);
            }
            myVote = 0;
        } else if (existing == null) {
            ProblemPostVote vote = new ProblemPostVote();
            vote.setPostId(postId);
            vote.setUserId(userId);
            vote.setValue(value);
            vote.setCreatedAt(LocalDateTime.now());
            try {
                postVoteMapper.insert(vote);
                adjustCounter(postId, value, 1);
            } catch (DuplicateKeyException ex) {
                // 并发重复投票：以已存在的记录为准
            }
            myVote = value;
        } else {
            existing.setValue(value);
            postVoteMapper.updateById(existing);
            adjustCounter(postId, myVote, -1);
            adjustCounter(postId, value, 1);
            myVote = value;
        }
        if (value == 1 && previousVote != 1) {
            notificationService.postLiked(post, userId);
        }
        ProblemPost latest = postMapper.selectById(postId);
        return new PostVoteResponse(safeInt(latest.getLikeCount()), safeInt(latest.getDislikeCount()), myVote);
    }

    public void view(Long postId) {
        postMapper.update(null, new LambdaUpdateWrapper<ProblemPost>()
                .eq(ProblemPost::getId, postId)
                .setSql("view_count = view_count + 1"));
    }

    @Transactional
    public PostDetail moderate(Long postId, AuthUser viewer, ModerationRequest request) {
        if (viewer == null || !"ADMIN".equals(viewer.role())) {
            throw new BizException(ErrorCode.FORBIDDEN, "只有管理员可以操作");
        }
        ProblemPost post = requirePost(postId);
        ProblemPost update = new ProblemPost();
        update.setId(postId);
        if (request.pinned() != null) {
            update.setPinned(request.pinned() ? 1 : 0);
        }
        if (request.featured() != null) {
            update.setFeatured(request.featured() ? 1 : 0);
        }
        if (request.hidden() != null) {
            update.setStatus(request.hidden() ? STATUS_HIDDEN : STATUS_PUBLISHED);
        }
        postMapper.updateById(update);
        return toDetail(postMapper.selectById(postId), viewer.id());
    }

    public Problem requireProblem(Integer problemNo) {
        Problem problem = problemMapper.selectOne(new LambdaQueryWrapper<Problem>()
                .eq(Problem::getProblemNo, problemNo)
                .eq(Problem::getStatus, STATUS_PUBLISHED));
        if (problem == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "题目不存在或未发布");
        }
        return problem;
    }

    public ProblemPost requirePost(Long postId) {
        ProblemPost post = postMapper.selectById(postId);
        if (post == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "内容不存在");
        }
        return post;
    }

    public void requireOwnerOrAdmin(Long ownerId, AuthUser viewer, String message) {
        if (viewer == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        if (!viewer.id().equals(ownerId) && !"ADMIN".equals(viewer.role())) {
            throw new BizException(ErrorCode.FORBIDDEN, message);
        }
    }

    private void adjustCounter(Long postId, int value, int delta) {
        String column = value == 1 ? "like_count" : value == -1 ? "dislike_count" : null;
        if (column == null) {
            return;
        }
        postMapper.update(null, new LambdaUpdateWrapper<ProblemPost>()
                .eq(ProblemPost::getId, postId)
                .setSql(column + " = GREATEST(" + column + " + " + delta + ", 0)"));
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

    private Map<Long, Problem> loadProblems(List<Long> problemIds) {
        Map<Long, Problem> problems = new HashMap<>();
        if (problemIds.isEmpty()) {
            return problems;
        }
        for (Problem problem : problemMapper.selectBatchIds(new LinkedHashSet<>(problemIds))) {
            problems.put(problem.getId(), problem);
        }
        return problems;
    }

    private Map<Long, Integer> loadMyVotes(List<Long> postIds, Long viewerId) {
        Map<Long, Integer> votes = new HashMap<>();
        if (viewerId == null || postIds.isEmpty()) {
            return votes;
        }
        for (ProblemPostVote vote : postVoteMapper.selectList(new LambdaQueryWrapper<ProblemPostVote>()
                .eq(ProblemPostVote::getUserId, viewerId)
                .in(ProblemPostVote::getPostId, postIds))) {
            votes.put(vote.getPostId(), vote.getValue());
        }
        return votes;
    }

    private PostSummary toSummary(ProblemPost post, Problem problem, User author, int myVote) {
        return new PostSummary(
                post.getId(),
                problem == null ? null : problem.getProblemNo(),
                problem == null ? null : problem.getTitle(),
                post.getType(),
                post.getTitle(),
                excerpt(post.getContent()),
                post.getLanguage(),
                AuthorBrief.from(author),
                safeInt(post.getLikeCount()),
                safeInt(post.getDislikeCount()),
                safeInt(post.getCommentCount()),
                safeInt(post.getViewCount()),
                safeInt(post.getPinned()) == 1,
                safeInt(post.getFeatured()) == 1,
                myVote,
                post.getCreatedAt());
    }

    private PostDetail toDetail(ProblemPost post, Long viewerId) {
        Problem problem = problemMapper.selectById(post.getProblemId());
        User author = userMapper.selectById(post.getUserId());
        int myVote = 0;
        if (viewerId != null) {
            ProblemPostVote vote = postVoteMapper.selectOne(new LambdaQueryWrapper<ProblemPostVote>()
                    .eq(ProblemPostVote::getPostId, post.getId())
                    .eq(ProblemPostVote::getUserId, viewerId));
            myVote = vote == null ? 0 : vote.getValue();
        }
        return new PostDetail(
                post.getId(),
                problem == null ? null : problem.getProblemNo(),
                problem == null ? null : problem.getTitle(),
                post.getType(),
                post.getTitle(),
                post.getContent(),
                post.getLanguage(),
                AuthorBrief.from(author),
                safeInt(post.getLikeCount()),
                safeInt(post.getDislikeCount()),
                safeInt(post.getCommentCount()),
                safeInt(post.getViewCount()),
                safeInt(post.getPinned()) == 1,
                safeInt(post.getFeatured()) == 1,
                STATUS_HIDDEN.equals(post.getStatus()),
                myVote,
                post.getCreatedAt(),
                post.getUpdatedAt());
    }

    private static String requireType(String type) {
        if (TYPE_SOLUTION.equalsIgnoreCase(type)) {
            return TYPE_SOLUTION;
        }
        if (TYPE_DISCUSSION.equalsIgnoreCase(type)) {
            return TYPE_DISCUSSION;
        }
        throw new BizException(ErrorCode.BAD_REQUEST, "内容类型不合法");
    }

    private static String normalizeLanguage(String language) {
        if (language == null) {
            return null;
        }
        String trimmed = language.trim();
        return trimmed.isEmpty() ? null : trimmed.toUpperCase();
    }

    /** 列表摘要：去掉代码块与常见 Markdown 符号，截取前 150 个字符。 */
    private static String excerpt(String content) {
        if (content == null) {
            return "";
        }
        String text = content.replaceAll("(?s)```.*?```", " ")
                .replaceAll("`([^`]*)`", "$1")
                .replaceAll("(?m)^\\s{0,3}(#{1,6}|>)\\s*", "")
                .replaceAll("!\\[([^\\]]*)]\\([^)]*\\)", "$1")
                .replaceAll("\\[([^\\]]*)]\\([^)]*\\)", "$1")
                .replaceAll("[*_~]", "")
                .replaceAll("\\s+", " ")
                .trim();
        return text.length() <= 150 ? text : text.substring(0, 150) + "…";
    }

    private static int safeInt(Integer value) {
        return value == null ? 0 : value;
    }
}
