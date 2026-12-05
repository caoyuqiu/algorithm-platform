package com.algojudge.server.user.dto;

public record SmsCodeResponse(String message, long expiresIn, long cooldownSeconds) {
}
