package com.algojudge.server.community.dto;

import java.time.LocalDateTime;

/** 题解/讨论详情，包含 Markdown 正文。 */
public record PostDetail(
        Long id,
        Integer problemNo,
        String problemTitle,
        String type,
        String title,
        String content,
        String language,
        AuthorBrief author,
        int likeCount,
        int dislikeCount,
        int commentCount,
        int viewCount,
        boolean pinned,
        boolean featured,
        boolean hidden,
        int myVote,
        LocalDateTime createdAt,
        LocalDateTime updatedAt
) {
}
