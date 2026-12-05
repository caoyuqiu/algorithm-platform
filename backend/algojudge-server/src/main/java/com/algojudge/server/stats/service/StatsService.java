package com.algojudge.server.stats.service;

import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.stats.dto.CategoryStat;
import com.algojudge.server.stats.dto.DifficultyStat;
import com.algojudge.server.stats.dto.HeatmapDay;
import com.algojudge.server.stats.dto.HeatmapResponse;
import com.algojudge.server.stats.dto.LanguageStat;
import com.algojudge.server.stats.dto.StatsOverview;
import com.algojudge.server.stats.dto.TrendPoint;
import com.algojudge.server.stats.mapper.DailyRow;
import com.algojudge.server.stats.mapper.LanguageRow;
import com.algojudge.server.stats.mapper.NameCountRow;
import com.algojudge.server.stats.mapper.StatsMapper;
import com.algojudge.server.stats.mapper.TotalsRow;
import com.algojudge.server.user.mapper.UserMapper;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

@Service
@RequiredArgsConstructor
public class StatsService {

    private static final DateTimeFormatter DAY_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM-dd");
    private static final DateTimeFormatter MONTH_FORMAT = DateTimeFormatter.ofPattern("yyyy-MM");
    private static final int TREND_DAILY_MAX_DAYS = 90;
    private static final List<String> DIFFICULTIES = List.of("EASY", "MEDIUM", "HARD");

    private final StatsMapper statsMapper;
    private final UserMapper userMapper;

    public HeatmapResponse heatmap(Long userId, int days, String language) {
        requireUser(userId);
        int span = Math.min(730, Math.max(7, days));
        String lang = normalizeLanguage(language);
        LocalDate end = LocalDate.now();
        LocalDate start = end.minusDays(span - 1L);
        Map<String, DailyRow> daily = loadDaily(userId, start, end, lang);

        List<HeatmapDay> items = new ArrayList<>(span);
        long totalSubmissions = 0;
        long acceptedSubmissions = 0;
        int activeDays = 0;
        for (LocalDate cursor = start; !cursor.isAfter(end); cursor = cursor.plusDays(1)) {
            String key = cursor.format(DAY_FORMAT);
            DailyRow row = daily.get(key);
            int total = totalOf(row);
            int accepted = acceptedOf(row);
            items.add(new HeatmapDay(key, total, accepted));
            totalSubmissions += total;
            acceptedSubmissions += accepted;
            if (total > 0) {
                activeDays++;
            }
        }
        return new HeatmapResponse(
                userId,
                start.format(DAY_FORMAT),
                end.format(DAY_FORMAT),
                span,
                totalSubmissions,
                acceptedSubmissions,
                activeDays,
                currentStreak(daily, end),
                longestStreak(daily, start, end),
                items);
    }

    public StatsOverview overview(Long userId, int days, String language) {
        requireUser(userId);
        int span = Math.min(730, Math.max(7, days));
        String lang = normalizeLanguage(language);
        LocalDate end = LocalDate.now();
        LocalDate start = end.minusDays(span - 1L);
        LocalDateTime since = start.atStartOfDay();
        LocalDateTime until = end.plusDays(1).atStartOfDay();

        TotalsRow totals = statsMapper.selectTotals(userId, since, until, lang);
        long total = totals == null ? 0 : valueOf(totals.getTotal());
        long accepted = totals == null ? 0 : valueOf(totals.getAccepted());
        long attempted = totals == null ? 0 : valueOf(totals.getAttempted());
        long solved = totals == null ? 0 : valueOf(totals.getSolved());

        Map<String, DailyRow> daily = loadDaily(userId, start, end, lang);

        Map<String, NameCountRow> difficultyRows = new HashMap<>();
        for (NameCountRow row : statsMapper.selectDifficulty(userId, since, until, lang)) {
            difficultyRows.put(row.getName(), row);
        }
        List<DifficultyStat> difficulty = new ArrayList<>(DIFFICULTIES.size());
        for (String name : DIFFICULTIES) {
            NameCountRow row = difficultyRows.get(name);
            difficulty.add(new DifficultyStat(name, countOf(row == null ? null : row.getSolved()),
                    countOf(row == null ? null : row.getAttempted())));
        }

        List<CategoryStat> categories = new ArrayList<>();
        for (NameCountRow row : statsMapper.selectCategory(userId, since, until, lang)) {
            categories.add(new CategoryStat(row.getName(), countOf(row.getSolved()), countOf(row.getAttempted())));
        }
        categories.sort(Comparator.comparingLong(CategoryStat::attempted).reversed()
                .thenComparing(Comparator.comparingLong(CategoryStat::solved).reversed())
                .thenComparing(CategoryStat::category));

        List<LanguageStat> languages = new ArrayList<>();
        for (LanguageRow row : statsMapper.selectLanguage(userId, since, until, lang)) {
            languages.add(new LanguageStat(row.getName(), valueOf(row.getTotal())));
        }

        List<LanguageStat> languageOptions = new ArrayList<>();
        for (LanguageRow row : statsMapper.selectLanguageAll(userId)) {
            languageOptions.add(new LanguageStat(row.getName(), valueOf(row.getTotal())));
        }

        int acRate = total == 0 ? 0 : (int) Math.round(accepted * 100.0 / total);
        return new StatsOverview(
                userId,
                span,
                lang,
                solved,
                attempted,
                total,
                accepted,
                acRate,
                currentStreak(daily, end),
                longestStreak(daily, start, end),
                statsMapper.countPublishedProblems(),
                difficulty,
                categories,
                languages,
                languageOptions,
                buildTrend(daily, start, end, span));
    }

