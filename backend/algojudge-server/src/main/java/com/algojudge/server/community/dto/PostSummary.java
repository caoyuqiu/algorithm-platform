package com.algojudge.server.community.dto;

import java.time.LocalDateTime;

/** 列表页展示的题解/讨论摘要，不含正文。 */
public record PostSummary(
        Long id,
        Integer problemNo,
        String problemTitle,
        String type,
        String title,
        String excerpt,
        String language,
        AuthorBrief author,
        int likeCount,
        int dislikeCount,
        int commentCount,
        int viewCount,
        boolean pinned,
        boolean featured,
        int myVote,
        LocalDateTime createdAt
) {
}
