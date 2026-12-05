package com.algojudge.server.contest.dto;

/** 管理员发布/撤回比赛。 */
public record ContestPublishRequest(boolean published) {
}
