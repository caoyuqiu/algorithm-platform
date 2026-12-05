package com.algojudge.server.problem.dto;

import java.util.List;

/** 分类树节点：一级分类的 count 为下属二级分类题目数之和。 */
public record CategoryNode(
        String name,
        long count,
        List<CategoryNode> children
) {
}
