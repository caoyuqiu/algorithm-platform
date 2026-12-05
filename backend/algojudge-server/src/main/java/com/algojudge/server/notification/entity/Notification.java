package com.algojudge.server.notification.entity;

import com.baomidou.mybatisplus.annotation.IdType;
import com.baomidou.mybatisplus.annotation.TableId;
import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

/** 站内消息，按接收者 user_id 归档。 */
@Data
@TableName("notifications")
public class Notification {

    @TableId(type = IdType.AUTO)
    private Long id;

    private Long userId;
    private String type;
    private Long actorId;
    private Long postId;
    private Long commentId;
    private Long contestId;
    private String title;
    private String content;
    private String link;
    private Integer isRead;
    private LocalDateTime createdAt;
}
