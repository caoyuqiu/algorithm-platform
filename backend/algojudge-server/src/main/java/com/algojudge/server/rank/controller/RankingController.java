package com.algojudge.server.rank.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.api.PageResult;
import com.algojudge.server.rank.dto.RankingItem;
import com.algojudge.server.rank.service.RankingService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/ranking")
@RequiredArgsConstructor
public class RankingController {

    private final RankingService rankingService;

    @GetMapping
    public ApiResponse<PageResult<RankingItem>> list(
            @RequestParam(defaultValue = "total") String type,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "50") int size) {
        return ApiResponse.ok(rankingService.list(type, page, size));
    }
}
