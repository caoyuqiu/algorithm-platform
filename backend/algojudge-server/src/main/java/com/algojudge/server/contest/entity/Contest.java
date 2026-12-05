package com.algojudge.server.contest.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 比赛主表。status 只表示是否发布，前端展示的进行状态由时间计算。 */
@Data
@TableName("contests")
public class Contest {

    @TableId(type = IdType.AUTO)
    private Long id;

    private String title;
    private String description;
    private String ruleType;
    private LocalDateTime startAt;
    private LocalDateTime endAt;
    private String status;
    private Integer registeredCount;
    private Long createdBy;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
