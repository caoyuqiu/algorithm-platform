package com.algojudge.common.exception;

import org.springframework.http.HttpStatus;

/** 业务错误码。HTTP 状态与错误码分离，前端只需识别 code。 */
public enum ErrorCode {

    OK(0, HttpStatus.OK, "ok"),
    BAD_REQUEST(40000, HttpStatus.BAD_REQUEST, "请求参数错误"),
    VALIDATION_FAILED(40001, HttpStatus.BAD_REQUEST, "参数校验失败"),
    CAPTCHA_INVALID(40002, HttpStatus.BAD_REQUEST, "验证码错误或已过期"),
    SMS_CODE_INVALID(40003, HttpStatus.BAD_REQUEST, "短信验证码错误"),
    PASSWORD_INVALID(40004, HttpStatus.BAD_REQUEST, "当前密码不正确"),
    UNAUTHORIZED(40100, HttpStatus.UNAUTHORIZED, "未登录或登录已过期"),
    LOGIN_FAILED(40101, HttpStatus.UNAUTHORIZED, "账号或密码错误"),
    FORBIDDEN(40300, HttpStatus.FORBIDDEN, "没有操作权限"),
    NOT_FOUND(40400, HttpStatus.NOT_FOUND, "资源不存在"),
    CONFLICT(40900, HttpStatus.CONFLICT, "资源冲突"),
    USERNAME_TAKEN(40901, HttpStatus.CONFLICT, "用户名已被占用"),
    EMAIL_TAKEN(40902, HttpStatus.CONFLICT, "邮箱已被注册"),
    PHONE_TAKEN(40903, HttpStatus.CONFLICT, "手机号已被注册"),
    TOO_MANY_REQUESTS(42900, HttpStatus.TOO_MANY_REQUESTS, "请求过于频繁，请稍后再试"),
    INTERNAL_ERROR(50000, HttpStatus.INTERNAL_SERVER_ERROR, "服务器内部错误");

    private final int code;
    private final HttpStatus httpStatus;
    private final String message;

    ErrorCode(int code, HttpStatus httpStatus, String message) {
        this.code = code;
        this.httpStatus = httpStatus;
        this.message = message;
    }

    public int getCode() {
        return code;
    }

    public HttpStatus getHttpStatus() {
        return httpStatus;
    }

    public String getMessage() {
        return message;
    }
}
