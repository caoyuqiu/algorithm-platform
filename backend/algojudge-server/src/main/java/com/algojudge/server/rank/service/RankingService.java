package com.algojudge.server.rank.service;

import com.algojudge.common.api.PageResult;
import com.algojudge.server.rank.dto.RankingItem;
import com.algojudge.server.rank.mapper.RankingMapper;
import com.algojudge.server.rank.mapper.RankingRow;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;

import java.time.LocalDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.function.Function;
import java.util.stream.Collectors;

@Service
@RequiredArgsConstructor
public class RankingService {

    private static final int MAX_PAGE_SIZE = 100;
    private static final int WEEKLY_DAYS = 7;

    private final RankingMapper rankingMapper;

    public PageResult<RankingItem> list(String type, int page, int size) {
        int safePage = Math.max(1, page);
        int safeSize = Math.min(Math.max(1, size), MAX_PAGE_SIZE);
        int offset = (safePage - 1) * safeSize;

        if ("weekly".equalsIgnoreCase(type)) {
            return weekly(safePage, safeSize, offset);
        }
        return total(safePage, safeSize, offset);
    }

    private PageResult<RankingItem> total(int page, int size, int offset) {
        List<RankingRow> rows = rankingMapper.selectTotal(size, offset);
        List<RankingItem> items = new ArrayList<>(rows.size());
        for (int i = 0; i < rows.size(); i++) {
            items.add(toItem(rows.get(i), offset + i + 1));
        }
        return PageResult.of(items, rankingMapper.countTotal(), page, size);
    }

    private PageResult<RankingItem> weekly(int page, int size, int offset) {
        LocalDateTime since = LocalDateTime.now(ZoneOffset.UTC).minusDays(WEEKLY_DAYS);
        List<RankingRow> rows = rankingMapper.selectWeekly(since, size, offset);
        long total = rankingMapper.countWeekly(since);
        if (rows.isEmpty()) {
            return PageResult.of(List.of(), total, page, size);
        }

        Map<Long, RankingRow> profiles = rankingMapper
                .selectByIds(rows.stream().map(RankingRow::getUserId).toList())
                .stream()
                .collect(Collectors.toMap(RankingRow::getUserId, Function.identity()));

        List<RankingItem> items = new ArrayList<>(rows.size());
        for (int i = 0; i < rows.size(); i++) {
            RankingRow weeklyRow = rows.get(i);
            RankingRow profile = profiles.get(weeklyRow.getUserId());
            items.add(new RankingItem(
                    offset + i + 1,
                    weeklyRow.getUserId(),
                    profile == null ? null : profile.getUsername(),
                    profile == null ? "未知用户" : profile.getNickname(),
                    profile == null ? null : profile.getAvatarUrl(),
                    nullToZero(weeklyRow.getSolvedCount()),
                    nullToZero(weeklyRow.getAcceptedCount()),
                    profile == null ? 0 : nullToZero(profile.getSubmitCount())));
        }
        return PageResult.of(items, total, page, size);
    }

    private RankingItem toItem(RankingRow row, int rank) {
        return new RankingItem(
                rank,
                row.getUserId(),
                row.getUsername(),
                row.getNickname(),
                row.getAvatarUrl(),
                nullToZero(row.getSolvedCount()),
                nullToZero(row.getAcceptedCount()),
                nullToZero(row.getSubmitCount()));
    }

    private int nullToZero(Integer value) {
        return value == null ? 0 : value;
    }
}
