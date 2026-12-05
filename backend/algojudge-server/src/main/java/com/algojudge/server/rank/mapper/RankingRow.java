package com.algojudge.server.rank.mapper;

import lombok.Data;

/** 排行查询的行结果，总榜与周榜共用。 */
@Data
public class RankingRow {

    private Long userId;
    private String username;
    private String nickname;
    private String avatarUrl;
    private Integer solvedCount;
    private Integer acceptedCount;
    private Integer submitCount;
}
