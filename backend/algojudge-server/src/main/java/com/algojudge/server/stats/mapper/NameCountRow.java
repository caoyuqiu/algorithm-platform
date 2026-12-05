package com.algojudge.server.stats.mapper;

import lombok.Data;

/** 按名称分组的题目数统计（难度 / 分类）。 */
@Data
public class NameCountRow {

    private String name;
    private Long solved;
    private Long attempted;
}
