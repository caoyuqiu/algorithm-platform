package com.algojudge.server.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

/** JWT 配置。secret 至少 32 字节，正式环境必须通过环境变量覆盖。 */
@ConfigurationProperties(prefix = "algojudge.jwt")
public record JwtProperties(String secret, long accessTokenMinutes) {
}
