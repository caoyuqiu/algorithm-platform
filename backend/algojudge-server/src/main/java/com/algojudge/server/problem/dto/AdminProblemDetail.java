package com.algojudge.server.problem.dto;

import java.util.List;
import java.util.Map;

/** 管理端题目详情：题面、样例、模板、标签、状态与测试点。 */
public record AdminProblemDetail(
        Long id,
        Integer problemNo,
        String title,
        String difficulty,
        String category,
        String subcategory,
        String status,
        String description,
        String inputFormat,
        String outputFormat,
        String constraints,
        String expectedComplexity,
        Integer timeLimitMs,
        Integer memoryLimitMb,
        String source,
        String sourceUrl,
        String license,
        List<String> tags,
        List<SampleItem> samples,
        Map<String, String> templates,
        List<AdminTestcaseItem> testcases
) {
}
