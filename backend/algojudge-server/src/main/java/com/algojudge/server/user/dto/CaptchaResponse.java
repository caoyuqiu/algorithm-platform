package com.algojudge.server.user.dto;

/** 图形验证码：id 用于校验，图片以 base64 PNG 返回。 */
public record CaptchaResponse(String captchaId, String imageBase64, long expiresIn) {
}
