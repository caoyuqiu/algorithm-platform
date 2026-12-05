package com.algojudge.server.notification.dto;

import java.time.LocalDateTime;

/** 消息中心列表项。 */
public record NotificationView(
        Long id,
        String type,
        String title,
        String content,
        String link,
        Long actorId,
        String actorName,
        String actorAvatar,
        boolean read,
        LocalDateTime createdAt) {
}
