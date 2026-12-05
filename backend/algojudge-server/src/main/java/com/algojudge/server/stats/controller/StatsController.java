package com.algojudge.server.stats.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.server.stats.dto.HeatmapResponse;
import com.algojudge.server.stats.dto.StatsOverview;
import com.algojudge.server.stats.service.StatsService;
import lombok.RequiredArgsConstructor;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/users/{userId}/stats")
@RequiredArgsConstructor
public class StatsController {

    private final StatsService statsService;

    @GetMapping("/heatmap")
    public ApiResponse<HeatmapResponse> heatmap(@PathVariable Long userId,
                                                @RequestParam(defaultValue = "365") int days,
                                                @RequestParam(required = false) String language) {
        return ApiResponse.ok(statsService.heatmap(userId, days, language));
    }

    @GetMapping("/overview")
    public ApiResponse<StatsOverview> overview(@PathVariable Long userId,
                                               @RequestParam(defaultValue = "365") int days,
                                               @RequestParam(required = false) String language) {
        return ApiResponse.ok(statsService.overview(userId, days, language));
    }
}
