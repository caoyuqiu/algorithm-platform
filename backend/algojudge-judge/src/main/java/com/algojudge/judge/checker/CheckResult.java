package com.algojudge.judge.checker;

/**
 * 单个测试点的比较结果。
 *
 * <p>message 只允许包含位置信息（第几行），不包含任何输出内容，
 * 隐藏测试点不得通过错误信息泄露数据。
 */
public record CheckResult(boolean accepted, String message) {

    public static CheckResult ok() {
        return new CheckResult(true, null);
    }

    public static CheckResult fail(String message) {
        return new CheckResult(false, message);
    }
}
