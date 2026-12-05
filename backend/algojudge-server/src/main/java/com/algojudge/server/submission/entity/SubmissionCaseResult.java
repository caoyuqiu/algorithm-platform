package com.algojudge.server.submission.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("submission_case_results")
public class SubmissionCaseResult {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long submissionId;
    private Long testcaseId;
    private Integer caseNo;
    private String status;
    private Integer score;
    private Integer timeUsedMs;
    private Integer memoryUsedKb;
    private String message;
    private LocalDateTime createdAt;
}
