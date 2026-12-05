package com.algojudge.server.problem.dto;

import java.util.List;
import java.util.Map;

/** 题目详情：题面、样例、四语言模板、标签与来源信息。 */
public record ProblemDetail(
        Long id,
        Integer problemNo,
        String title,
        String difficulty,
        String category,
        String subcategory,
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
        Map<String, String> templates
) {
}
