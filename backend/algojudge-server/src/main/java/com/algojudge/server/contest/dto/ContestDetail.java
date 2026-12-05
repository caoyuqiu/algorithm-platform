package com.algojudge.server.contest.dto;

import java.time.LocalDateTime;
import java.util.List;

/** 比赛详情。未开始时公开接口不返回题目内容。 */
public record ContestDetail(
        Long id,
        String title,
        String description,
        String ruleType,
        LocalDateTime startAt,
        LocalDateTime endAt,
        String status,
        Long createdBy,
        int registeredCount,
        int problemCount,
        boolean registered,
        List<ContestProblemItem> problems
) {
}
