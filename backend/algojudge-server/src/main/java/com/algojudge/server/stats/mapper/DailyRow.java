package com.algojudge.server.stats.mapper;

import lombok.Data;

/** 按天聚合的提交数。 */
@Data
public class DailyRow {

    private String day;
    private Integer total;
    private Integer accepted;
}
