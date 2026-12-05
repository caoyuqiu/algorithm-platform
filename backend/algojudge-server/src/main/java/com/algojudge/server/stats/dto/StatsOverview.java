package com.algojudge.server.stats.dto;

import java.util.List;

public record StatsOverview(
        Long userId,
        int days,
        String language,
        long solvedCount,
        long attemptedCount,
        long totalSubmissions,
        long acceptedSubmissions,
        int acRate,
        int currentStreak,
        int longestStreak,
        long totalProblems,
        List<DifficultyStat> difficulty,
        List<CategoryStat> categories,
        List<LanguageStat> languages,
        List<LanguageStat> languageOptions,
        List<TrendPoint> trend
) {
}
