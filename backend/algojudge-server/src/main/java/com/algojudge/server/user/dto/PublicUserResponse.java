package com.algojudge.server.user.dto;

import com.algojudge.server.user.entity.User;

import java.time.LocalDateTime;

/** 他人主页可见的公开资料，不包含手机号、邮箱等隐私字段。 */
public record PublicUserResponse(
        Long id,
        String username,
        String nickname,
        String avatarUrl,
        String bio,
        String location,
        String school,
        String website,
        String role,
        Integer solvedCount,
        Integer submitCount,
        Integer acceptedCount,
        LocalDateTime createdAt
) {
    public static PublicUserResponse from(User user) {
        return new PublicUserResponse(
                user.getId(),
                user.getUsername(),
                user.getNickname(),
                user.getAvatarUrl(),
                user.getBio(),
                user.getLocation(),
                user.getSchool(),
                user.getWebsite(),
                user.getRole(),
                user.getSolvedCount(),
                user.getSubmitCount(),
                user.getAcceptedCount(),
                user.getCreatedAt()
        );
    }
}
