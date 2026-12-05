package com.algojudge.server.problem.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

@Data
@TableName("problem_samples")
public class ProblemSample {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long problemId;
    private String input;
    private String output;
    private String explanation;
    private Integer sortOrder;
}
