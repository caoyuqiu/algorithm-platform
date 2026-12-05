package com.algojudge.server.user.service;

import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.security.JwtService;
import com.algojudge.server.user.dto.AuthResponse;
import com.algojudge.server.user.dto.BootstrapRequest;
import com.algojudge.server.user.dto.LocalRegisterRequest;
import com.algojudge.server.user.dto.LoginRequest;
import com.algojudge.server.user.dto.RegisterRequest;
import com.algojudge.server.user.dto.UserResponse;
import com.algojudge.server.user.entity.User;
import com.algojudge.server.user.mapper.UserMapper;
import com.baomidou.mybatisplus.core.conditions.query.LambdaQueryWrapper;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.time.Duration;
import java.time.LocalDateTime;
import java.time.ZoneOffset;

/** 注册、登录与 JWT 签发。登录失败按账号 + IP 做 Redis 限流。 */
@Service
@RequiredArgsConstructor
public class AuthService {

    private static final int MAX_LOGIN_FAILURES = 5;
    private static final Duration LOGIN_FAILURE_TTL = Duration.ofMinutes(1);
    private static final String LOGIN_FAIL_KEY = "login:fail:";

    private final UserMapper userMapper;
    private final PasswordEncoder passwordEncoder;
    private final JwtService jwtService;
    private final StringRedisTemplate redisTemplate;
    private final CaptchaService captchaService;
    private final SmsCodeService smsCodeService;

    @Transactional
    public AuthResponse register(RegisterRequest request) {
        String phone = request.phone().trim();
        if (!smsCodeService.verify(phone, SmsCodeService.SCENE_REGISTER, request.smsCode())) {
            throw new BizException(ErrorCode.SMS_CODE_INVALID);
        }
        if (userMapper.exists(new LambdaQueryWrapper<User>().eq(User::getPhone, phone))) {
            throw new BizException(ErrorCode.PHONE_TAKEN);
        }

        User user = new User();
        user.setPhone(phone);
        user.setUsername("u" + phone);
        user.setPasswordHash(passwordEncoder.encode(request.password()));
        user.setNickname(StringUtils.hasText(request.nickname())
                ? request.nickname().trim()
                : "用户" + phone.substring(phone.length() - 4));
        user.setRole("USER");
        user.setStatus("ACTIVE");
        user.setSolvedCount(0);
        user.setSubmitCount(0);
        user.setAcceptedCount(0);
        user.setLastLoginAt(nowUtc());
        userMapper.insert(user);

        // 回查一次，拿到数据库默认值（created_at 等）
        User saved = userMapper.selectById(user.getId());
        return issueToken(saved != null ? saved : user);
    }

    public AuthResponse login(LoginRequest request, String clientIp) {
        verifyCaptcha(request.captchaId(), request.captchaCode());
        String account = request.account().trim();
        String failKey = LOGIN_FAIL_KEY + account + ":" + clientIp;

        String failures = redisTemplate.opsForValue().get(failKey);
        if (failures != null && parseCount(failures) >= MAX_LOGIN_FAILURES) {
            throw new BizException(ErrorCode.TOO_MANY_REQUESTS, "登录失败次数过多，请 1 分钟后再试");
        }

        User user = userMapper.selectOne(new LambdaQueryWrapper<User>()
                .and(wrapper -> wrapper.eq(User::getUsername, account)
                        .or().eq(User::getPhone, account)
                        .or().eq(User::getEmail, account))
                .last("LIMIT 1"));

        if (user == null || !passwordEncoder.matches(request.password(), user.getPasswordHash())) {
            recordLoginFailure(failKey);
            throw new BizException(ErrorCode.LOGIN_FAILED);
        }
        if ("BANNED".equals(user.getStatus())) {
            throw new BizException(ErrorCode.FORBIDDEN, "账号已被封禁");
        }

        redisTemplate.delete(failKey);
        User update = new User();
        update.setId(user.getId());
        update.setLastLoginAt(nowUtc());
        userMapper.updateById(update);
        user.setLastLoginAt(update.getLastLoginAt());

        return issueToken(user);
    }

