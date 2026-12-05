package com.algojudge.judge.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

@Data
@TableName("problem_testcases")
public class ProblemTestcase {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long problemId;
    private String inputPath;
    private String outputPath;
    private Integer score;
    private Integer sortOrder;
}
