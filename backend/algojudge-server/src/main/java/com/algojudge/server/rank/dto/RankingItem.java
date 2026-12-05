package com.algojudge.server.rank.dto;

public record RankingItem(
        int rank,
        Long userId,
        String username,
        String nickname,
        String avatarUrl,
        int solvedCount,
        int acceptedCount,
        int submitCount
) {
}
