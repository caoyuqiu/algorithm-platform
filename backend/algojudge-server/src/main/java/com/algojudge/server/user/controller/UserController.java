package com.algojudge.server.user.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.security.AuthUser;
import com.algojudge.server.user.dto.ChangeEmailRequest;
import com.algojudge.server.user.dto.ChangePasswordRequest;
import com.algojudge.server.user.dto.ChangePhoneRequest;
import com.algojudge.server.user.dto.PublicUserResponse;
import com.algojudge.server.user.dto.UpdateProfileRequest;
import com.algojudge.server.user.dto.UserResponse;
import com.algojudge.server.user.service.UserService;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PatchMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/users")
@RequiredArgsConstructor
public class UserController {

    private final UserService userService;

    @GetMapping("/me")
    public ApiResponse<UserResponse> me(@AuthenticationPrincipal AuthUser user) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(userService.me(user.id()));
    }

    @GetMapping("/{userId}/profile")
    public ApiResponse<PublicUserResponse> publicProfile(@PathVariable Long userId) {
        return ApiResponse.ok(userService.publicProfile(userId));
    }

    @PatchMapping("/me")
    public ApiResponse<UserResponse> updateProfile(@AuthenticationPrincipal AuthUser user,
                                                   @Valid @RequestBody UpdateProfileRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(userService.updateProfile(user.id(), request));
    }

    @PutMapping("/me/password")
    public ApiResponse<Void> changePassword(@AuthenticationPrincipal AuthUser user,
                                            @Valid @RequestBody ChangePasswordRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        userService.changePassword(user.id(), request);
        return ApiResponse.ok();
    }

    @PutMapping("/me/email")
    public ApiResponse<UserResponse> changeEmail(@AuthenticationPrincipal AuthUser user,
                                                 @Valid @RequestBody ChangeEmailRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(userService.changeEmail(user.id(), request));
    }

    @PutMapping("/me/phone")
    public ApiResponse<UserResponse> changePhone(@AuthenticationPrincipal AuthUser user,
                                                 @Valid @RequestBody ChangePhoneRequest request) {
        if (user == null) {
            throw new BizException(ErrorCode.UNAUTHORIZED);
        }
        return ApiResponse.ok(userService.changePhone(user.id(), request));
    }
}
