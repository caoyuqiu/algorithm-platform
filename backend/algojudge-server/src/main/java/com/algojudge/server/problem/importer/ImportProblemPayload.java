package com.algojudge.server.problem.importer;

import java.util.List;
import java.util.Map;

/**
 * 导入目录中 meta.json 的结构。
 *
 * <p>description 可省略，优先读取同目录的 statement.md。
 */
public record ImportProblemPayload(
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
        String status,
        Integer timeLimitMs,
        Integer memoryLimitMb,
        String source,
        String license,
        String sourceUrl,
        List<String> tags,
        List<ImportSample> samples,
        Map<String, String> templates
) {
}
