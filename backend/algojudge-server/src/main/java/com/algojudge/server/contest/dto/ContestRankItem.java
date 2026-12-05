package com.algojudge.server.contest.dto;

import java.util.List;

/** ACM 罚时榜条目。penalty = 通过题目罚时（分钟）+ 错误提交 × 20。 */
public record ContestRankItem(
        int rank,
        Long userId,
        String username,
        String nickname,
        String avatarUrl,
        int solvedCount,
        int penalty,
        Integer lastAcceptedMinutes,
        List<ContestRankCell> cells
) {
}
