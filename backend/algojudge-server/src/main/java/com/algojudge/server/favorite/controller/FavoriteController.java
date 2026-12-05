package com.algojudge.server.favorite.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.favorite.dto.FavoriteStatusResponse;
import com.algojudge.server.favorite.service.FavoriteService;
import com.algojudge.server.problem.dto.ProblemSummary;
import com.algojudge.server.security.AuthUser;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/favorites")
@RequiredArgsConstructor
public class FavoriteController {

    private final FavoriteService favoriteService;

    @PostMapping("/{problemNo}")
    public ApiResponse<FavoriteStatusResponse> toggle(@AuthenticationPrincipal AuthUser user,
                                                      @PathVariable Integer problemNo) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(favoriteService.toggle(user.id(), problemNo));
    }

    @GetMapping("/status")
    public ApiResponse<FavoriteStatusResponse> status(@AuthenticationPrincipal AuthUser user,
                                                      @RequestParam Integer problemNo) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(favoriteService.status(user.id(), problemNo));
    }

    @GetMapping
    public ApiResponse<PageResult<ProblemSummary>> list(@AuthenticationPrincipal AuthUser user,
                                                        @RequestParam(defaultValue = "1") int page,
                                                        @RequestParam(defaultValue = "20") int size) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(favoriteService.list(user.id(), page, size));
    }
}
