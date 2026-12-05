package com.algojudge.server.user.dto;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

/** 桌面版首次启动：创建唯一的系统管理员。 */
public record BootstrapRequest(
        @NotBlank(message = "用户名不能为空")
        @Pattern(regexp = "^[A-Za-z0-9_]{3,32}$", message = "用户名为 3~32 位字母、数字或下划线")
        String username,

        @NotBlank(message = "昵称不能为空")
        @Size(max = 50, message = "昵称最多 50 个字符")
        String nickname,

        @NotBlank(message = "密码不能为空")
        @Size(min = 8, max = 64, message = "密码长度需为 8~64 位")
        @Pattern(regexp = "^(?=.*[A-Za-z])(?=.*\\d).+$", message = "密码需同时包含字母和数字")
        String password
) {
}
