package com.algojudge.common.api;

import java.time.Instant;

/**
 * 统一响应结构。成功时 code = 0；失败时 code 使用业务错误码。
 *
 * <p>traceId 不放在响应体里，统一通过响应头 {@code X-Trace-Id} 返回。
 */
public record ApiResponse<T>(int code, String message, T data, Instant timestamp) {

    public static <T> ApiResponse<T> ok(T data) {
        return new ApiResponse<>(0, "ok", data, Instant.now());
    }

    public static ApiResponse<Void> ok() {
        return ok(null);
    }

    public static <T> ApiResponse<T> error(int code, String message) {
        return new ApiResponse<>(code, message, null, Instant.now());
    }

    public static <T> ApiResponse<T> error(int code, String message, T data) {
        return new ApiResponse<>(code, message, data, Instant.now());
    }
}
