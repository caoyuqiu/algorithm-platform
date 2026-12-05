package com.algojudge.server.contest.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 比赛报名记录。 */
@Data
@TableName("contest_registrations")
public class ContestRegistration {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long contestId;
    private Long userId;
    private LocalDateTime createdAt;
}
