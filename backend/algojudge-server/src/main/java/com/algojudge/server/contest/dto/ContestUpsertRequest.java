package com.algojudge.server.contest.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.time.LocalDateTime;
import java.util.List;

/** 管理员创建/编辑比赛的请求体。 */
public record ContestUpsertRequest(
        @NotBlank(message = "比赛标题不能为空")
        @Size(max = 120, message = "标题不能超过 120 个字符")
        String title,

        @Size(max = 5000, message = "比赛说明不能超过 5000 个字符")
        String description,

        @NotNull(message = "开始时间不能为空")
        LocalDateTime startAt,

        @NotNull(message = "结束时间不能为空")
        LocalDateTime endAt,

        List<Integer> problemNos
) {
}