    /** 窗口不超过 90 天按天返回，否则按月聚合，避免图表柱体过多。 */
    private List<TrendPoint> buildTrend(Map<String, DailyRow> daily, LocalDate start, LocalDate end, int span) {
        if (span <= TREND_DAILY_MAX_DAYS) {
            List<TrendPoint> trend = new ArrayList<>(span);
            for (LocalDate cursor = start; !cursor.isAfter(end); cursor = cursor.plusDays(1)) {
                DailyRow row = daily.get(cursor.format(DAY_FORMAT));
                trend.add(new TrendPoint(cursor.format(DAY_FORMAT), totalOf(row), acceptedOf(row)));
            }
            return trend;
        }
        Map<String, long[]> buckets = new LinkedHashMap<>();
        for (LocalDate cursor = start.withDayOfMonth(1); !cursor.isAfter(end); cursor = cursor.plusMonths(1)) {
            buckets.put(cursor.format(MONTH_FORMAT), new long[2]);
        }
        for (Map.Entry<String, DailyRow> entry : daily.entrySet()) {
            long[] bucket = buckets.get(entry.getKey().substring(0, 7));
            if (bucket != null) {
                bucket[0] += totalOf(entry.getValue());
                bucket[1] += acceptedOf(entry.getValue());
            }
        }
        List<TrendPoint> trend = new ArrayList<>(buckets.size());
        buckets.forEach((month, values) -> trend.add(new TrendPoint(month, (int) values[0], (int) values[1])));
        return trend;
    }

    private Map<String, DailyRow> loadDaily(Long userId, LocalDate start, LocalDate end, String language) {
        Map<String, DailyRow> daily = new HashMap<>();
        for (DailyRow row : statsMapper.selectDaily(userId, start.atStartOfDay(), end.plusDays(1).atStartOfDay(), language)) {
            daily.put(row.getDay(), row);
        }
        return daily;
    }

    /** 从今天（今天没有提交则从昨天）往前数连续活跃天数。 */
    private int currentStreak(Map<String, DailyRow> daily, LocalDate today) {
        LocalDate cursor = hasActivity(daily, today) ? today : today.minusDays(1);
        int streak = 0;
        while (hasActivity(daily, cursor)) {
            streak++;
            cursor = cursor.minusDays(1);
        }
        return streak;
    }

    private int longestStreak(Map<String, DailyRow> daily, LocalDate start, LocalDate end) {
        int longest = 0;
        int run = 0;
        for (LocalDate cursor = start; !cursor.isAfter(end); cursor = cursor.plusDays(1)) {
            if (hasActivity(daily, cursor)) {
                run++;
                longest = Math.max(longest, run);
            } else {
                run = 0;
            }
        }
        return longest;
    }

    private boolean hasActivity(Map<String, DailyRow> daily, LocalDate day) {
        return totalOf(daily.get(day.format(DAY_FORMAT))) > 0;
    }

    private static String normalizeLanguage(String language) {
        if (language == null) {
            return null;
        }
        String trimmed = language.trim();
        return trimmed.isEmpty() ? null : trimmed.toUpperCase(Locale.ROOT);
    }

    private static int totalOf(DailyRow row) {
        return row == null || row.getTotal() == null ? 0 : row.getTotal();
    }

    private static int acceptedOf(DailyRow row) {
        return row == null || row.getAccepted() == null ? 0 : row.getAccepted();
    }

    private static long valueOf(Long value) {
        return value == null ? 0 : value;
    }

    private static long countOf(Long value) {
        return value == null ? 0 : value;
    }

    private void requireUser(Long userId) {
        if (userMapper.selectById(userId) == null) {
            throw new BizException(ErrorCode.NOT_FOUND, "用户不存在");
        }
    }
}