    public AuthResponse loginBySms(String phone, String smsCode) {
        String normalizedPhone = phone.trim();
        if (!smsCodeService.verify(normalizedPhone, SmsCodeService.SCENE_LOGIN, smsCode)) {
            throw new BizException(ErrorCode.SMS_CODE_INVALID);
        }
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>().eq(User::getPhone, normalizedPhone));
        if (user == null) {
            throw new BizException(ErrorCode.LOGIN_FAILED, "手机号未注册");
        }
        if ("BANNED".equals(user.getStatus())) {
            throw new BizException(ErrorCode.FORBIDDEN, "账号已被封禁");
        }
        User update = new User();
        update.setId(user.getId());
        update.setLastLoginAt(nowUtc());
        userMapper.updateById(update);
        user.setLastLoginAt(update.getLastLoginAt());
        return issueToken(user);
    }

    @Transactional
    public void resetPassword(String phone, String smsCode, String newPassword) {
        String normalizedPhone = phone.trim();
        if (!smsCodeService.verify(normalizedPhone, SmsCodeService.SCENE_RESET, smsCode)) {
            throw new BizException(ErrorCode.SMS_CODE_INVALID);
        }
        User user = userMapper.selectOne(new LambdaQueryWrapper<User>().eq(User::getPhone, normalizedPhone));
        if (user == null) {
            throw new BizException(ErrorCode.BAD_REQUEST, "该手机号未注册");
        }
        if ("BANNED".equals(user.getStatus())) {
            throw new BizException(ErrorCode.FORBIDDEN, "账号已被封禁");
        }
        User update = new User();
        update.setId(user.getId());
        update.setPasswordHash(passwordEncoder.encode(newPassword));
        userMapper.updateById(update);
    }

    /** 系统是否已经存在管理员；首次启动向导据此判断是否允许初始化。 */
    public boolean hasAdmin() {
        return userMapper.exists(new LambdaQueryWrapper<User>().eq(User::getRole, "ADMIN"));
    }

    /** 首次启动创建唯一管理员，初始化完成后该入口永久失效。 */
    @Transactional
    public AuthResponse bootstrapAdmin(BootstrapRequest request) {
        if (hasAdmin()) {
            throw new BizException(ErrorCode.CONFLICT, "系统已完成初始化，请直接登录");
        }
        String username = request.username().trim();
        if (userMapper.exists(new LambdaQueryWrapper<User>().eq(User::getUsername, username))) {
            throw new BizException(ErrorCode.USERNAME_TAKEN);
        }

        User user = new User();
        user.setUsername(username);
        user.setPasswordHash(passwordEncoder.encode(request.password()));
        user.setNickname(StringUtils.hasText(request.nickname()) ? request.nickname().trim() : username);
        user.setRole("ADMIN");
        user.setStatus("ACTIVE");
        user.setSolvedCount(0);
        user.setSubmitCount(0);
        user.setAcceptedCount(0);
        user.setLastLoginAt(nowUtc());
        userMapper.insert(user);

        User saved = userMapper.selectById(user.getId());
        return issueToken(saved != null ? saved : user);
    }

    /** 桌面版本地注册：用户名 + 密码，不经过手机号与短信验证码。 */
    @Transactional
    public AuthResponse registerLocal(LocalRegisterRequest request) {
        String username = request.username().trim();
        if (userMapper.exists(new LambdaQueryWrapper<User>().eq(User::getUsername, username))) {
            throw new BizException(ErrorCode.USERNAME_TAKEN);
        }

        User user = new User();
        user.setUsername(username);
        user.setPasswordHash(passwordEncoder.encode(request.password()));
        user.setNickname(StringUtils.hasText(request.nickname()) ? request.nickname().trim() : username);
        user.setRole("USER");
        user.setStatus("ACTIVE");
        user.setSolvedCount(0);
        user.setSubmitCount(0);
        user.setAcceptedCount(0);
        user.setLastLoginAt(nowUtc());
        userMapper.insert(user);

        User saved = userMapper.selectById(user.getId());
        return issueToken(saved != null ? saved : user);
    }

    private void verifyCaptcha(String captchaId, String captchaCode) {
        if (!captchaService.verify(captchaId, captchaCode)) {
            throw new BizException(ErrorCode.CAPTCHA_INVALID);
        }
    }

    private AuthResponse issueToken(User user) {
        String token = jwtService.generate(user);
        return new AuthResponse("Bearer", token, jwtService.accessTokenSeconds(), UserResponse.from(user));
    }

    private void recordLoginFailure(String failKey) {
        Long count = redisTemplate.opsForValue().increment(failKey);
        if (count != null && count == 1L) {
            redisTemplate.expire(failKey, LOGIN_FAILURE_TTL);
        }
    }

    private int parseCount(String value) {
        try {
            return Integer.parseInt(value);
        } catch (NumberFormatException ex) {
            return 0;
        }
    }

    private LocalDateTime nowUtc() {
        return LocalDateTime.now(ZoneOffset.UTC);
    }
}
