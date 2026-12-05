package com.algojudge.server.contest.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.contest.dto.ContestDetail;
import com.algojudge.server.contest.dto.ContestPublishRequest;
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
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/admin/contests")
@RequiredArgsConstructor
public class AdminContestController {

    private final ContestService contestService;

    @GetMapping
    public ApiResponse<PageResult<ContestSummary>> list(@AuthenticationPrincipal AuthUser user,
                                                        @RequestParam(defaultValue = "1") int page,
                                                        @RequestParam(defaultValue = "20") int size) {
        requireAdmin(user);
        return ApiResponse.ok(contestService.listAdmin(page, size));
    }

    @GetMapping("/{id}")
    public ApiResponse<ContestDetail> detail(@AuthenticationPrincipal AuthUser user,
                                             @PathVariable Long id) {
        requireAdmin(user);
        return ApiResponse.ok(contestService.adminDetail(id));
    }

    @PostMapping
    public ApiResponse<ContestDetail> create(@AuthenticationPrincipal AuthUser user,
                                            @Valid @RequestBody ContestUpsertRequest request) {
        requireAdmin(user);
        return ApiResponse.ok(contestService.create(user.id(), request));
    }

    @PutMapping("/{id}")
    public ApiResponse<ContestDetail> update(@AuthenticationPrincipal AuthUser user,
                                            @PathVariable Long id,
                                            @Valid @RequestBody ContestUpsertRequest request) {
        requireAdmin(user);
        return ApiResponse.ok(contestService.update(id, request));
    }

    @DeleteMapping("/{id}")
    public ApiResponse<Void> delete(@AuthenticationPrincipal AuthUser user, @PathVariable Long id) {
        requireAdmin(user);
        contestService.delete(id);
        return ApiResponse.ok();
    }

    @PostMapping("/{id}/publish")
    public ApiResponse<ContestSummary> publish(@AuthenticationPrincipal AuthUser user,
                                               @PathVariable Long id,
                                               @RequestBody ContestPublishRequest request) {
        requireAdmin(user);
        return ApiResponse.ok(contestService.publish(id, request.published(), user.id()));
    }

    private void requireAdmin(AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        if (!"ADMIN".equals(user.role())) {
            throw new BizException(ErrorCode.FORBIDDEN, "只有管理员可以管理比赛");
        }
    }
}
