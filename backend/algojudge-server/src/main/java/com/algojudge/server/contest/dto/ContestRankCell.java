package com.algojudge.server.contest.dto;

/** 榜单中某位选手在某道题上的表现。 */
public record ContestRankCell(
        String label,
        boolean accepted,
        int wrongAttempts,
        Integer acceptedMinutes
) {
}
