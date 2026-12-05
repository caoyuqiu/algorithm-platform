package com.algojudge.judge.checker;

/**
 * 按题目配置返回比较器。SPJ 在 V1.1 实现，当前遇到直接报错而不是悄悄退化成文本比较。
 */
public final class Checkers {

    private static final OutputChecker TOKEN = new TokenChecker();
    private static final OutputChecker FLOAT = new FloatChecker();

    private Checkers() {
    }

    public static OutputChecker of(String checkerType) {
        if (checkerType == null || checkerType.isBlank() || "TOKEN".equalsIgnoreCase(checkerType)) {
            return TOKEN;
        }
        if ("FLOAT".equalsIgnoreCase(checkerType)) {
            return FLOAT;
        }
        throw new IllegalArgumentException("暂不支持的比较器: " + checkerType);
    }
}
