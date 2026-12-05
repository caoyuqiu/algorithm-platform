package com.algojudge.server.problem.mapper;

import lombok.Data;

/** 相邻题目查询的行结果。 */
@Data
public class ProblemNavRow {

    private Integer problemNo;
    private String title;
}
