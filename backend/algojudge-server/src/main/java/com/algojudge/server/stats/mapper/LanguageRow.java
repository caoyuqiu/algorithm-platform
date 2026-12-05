package com.algojudge.server.stats.mapper;

import lombok.Data;

/** 按语言分组的提交次数。 */
@Data
public class LanguageRow {

    private String name;
    private Long total;
}
