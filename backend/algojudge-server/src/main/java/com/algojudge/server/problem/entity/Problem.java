package com.algojudge.server.problem.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("problems")
public class Problem {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Integer problemNo;
    private String title;
    private String difficulty;
    private String category;
    private String subcategory;
    private String description;
    private String inputFormat;
    private String outputFormat;
    private String constraints;
    private String expectedComplexity;
    private Integer timeLimitMs;
    private Integer memoryLimitMb;
    private String scoringMode;
    private String checkerType;
    private String checkerSource;
    private String source;
    private String license;
    private String sourceUrl;
    private String status;
    private Long createdBy;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
