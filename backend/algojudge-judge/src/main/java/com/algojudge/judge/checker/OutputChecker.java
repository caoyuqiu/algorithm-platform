package com.algojudge.judge.checker;

/**
 * 输出比较器：判断实际输出是否等价于期望输出。
 *
 * <p>实现必须只比较内容，不修改超时、内存等运行层的判定。
 */
public interface OutputChecker {

    /**
     * @param expected 标准输出
     * @param actual   选手输出
     * @param eps      浮点误差，仅 FLOAT 比较器使用
     */
    CheckResult check(String expected, String actual, double eps);
}
