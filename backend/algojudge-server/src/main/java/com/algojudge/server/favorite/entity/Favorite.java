package com.algojudge.server.favorite.entity;

import com.baomidou.mybatisplus.annotation.TableName;
import lombok.Data;

import java.time.LocalDateTime;

@Data
@TableName("user_favorites")
public class Favorite {

    private Long userId;
    private Long problemId;
    private LocalDateTime createdAt;
}
