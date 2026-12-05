package com.algojudge.server.contest.dto;

/** 报名结果。 */
public record ContestRegisterResponse(boolean registered, int registeredCount) {
}
