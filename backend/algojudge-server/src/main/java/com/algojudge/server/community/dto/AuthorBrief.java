package com.algojudge.server.community.dto;

import com.algojudge.server.user.entity.User;

/** 社区内容里的作者信息，只暴露公开字段。 */
public record AuthorBrief(Long id, String username, String nickname, String avatarUrl) {

    public static AuthorBrief from(User user) {
        if (user == null) {
            return new AuthorBrief(null, "unknown", "已注销用户", null);
        }
        return new AuthorBrief(user.getId(), user.getUsername(), user.getNickname(), user.getAvatarUrl());
    }
}
