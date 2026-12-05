package com.algojudge.server.run.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.run.dto.RunCodeRequest;
import com.algojudge.server.run.dto.RunResult;
import com.algojudge.server.run.service.CodeRunService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/run")
@RequiredArgsConstructor
public class RunController {

    private final CodeRunService codeRunService;

    @PostMapping
    public ApiResponse<RunResult> run(@AuthenticationPrincipal AuthUser user,
                                      @Valid @RequestBody RunCodeRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(codeRunService.run(user.id(), request));
    }
}
