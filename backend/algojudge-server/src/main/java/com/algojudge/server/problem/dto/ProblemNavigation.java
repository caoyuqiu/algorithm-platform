package com.algojudge.server.problem.dto;

/** 相邻题目，按题号排序；到达边界时对应字段为 null。 */
public record ProblemNavigation(
        Integer prevNo,
        String prevTitle,
        Integer nextNo,
        String nextTitle
) {
}
