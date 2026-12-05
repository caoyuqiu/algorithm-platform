package com.algojudge.server.contest.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 比赛与题目的关联，label 为赛内题号。 */
@Data
@TableName("contest_problems")
public class ContestProblem {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long contestId;
    private Long problemId;
    private String label;
    private Integer sortOrder;
    private LocalDateTime createdAt;
}
