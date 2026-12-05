package com.algojudge.judge.checker;

/**
 * 默认比较器：按 token 流逐一精确比较（大小写敏感）。
 *
 * <p>容忍行尾空格、行内多余空格和末尾空行，但 token 数量必须一致，
 * 因此 {@code 1 2} 与 {@code 12} 不会被判等。
 */
public class TokenChecker implements OutputChecker {

    @Override
    public CheckResult check(String expected, String actual, double eps) {
        TokenStream expectedTokens = TokenStream.of(expected);
        TokenStream actualTokens = TokenStream.of(actual);

        int size = Math.min(expectedTokens.size(), actualTokens.size());
        for (int i = 0; i < size; i++) {
            if (!expectedTokens.get(i).equals(actualTokens.get(i))) {
                return CheckResult.fail("第 " + actualTokens.lineOf(i) + " 行不一致");
            }
        }
        if (expectedTokens.size() != actualTokens.size()) {
            return CheckResult.fail("第 " + actualTokens.lineOf(size) + " 行附近输出数量不一致");
        }
        return CheckResult.ok();
    }
}
