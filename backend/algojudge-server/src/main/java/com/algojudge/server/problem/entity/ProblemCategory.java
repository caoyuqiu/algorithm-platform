package com.algojudge.server.problem.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 题目分类，两级结构：parentId 为空表示一级分类。 */
@Data
@TableName("problem_categories")
public class ProblemCategory {

    @TableId(type = IdType.INPUT)
    private Long id;

    private String name;
    private Long parentId;
    private Integer sortOrder;
    private LocalDateTime createdAt;
}
