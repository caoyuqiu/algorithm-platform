package com.algojudge.server.community.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record PostCreateRequest(
        @NotBlank(message = "标题不能为空")
        @Size(max = 120, message = "标题最多 120 个字符")
        String title,

        @NotBlank(message = "正文不能为空")
        @Size(max = 20000, message = "正文最多 20000 个字符")
        String content,

        @Size(max = 16, message = "语言标识过长")
        String language
) {
}
