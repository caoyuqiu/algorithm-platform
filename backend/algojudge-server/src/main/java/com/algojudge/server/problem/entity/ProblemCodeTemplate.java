package com.algojudge.server.problem.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("problem_code_templates")
public class ProblemCodeTemplate {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long problemId;
    private String language;
    private String template;
    private LocalDateTime createdAt;
}
