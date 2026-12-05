package com.algojudge.server.notification.service;

import com.algojudge.server.contest.entity.Contest;
import com.algojudge.server.contest.mapper.ContestMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.Duration;
import java.time.LocalDateTime;
import java.util.List;

/** 比赛开始前 30 分钟内，给已报名用户发送一次开赛提醒。 */
@Component
@RequiredArgsConstructor
public class ContestReminderScheduler {

    private final ContestMapper contestMapper;
    private final NotificationService notificationService;

    @Scheduled(initialDelayString = "PT30S", fixedDelayString = "PT60S")
    public void remindStartingContests() {
        LocalDateTime now = LocalDateTime.now();
        List<Contest> contests = contestMapper.selectList(new LambdaQueryWrapper<Contest>()
                .eq(Contest::getStatus, "PUBLISHED")
                .gt(Contest::getStartAt, now)
                .le(Contest::getStartAt, now.plusMinutes(30)));
        for (Contest contest : contests) {
            long minutes = Math.max(0, Duration.between(now, contest.getStartAt()).toMinutes());
            notificationService.remindContestStarting(contest, minutes);
        }
    }
}
