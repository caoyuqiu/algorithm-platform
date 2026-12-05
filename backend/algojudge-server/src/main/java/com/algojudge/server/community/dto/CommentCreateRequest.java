package com.algojudge.server.community.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

/** parentId 为空表示顶层评论，否则为被回复评论的 id。 */
public record CommentCreateRequest(
        @NotBlank(message = "评论内容不能为空")
        @Size(max = 2000, message = "评论最多 2000 个字符")
        String content,

        Long parentId
) {
}
