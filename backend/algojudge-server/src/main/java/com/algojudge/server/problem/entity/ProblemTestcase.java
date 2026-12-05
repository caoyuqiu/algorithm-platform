package com.algojudge.server.problem.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("problem_testcases")
public class ProblemTestcase {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long problemId;
    private String inputPath;
    private String outputPath;
    private Integer inputSize;
    private Integer outputSize;
    private Integer score;
    private Integer sortOrder;
    private LocalDateTime createdAt;
}
