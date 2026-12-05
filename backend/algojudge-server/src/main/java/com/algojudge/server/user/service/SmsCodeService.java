package com.algojudge.server.user.service;

import com.algojudge.common.exception.BizException;
import com.algojudge.common.exception.ErrorCode;
import com.algojudge.server.user.dto.SmsCodeResponse;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Service;

import java.time.Duration;
import java.util.Set;

/**
 * 演示短信验证码。未接入真实短信服务，验证码固定为 123456；
 * 每次“获取验证码”写入 Redis，5 分钟有效，60 秒内不能重复发送。
 */
@Slf4j
@Service
@RequiredArgsConstructor
public class SmsCodeService {

    public static final String SCENE_REGISTER = "register";
    public static final String SCENE_RESET = "reset";
    public static final String SCENE_LOGIN = "login";
    public static final String SCENE_CHANGE_PHONE = "change-phone";

    private static final Set<String> SCENES =
            Set.of(SCENE_REGISTER, SCENE_RESET, SCENE_LOGIN, SCENE_CHANGE_PHONE);
    private static final String DEMO_CODE = "123456";
    private static final Duration CODE_TTL = Duration.ofMinutes(5);
    private static final Duration COOLDOWN = Duration.ofSeconds(60);

    private final StringRedisTemplate redisTemplate;

    public SmsCodeResponse send(String phone, String scene) {
        String normalized = scene == null ? "" : scene.trim().toLowerCase();
        if (!SCENES.contains(normalized)) {
            throw new BizException(ErrorCode.BAD_REQUEST, "验证码场景不正确");
        }
        String cooldownKey = cooldownKey(normalized, phone);
        Boolean first = redisTemplate.opsForValue().setIfAbsent(cooldownKey, "1", COOLDOWN);
        if (Boolean.FALSE.equals(first)) {
            throw new BizException(ErrorCode.TOO_MANY_REQUESTS, "验证码发送过于频繁，请稍后再试");
        }
        redisTemplate.opsForValue().set(codeKey(normalized, phone), DEMO_CODE, CODE_TTL);
        log.info("演示短信验证码已生成，手机号 {}，场景 {}", phone, normalized);
        return new SmsCodeResponse("验证码已发送", CODE_TTL.toSeconds(), COOLDOWN.toSeconds());
    }

    /** 校验成功后立即删除，保证一次性；失败保留到过期，允许用户重新输入。 */
    public boolean verify(String phone, String scene, String code) {
        if (code == null) {
            return false;
        }
        String key = codeKey(scene, phone);
        String expected = redisTemplate.opsForValue().get(key);
        if (expected == null || !expected.equals(code.trim())) {
            return false;
        }
        redisTemplate.delete(key);
        return true;
    }

    private String codeKey(String scene, String phone) {
        return "sms:code:" + scene + ":" + phone;
    }

    private String cooldownKey(String scene, String phone) {
        return "sms:cooldown:" + scene + ":" + phone;
    }
}
