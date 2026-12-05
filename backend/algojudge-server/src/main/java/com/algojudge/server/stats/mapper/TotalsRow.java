package com.algojudge.server.stats.mapper;

import lombok.Data;

/** 用户提交总量统计。 */
@Data
public class TotalsRow {

    private Long total;
    private Long accepted;
    private Long attempted;
    private Long solved;
}
