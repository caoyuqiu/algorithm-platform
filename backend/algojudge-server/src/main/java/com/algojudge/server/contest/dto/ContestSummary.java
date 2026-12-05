package com.algojudge.server.contest.dto;

import java.time.LocalDateTime;

/** 比赛列表项。status 为按时间计算的展示状态。 */
public record ContestSummary(
        Long id,
        String title,
        LocalDateTime startAt,
        LocalDateTime endAt,
        String status,
        String ruleType,
        int registeredCount,
        int problemCount
) {
}
