package com.algojudge.server.notification.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.server.community.entity.ProblemPost;
import com.algojudge.server.contest.entity.Contest;
import com.algojudge.server.notification.dto.NotificationView;
import com.algojudge.server.notification.entity.Notification;
import com.algojudge.server.notification.mapper.NotificationMapper;
import com.algojudge.server.problem.entity.Problem;
import com.algojudge.server.problem.mapper.ProblemMapper;
import com.algojudge.server.user.entity.User;
import com.algojudge.server.user.mapper.UserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import com.baomidou.mybatisplus.core.conditions.update.LambdaUpdateWrapper;
import com.baomidou.mybatisplus.extension.plugins.pagination.Page;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;

/**
 * 站内消息：回复、点赞、比赛公告统一写入 notifications，
 * 用户只能查看与操作自己的消息。
 */
@Service
@RequiredArgsConstructor
public class NotificationService {

    public static final String TYPE_REPLY = "REPLY";
    public static final String TYPE_POST_LIKE = "POST_LIKE";
    public static final String TYPE_COMMENT_LIKE = "COMMENT_LIKE";
    public static final String TYPE_CONTEST = "CONTEST";
    public static final String TYPE_CONTEST_REMINDER = "CONTEST_REMINDER";
    public static final String TYPE_SYSTEM = "SYSTEM";

    private static final int MAX_PAGE_SIZE = 50;
    private static final DateTimeFormatter CONTEST_TIME = DateTimeFormatter.ofPattern("MM-dd HH:mm");

    private final NotificationMapper notificationMapper;
    private final UserMapper userMapper;
    private final ProblemMapper problemMapper;

    /* ---------------- 查询 ---------------- */

