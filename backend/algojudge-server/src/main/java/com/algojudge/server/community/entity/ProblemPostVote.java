package com.algojudge.server.community.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 用户对题解/讨论的投票，value=1 赞、-1 踩。 */
@Data
@TableName("problem_post_votes")
public class ProblemPostVote {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long postId;
    private Long userId;
    private Integer value;
    private LocalDateTime createdAt;
}
