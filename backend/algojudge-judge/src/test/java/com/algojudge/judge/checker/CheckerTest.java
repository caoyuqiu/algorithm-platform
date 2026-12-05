package com.algojudge.judge.checker;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class CheckerTest {

    private final OutputChecker token = Checkers.of("TOKEN");
    private final OutputChecker floating = Checkers.of("FLOAT");

    @Test
    void tokenAllowsTrailingSpacesAndBlankLines() {
        assertTrue(token.check("1 2\n3\n", "1 2   \r\n3\r\n\r\n", 0).accepted());
    }

    @Test
    void tokenRejectsMergedNumbers() {
        assertFalse(token.check("12\n", "1 2\n", 0).accepted());
    }

    @Test
    void tokenRejectsCaseDifference() {
        assertFalse(token.check("Yes\n", "yes\n", 0).accepted());
    }

    @Test
    void tokenReportsLineNumberOnly() {
        CheckResult result = token.check("1\n2\n3\n", "1\n9\n3\n", 0);
        assertFalse(result.accepted());
        assertTrue(result.message().contains("第 2 行"));
    }

    @Test
    void floatAcceptsSmallDifference() {
        assertTrue(floating.check("3.1415926\n", "3.1415927\n", 1e-6).accepted());
    }

    @Test
    void floatRejectsLargeDifference() {
        assertFalse(floating.check("3.14159\n", "3.14259\n", 1e-6).accepted());
    }

    @Test
    void floatComparesNumbersInsideTextTokens() {
        assertTrue(floating.check("Case #1: 0.3333333\n", "Case #1: 0.3333334\n", 1e-6).accepted());
    }

    @Test
    void floatTreatsNanAsWrong() {
        assertFalse(floating.check("1.0\n", "nan\n", 1e-6).accepted());
    }

    @Test
    void floatStillChecksTokenCount() {
        assertFalse(floating.check("1.0 2.0\n", "1.0\n", 1e-6).accepted());
    }
}
