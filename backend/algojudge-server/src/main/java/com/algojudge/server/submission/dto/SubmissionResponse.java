package com.algojudge.server.submission.dto;

import java.time.LocalDateTime;
import java.util.List;

public record SubmissionResponse(
        Long id,
        Integer problemNo,
        String problemTitle,
        String language,
        String status,
        Integer score,
        Integer timeUsedMs,
        Integer memoryUsedKb,
        String compileMessage,
        String sourceCode,
        LocalDateTime createdAt,
        Long contestId,
        List<SubmissionCaseResponse> cases
) {
}
