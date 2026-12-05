package com.algojudge.server.community.dto;

/** 管理员对题解/讨论的处置，只传需要修改的字段。 */
public record ModerationRequest(Boolean pinned, Boolean featured, Boolean hidden) {
}
