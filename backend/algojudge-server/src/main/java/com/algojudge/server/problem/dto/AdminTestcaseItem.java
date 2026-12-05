package com.algojudge.server.problem.dto;

/** 管理端测试点元数据，不返回用例内容。 */
public record AdminTestcaseItem(
        Long id,
        String inputPath,
        String outputPath,
        Integer inputSize,
        Integer outputSize,
        Integer score,
        Integer sortOrder
) {
}
