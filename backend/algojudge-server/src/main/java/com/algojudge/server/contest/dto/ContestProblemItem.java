package com.algojudge.server.contest.dto;

/** 比赛详情中的赛题项。 */
public record ContestProblemItem(
        String label,
        Integer problemNo,
        String title,
        String difficulty,
        int solvedCount,
        String myStatus
) {
}
