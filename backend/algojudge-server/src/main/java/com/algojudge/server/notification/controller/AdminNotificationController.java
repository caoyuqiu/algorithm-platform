package com.algojudge.server.notification.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.notification.service.NotificationService;
import com.algojudge.server.security.AuthUser;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

/** 管理端：向全员发布系统公告。 */
@RestController
@RequestMapping("/api/v1/admin/notifications")
@RequiredArgsConstructor
public class AdminNotificationController {

    private final NotificationService notificationService;

    public record AnnouncementRequest(
            @NotBlank(message = "请填写公告标题")
            @Size(max = 120, message = "公告标题最多 120 字")
            String title,
            @NotBlank(message = "请填写公告内容")
            @Size(max = 500, message = "公告内容最多 500 字")
            String content,
            @Size(max = 255, message = "跳转地址过长")
            String link
    ) {
    }

    @PostMapping("/announcements")
    public ApiResponse<Map<String, Object>> announce(@AuthenticationPrincipal AuthUser user,
                                                      @Valid @RequestBody AnnouncementRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        if (!"ADMIN".equals(user.role())) {
            throw new BizException(ErrorCode.FORBIDDEN);
        }
        String link = request.link() == null ? "" : request.link().trim();
        if (!link.startsWith("/")) {
            link = "/messages";
        }
        int sent = notificationService.announce(user.id(), request.title(), request.content(), link);
        return ApiResponse.ok(Map.of("sent", sent));
    }
}
