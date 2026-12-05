package com.algojudge.server.community.dto;

import java.time.LocalDateTime;
import java.util.List;

/** 评论视图，replies 只出现在顶层评论上。 */
public record CommentView(
        Long id,
        String content,
        AuthorBrief author,
        int likeCount,
        boolean liked,
        String replyToNickname,
        LocalDateTime createdAt,
        List<CommentView> replies
) {
}
