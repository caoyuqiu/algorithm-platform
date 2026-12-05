package com.algojudge.server.submission.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("submissions")
public class Submission {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;
    private Long problemId;
    private Long contestId;
    private String language;
    private String sourceCode;
    private String status;
    private Integer score;
    private Integer timeUsedMs;
    private Integer memoryUsedKb;
    private String compileMessage;
    private String errorMessage;
    private String judgeWorker;
    private LocalDateTime judgedAt;
    private LocalDateTime createdAt;
}
