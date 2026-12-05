package com.algojudge.server.run.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

/** 运行自测：用用户自己填的输入跑一次，不产生提交记录。 */
public record RunCodeRequest(
        @NotNull(message = "题目不能为空") Integer problemNo,
        @NotBlank(message = "语言不能为空") String language,
        @NotBlank(message = "代码不能为空") @Size(max = 65536, message = "代码过长") String sourceCode,
        @Size(max = 65536, message = "输入数据过长") String input
) {
}
