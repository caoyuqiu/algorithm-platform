package com.algojudge.server.submission.dto;

import java.time.LocalDateTime;

public record SubmissionSummary(
        Long id,
        Integer problemNo,
        String problemTitle,
        String status,
        String language,
        Integer score,
        Integer timeUsedMs,
        Integer memoryUsedKb,
        LocalDateTime createdAt,
        Long contestId
) {
}
