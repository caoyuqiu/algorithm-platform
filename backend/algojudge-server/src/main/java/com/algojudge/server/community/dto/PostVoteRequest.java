package com.algojudge.server.community.dto;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotNull;

/** value：1 点赞、-1 点踩、0 取消。 */
public record PostVoteRequest(
        @NotNull(message = "投票值不能为空")
        @Min(value = -1, message = "投票值只能是 -1、0 或 1")
        @Max(value = 1, message = "投票值只能是 -1、0 或 1")
        Integer value
) {
}
