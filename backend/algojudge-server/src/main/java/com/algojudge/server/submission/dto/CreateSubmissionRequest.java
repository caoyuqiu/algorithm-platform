package com.algojudge.server.submission.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CreateSubmissionRequest(
        @NotNull(message = "题目编号不能为空")
        Integer problemNo,

        @NotBlank(message = "语言不能为空")
        @Pattern(regexp = "^(C|CPP|JAVA|PYTHON)$", message = "不支持的语言")
        String language,

        @NotBlank(message = "代码不能为空")
        @Size(max = 65536, message = "代码不能超过 64KB")
        String sourceCode,

        /** 比赛提交时传入比赛 ID，普通练习提交为空。 */
        Long contestId
) {
}
