package com.algojudge.server.security;

/** 认证后放入 SecurityContext 的当前用户信息，只保留鉴权必需字段。 */
public record AuthUser(Long id, String username, String role) {
}
