package com.algojudge.judge.checker;

import java.util.regex.Pattern;

/**
 * 浮点比较器：token 级混合比较。
 *
 * <p>两侧都是数字形态的 token 按误差比较，其余 token 仍精确比较，
 * 因此 {@code Case #1: 3.14159} 这类带前缀的输出不会被整行判错。
 * NaN / Infinity 一律不通过。
 */
public class FloatChecker implements OutputChecker {

    private static final Pattern NUMBER =
            Pattern.compile("[+-]?(\\d+(\\.\\d*)?|\\.\\d+)([eE][+-]?\\d+)?");

    @Override
    public CheckResult check(String expected, String actual, double eps) {
        TokenStream expectedTokens = TokenStream.of(expected);
        TokenStream actualTokens = TokenStream.of(actual);

        int size = Math.min(expectedTokens.size(), actualTokens.size());
        for (int i = 0; i < size; i++) {
            String left = expectedTokens.get(i);
            String right = actualTokens.get(i);
            if (left.equals(right)) {
                continue;
            }
            Double leftValue = parseNumber(left);
            Double rightValue = parseNumber(right);
            if (leftValue == null || rightValue == null || !closeEnough(leftValue, rightValue, eps)) {
                return CheckResult.fail("第 " + actualTokens.lineOf(i) + " 行不一致");
            }
        }
        if (expectedTokens.size() != actualTokens.size()) {
            return CheckResult.fail("第 " + actualTokens.lineOf(size) + " 行附近输出数量不一致");
        }
        return CheckResult.ok();
    }

    private boolean closeEnough(double expected, double actual, double eps) {
        if (!Double.isFinite(expected) || !Double.isFinite(actual)) {
            return false;
        }
        double diff = Math.abs(expected - actual);
        return diff <= eps || diff <= eps * Math.max(1.0, Math.abs(expected));
    }

    private Double parseNumber(String token) {
        if (!NUMBER.matcher(token).matches()) {
            return null;
        }
        try {
            double value = Double.parseDouble(token);
            return Double.isFinite(value) ? value : null;
        } catch (NumberFormatException ex) {
            return null;
        }
    }
}
