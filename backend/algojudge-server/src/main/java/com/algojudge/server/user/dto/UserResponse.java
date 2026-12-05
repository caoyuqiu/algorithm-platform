package com.algojudge.server.user.dto;

import com.algojudge.server.user.entity.User;

import java.time.LocalDateTime;

/** 不暴露 password_hash、status 等敏感字段。 */
public record UserResponse(
        Long id,
        String username,
        String phone,
        String nickname,
        String email,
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
    public static UserResponse from(User user) {
        return new UserResponse(
                user.getId(),
                user.getUsername(),
                user.getPhone(),
                user.getNickname(),
                user.getEmail(),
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
