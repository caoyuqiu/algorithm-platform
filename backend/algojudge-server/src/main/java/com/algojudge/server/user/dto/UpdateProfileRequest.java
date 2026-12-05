package com.algojudge.server.user.dto;

import jakarta.validation.constraints.Size;

public record UpdateProfileRequest(
        @Size(max = 50, message = "昵称最多 50 个字符") String nickname,
        @Size(max = 512, message = "头像地址过长") String avatarUrl,
        @Size(max = 200, message = "个人简介最多 200 个字符") String bio,
        @Size(max = 100, message = "位置最多 100 个字符") String location,
        @Size(max = 100, message = "学校/公司最多 100 个字符") String school,
        @Size(max = 255, message = "个人网站地址过长") String website
) {
}
