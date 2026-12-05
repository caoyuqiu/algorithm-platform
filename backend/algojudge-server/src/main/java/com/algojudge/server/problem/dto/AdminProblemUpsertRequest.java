package com.algojudge.server.problem.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

import java.util.List;
import java.util.Map;

/** 管理员创建/编辑题目的请求体；problemNo 为空时自动分配。 */
public record AdminProblemUpsertRequest(
        Integer problemNo,

        @NotBlank(message = "题目标题不能为空")
        @Size(max = 128, message = "标题不能超过 128 个字符")
        String title,

        @NotBlank(message = "难度不能为空")
        String difficulty,

        @Size(max = 64, message = "一级分类不能超过 64 个字符")
        String category,

        @Size(max = 64, message = "二级分类不能超过 64 个字符")
        String subcategory,

        @NotBlank(message = "题面不能为空")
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
        String status
) {
}
