package com.algojudge.server.user.controller;

import com.algojudge.common.api.ApiResponse;
import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.user.dto.AuthResponse;
import com.algojudge.server.user.dto.BootstrapRequest;
import com.algojudge.server.user.dto.BootstrapStatusResponse;
import com.algojudge.server.user.dto.CaptchaResponse;
import com.algojudge.server.user.dto.LocalRegisterRequest;
import com.algojudge.server.user.dto.LoginRequest;
import com.algojudge.server.user.dto.RegisterRequest;
import com.algojudge.server.user.dto.ResetPasswordRequest;
import com.algojudge.server.user.dto.SmsCodeRequest;
import com.algojudge.server.user.dto.SmsLoginRequest;
import com.algojudge.server.user.dto.SmsCodeResponse;
import com.algojudge.server.user.service.AuthService;
import com.algojudge.server.user.service.CaptchaService;
import com.algojudge.server.user.service.SmsCodeService;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import lombok.RequiredArgsConstructor;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.util.StringUtils;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/v1/auth")
@RequiredArgsConstructor
public class AuthController {

    private final AuthService authService;
    private final CaptchaService captchaService;
    private final SmsCodeService smsCodeService;

    @Value("${algojudge.auth.registration-enabled:true}")
    private boolean registrationEnabled;

    /** 桌面版启动时探测：是否需要进初始化向导、是否开放自主注册。 */
    @GetMapping("/bootstrap-status")
    public ApiResponse<BootstrapStatusResponse> bootstrapStatus() {
        return ApiResponse.ok(new BootstrapStatusResponse(authService.hasAdmin(), registrationEnabled));
    }

    /** 首次启动创建唯一管理员；已初始化后返回 409。 */
    @PostMapping("/bootstrap")
    public ApiResponse<AuthResponse> bootstrap(@Valid @RequestBody BootstrapRequest request) {
        return ApiResponse.ok(authService.bootstrapAdmin(request));
    }

    /** 桌面版本地注册：用户名 + 密码，不依赖短信。 */
    @PostMapping("/register/local")
    public ApiResponse<AuthResponse> registerLocal(@Valid @RequestBody LocalRegisterRequest request) {
        if (!registrationEnabled) {
            throw new BizException(ErrorCode.FORBIDDEN, "当前版本已关闭自主注册，请联系管理员开通账号");
        }
        return ApiResponse.ok(authService.registerLocal(request));
    }

    @GetMapping("/captcha")
    public ApiResponse<CaptchaResponse> captcha() {
        return ApiResponse.ok(captchaService.generate());
    }

    @PostMapping("/sms-code")
    public ApiResponse<SmsCodeResponse> smsCode(@Valid @RequestBody SmsCodeRequest request) {
        return ApiResponse.ok(smsCodeService.send(request.phone(), request.scene()));
    }

    @PostMapping("/login/sms")
    public ApiResponse<AuthResponse> loginBySms(@Valid @RequestBody SmsLoginRequest request) {
        return ApiResponse.ok(authService.loginBySms(request.phone(), request.smsCode()));
    }

    @PostMapping("/reset-password")
    public ApiResponse<Void> resetPassword(@Valid @RequestBody ResetPasswordRequest request) {
        authService.resetPassword(request.phone(), request.smsCode(), request.newPassword());
        return ApiResponse.ok();
    }

    @PostMapping("/register")
    public ResponseEntity<ApiResponse<AuthResponse>> register(@Valid @RequestBody RegisterRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(ApiResponse.ok(authService.register(request)));
    }

    @PostMapping("/login")
    public ApiResponse<AuthResponse> login(@Valid @RequestBody LoginRequest request, HttpServletRequest httpRequest) {
        return ApiResponse.ok(authService.login(request, clientIp(httpRequest)));
    }

    private String clientIp(HttpServletRequest request) {
        String forwarded = request.getHeader("X-Forwarded-For");
        if (StringUtils.hasText(forwarded)) {
            return forwarded.split(",")[0].trim();
        }
        String realIp = request.getHeader("X-Real-IP");
        if (StringUtils.hasText(realIp)) {
            return realIp.trim();
        }
        return request.getRemoteAddr();
    }
}
