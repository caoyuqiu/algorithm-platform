package com.algojudge.server.submission.dto;

public record SubmissionCaseResponse(
        int index,
        String status,
        Integer timeUsedMs,
        Integer memoryUsedKb,
        String message
) {
}
