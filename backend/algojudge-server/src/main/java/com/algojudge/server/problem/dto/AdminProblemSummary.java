package com.algojudge.server.problem.dto;

import java.time.LocalDateTime;
import java.util.List;

/** 管理端题目列表项，包含草稿与测试点数量。 */
public record AdminProblemSummary(
        Long id,
        Integer problemNo,
        String title,
        String difficulty,
        String category,
        String subcategory,
        String status,
        List<String> tags,
        long testcaseCount,
        Integer timeLimitMs,
        Integer memoryLimitMb,
        LocalDateTime updatedAt
) {
}
