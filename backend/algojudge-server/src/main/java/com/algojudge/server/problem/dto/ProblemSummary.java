package com.algojudge.server.problem.dto;

import java.util.List;

/** 题库列表项，不包含完整题面和测试数据。 */
public record ProblemSummary(
        Long id,
        Integer problemNo,
        String title,
        String difficulty,
        String category,
        String subcategory,
        List<String> tags,
        Integer timeLimitMs,
        Integer memoryLimitMb,
        String source
) {
}
