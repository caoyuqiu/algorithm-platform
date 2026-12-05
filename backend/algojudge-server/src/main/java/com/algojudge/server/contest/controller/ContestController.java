package com.algojudge.server.contest.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.contest.dto.ContestDetail;
import com.algojudge.server.contest.dto.ContestRankItem;
import com.algojudge.server.contest.dto.ContestRegisterResponse;
import com.algojudge.server.contest.dto.ContestSummary;
import com.algojudge.server.contest.dto.ContestUpsertRequest;
import com.algojudge.server.contest.service.ContestService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/api/v1/contests")
@RequiredArgsConstructor
public class ContestController {

    private final ContestService contestService;

    @GetMapping
    public ApiResponse<PageResult<ContestSummary>> list(
            @RequestParam(defaultValue = "all") String scope,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "12") int size) {
        return ApiResponse.ok(contestService.listPublic(scope, page, size));
    }

    @GetMapping("/{id}")
    public ApiResponse<ContestDetail> detail(@AuthenticationPrincipal AuthUser user,
                                             @PathVariable Long id) {
        return ApiResponse.ok(contestService.detail(id, user));
    }

    @PostMapping
    public ApiResponse<ContestDetail> create(@AuthenticationPrincipal AuthUser user,
                                             @Valid @RequestBody ContestUpsertRequest request) {
        requireLogin(user);
        return ApiResponse.ok(contestService.createByUser(user.id(), request));
    }

    @DeleteMapping("/{id}")
    public ApiResponse<Void> delete(@AuthenticationPrincipal AuthUser user, @PathVariable Long id) {
        requireLogin(user);
        contestService.deleteByOwner(id, user);
        return ApiResponse.ok();
    }

    @PostMapping("/{id}/register")
    public ApiResponse<ContestRegisterResponse> register(@AuthenticationPrincipal AuthUser user,
                                                         @PathVariable Long id) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(contestService.register(id, user.id()));
    }

    @GetMapping("/{id}/ranking")
    public ApiResponse<List<ContestRankItem>> ranking(@PathVariable Long id) {
        return ApiResponse.ok(contestService.ranking(id));
    }

    private void requireLogin(AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
    }
}
