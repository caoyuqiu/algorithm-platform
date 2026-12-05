package com.algojudge.server.submission.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.security.AuthUser;
import com.algojudge.server.submission.dto.CreateSubmissionRequest;
import com.algojudge.server.submission.dto.SubmissionResponse;
import com.algojudge.server.submission.dto.SubmissionSummary;
import com.algojudge.server.submission.service.SubmissionService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/submissions")
@RequiredArgsConstructor
public class SubmissionController {

    private final SubmissionService submissionService;

    @PostMapping
    public ResponseEntity<ApiResponse<SubmissionResponse>> create(
            @AuthenticationPrincipal AuthUser user,
            @Valid @RequestBody CreateSubmissionRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ResponseEntity.status(HttpStatus.CREATED)
                .body(ApiResponse.ok(submissionService.create(user.id(), request)));
    }

    @GetMapping
    public ApiResponse<List<SubmissionSummary>> listByProblem(
            @AuthenticationPrincipal AuthUser user,
            @RequestParam Integer problemNo,
            @RequestParam(required = false) Long contestId) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(submissionService.listByProblem(user.id(), problemNo, contestId));
    }

    @GetMapping("/mine")
    public ApiResponse<PageResult<SubmissionSummary>> mine(
            @AuthenticationPrincipal AuthUser user,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "20") int size,
            @RequestParam(required = false) String status,
            @RequestParam(required = false) Integer problemNo) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(submissionService.listMine(user.id(), page, size, status, problemNo));
    }

    @GetMapping("/{id}")
    public ApiResponse<SubmissionResponse> get(@AuthenticationPrincipal AuthUser user,
                                               @PathVariable Long id) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(submissionService.get(user.id(), id));
    }
}