    public PageResult<NotificationView> list(Long userId, boolean unreadOnly, int page, int size) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(MAX_PAGE_SIZE, Math.max(1, size));
        LambdaQueryWrapper<Notification> wrapper = new LambdaQueryWrapper<Notification>()
                .eq(Notification::getUserId, userId)
                .orderByDesc(Notification::getCreatedAt)
                .orderByDesc(Notification::getId);
        if (unreadOnly) {
            wrapper.eq(Notification::getIsRead, 0);
        }
        Page<Notification> result = notificationMapper.selectPage(new Page<>(safePage, safeSize), wrapper);
        List<Notification> records = result.getRecords();
        Map<Long, User> actors = loadActors(records.stream()
                .map(Notification::getActorId)
                .filter(id -> id != null)
                .toList());
        List<NotificationView> items = new ArrayList<>(records.size());
        for (Notification notification : records) {
            User actor = notification.getActorId() == null ? null : actors.get(notification.getActorId());
            items.add(new NotificationView(
                    notification.getId(),
                    notification.getType(),
                    notification.getTitle(),
                    notification.getContent() == null ? "" : notification.getContent(),
                    notification.getLink(),
                    notification.getActorId(),
                    actor == null ? null : displayName(actor),
                    actor == null ? null : actor.getAvatarUrl(),
                    Integer.valueOf(1).equals(notification.getIsRead()),
                    notification.getCreatedAt()));
        }
        return PageResult.of(items, result.getTotal(), safePage, safeSize);
    }

    public long unreadCount(Long userId) {
        return notificationMapper.selectCount(new LambdaQueryWrapper<Notification>()
                .eq(Notification::getUserId, userId)
                .eq(Notification::getIsRead, 0));
    }

    public void markRead(Long notificationId, Long userId) {
        notificationMapper.update(null, new LambdaUpdateWrapper<Notification>()
                .eq(Notification::getId, notificationId)
                .eq(Notification::getUserId, userId)
                .set(Notification::getIsRead, 1));
    }

    public int markAllRead(Long userId) {
        return notificationMapper.update(null, new LambdaUpdateWrapper<Notification>()
                .eq(Notification::getUserId, userId)
                .eq(Notification::getIsRead, 0)
                .set(Notification::getIsRead, 1));
    }

    /* ---------------- 事件写入 ---------------- */

    /** 有人在你的题解/讨论下评论（若同时回复了该评论作者，skipRecipient 用来去重）。 */
    public void replyOnPost(ProblemPost post, Long actorId, String commentContent, Long skipRecipient) {
        Long recipient = post.getUserId();
        if (recipient == null || recipient.equals(actorId)
                || (skipRecipient != null && skipRecipient.equals(recipient))) {
            return;
        }
        save(recipient, TYPE_REPLY, actorId, post.getId(), null, null,
                actorName(actorId) + " 评论了你的" + typeLabel(post.getType()),
                quote(post.getTitle(), commentContent),
                postLink(post));
    }

    /** 有人回复了你发表过的评论。 */
    public void replyOnComment(ProblemPost post, Long recipientId, Long actorId, String commentContent) {
        if (recipientId == null || recipientId.equals(actorId)) {
            return;
        }
        save(recipientId, TYPE_REPLY, actorId, post.getId(), null, null,
                actorName(actorId) + " 回复了你的评论",
                quote(post.getTitle(), commentContent),
                postLink(post));
    }

    /** 有人赞了你的题解/讨论。 */
    public void postLiked(ProblemPost post, Long actorId) {
        Long recipient = post.getUserId();
        if (recipient == null || recipient.equals(actorId)) {
            return;
        }
        save(recipient, TYPE_POST_LIKE, actorId, post.getId(), null, null,
                actorName(actorId) + " 赞了你的" + typeLabel(post.getType()),
                trim(post.getTitle(), 120),
                postLink(post));
    }

    /** 有人赞了你的评论。 */
    public void commentLiked(ProblemPost post, Long recipientId, Long actorId, String commentContent) {
        if (recipientId == null || recipientId.equals(actorId)) {
            return;
        }
        save(recipientId, TYPE_COMMENT_LIKE, actorId, post.getId(), null, null,
                actorName(actorId) + " 赞了你的评论",
                trim(commentContent, 120),
                postLink(post));
    }

    /** 比赛发布公告：发给所有正常状态用户，重复发布不重复发送。 */
    public void contestPublished(Contest contest, Long actorId) {
        if (contest == null) {
            return;
        }
        long exists = notificationMapper.selectCount(new LambdaQueryWrapper<Notification>()
                .eq(Notification::getType, TYPE_CONTEST)
                .eq(Notification::getContestId, contest.getId()));
        if (exists > 0) {
            return;
        }
        String content = "比赛时间：" + contest.getStartAt().format(CONTEST_TIME)
                + " ~ " + contest.getEndAt().format(CONTEST_TIME)
                + "，点击查看详情并报名。";
        notificationMapper.insertContestBroadcast(
                actorId == null ? 0L : actorId,
                contest.getId(),
                "新比赛：" + trim(contest.getTitle(), 80),
                content,
                "/contests/" + contest.getId(),
                LocalDateTime.now());
    }

    /** 管理员系统公告：发送给所有正常状态用户，返回接收人数。 */
    public int announce(Long actorId, String title, String content, String link) {
        return notificationMapper.insertSystemAnnouncement(
                actorId,
                trim(title, 160),
                trim(content, 500),
                trim(link, 255),
                LocalDateTime.now());
    }

    /** 开赛前提醒：只发给已报名用户，同一场比赛只提醒一次。 */
    public void remindContestStarting(Contest contest, long minutesUntilStart) {
        if (contest == null) {
            return;
        }
        long exists = notificationMapper.selectCount(new LambdaQueryWrapper<Notification>()
                .eq(Notification::getType, TYPE_CONTEST_REMINDER)
                .eq(Notification::getContestId, contest.getId()));
        if (exists > 0) {
            return;
        }
        String when;
        if (minutesUntilStart <= 0) {
            when = "即将开始";
        } else if (minutesUntilStart <= 1) {
            when = "将在 1 分钟内开始";
        } else {
            when = "将在 " + minutesUntilStart + " 分钟后开始";
        }
        String content = "比赛「" + trim(contest.getTitle(), 80) + "」" + when + "，记得提前进入赛场。";
        notificationMapper.insertContestReminder(
                contest.getId(),
                "开赛提醒：" + trim(contest.getTitle(), 80),
                content,
                "/contests/" + contest.getId(),
                LocalDateTime.now());
    }

    /* ---------------- 内部 ---------------- */

    private void save(Long recipientId, String type, Long actorId, Long postId, Long commentId,
                      Long contestId, String title, String content, String link) {
        Notification notification = new Notification();
        notification.setUserId(recipientId);
        notification.setType(type);
        notification.setActorId(actorId);
        notification.setPostId(postId);
        notification.setCommentId(commentId);
        notification.setContestId(contestId);
        notification.setTitle(trim(title, 160));
        notification.setContent(trim(content, 500));
        notification.setLink(trim(link, 255));
        notification.setIsRead(0);
        notification.setCreatedAt(LocalDateTime.now());
        notificationMapper.insert(notification);
    }

    private Map<Long, User> loadActors(List<Long> actorIds) {
        Map<Long, User> actors = new HashMap<>();
        if (actorIds.isEmpty()) {
            return actors;
        }
        for (User user : userMapper.selectBatchIds(new LinkedHashSet<>(actorIds))) {
            actors.put(user.getId(), user);
        }
        return actors;
    }

    private String actorName(Long actorId) {
        User user = actorId == null ? null : userMapper.selectById(actorId);
        return user == null ? "某位用户" : displayName(user);
    }

    private static String displayName(User user) {
        if (user.getNickname() != null && !user.getNickname().isBlank()) {
            return user.getNickname();
        }
        return user.getUsername();
    }

    private String postLink(ProblemPost post) {
        Problem problem = problemMapper.selectById(post.getProblemId());
        if (problem == null) {
            return null;
        }
        String tab = "SOLUTION".equals(post.getType()) ? "solutions" : "discussions";
        return "/problems/" + problem.getProblemNo() + "?tab=" + tab + "&post=" + post.getId();
    }

    private static String typeLabel(String postType) {
        return "SOLUTION".equals(postType) ? "题解" : "讨论";
    }

    private static String quote(String titlePrefix, String content) {
        String head = titlePrefix == null ? "" : "《" + trim(titlePrefix, 60) + "》";
        return head + (content == null ? "" : " " + trim(content, 120));
    }

    private static String trim(String text, int max) {
        if (text == null) {
            return null;
        }
        String value = text.trim();
        return value.length() <= max ? value : value.substring(0, max) + "…";
    }
}
