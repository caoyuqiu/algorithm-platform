package com.algojudge.server.stats.dto;

import java.util.List;

public record HeatmapResponse(
        Long userId,
        String startDate,
        String endDate,
        int days,
        long totalSubmissions,
        long acceptedSubmissions,
        int activeDays,
        int currentStreak,
        int longestStreak,
        List<HeatmapDay> items
) {
}
