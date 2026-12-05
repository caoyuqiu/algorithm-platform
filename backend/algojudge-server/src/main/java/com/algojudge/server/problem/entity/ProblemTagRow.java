package com.algojudge.server.problem.entity;

import lombok.Data;

/** problem_tags 关联行，只用于查询和批量组装。 */
@Data
public class ProblemTagRow {

    private Long problemId;
    private Long tagId;
}
