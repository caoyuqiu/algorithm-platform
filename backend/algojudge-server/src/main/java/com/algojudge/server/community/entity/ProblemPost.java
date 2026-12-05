package com.algojudge.server.community.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 题目下的题解或讨论，两者共用一张表靠 type 区分。 */
@Data
@TableName("problem_posts")
public class ProblemPost {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long problemId;
    private Long userId;
    private String type;
    private String title;
    private String content;
    private String language;
    private Integer viewCount;
    private Integer likeCount;
    private Integer dislikeCount;
    private Integer commentCount;
    private Integer pinned;
    private Integer featured;
    private String status;
    private LocalDateTime createdAt;
    private LocalDateTime updatedAt;
}
