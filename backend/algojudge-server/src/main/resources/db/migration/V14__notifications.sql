-- ============================================================
-- V14：站内消息通知
-- 回复、点赞、比赛公告等事件写入 notifications，接收者在消息中心查看
-- 约定：自增 BIGINT 主键、不建物理外键、状态字段 VARCHAR + CHECK
-- ============================================================

CREATE TABLE `notifications` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id`    BIGINT UNSIGNED NOT NULL COMMENT '接收者',
  `type`       VARCHAR(24) NOT NULL COMMENT 'REPLY/POST_LIKE/COMMENT_LIKE/CONTEST/SYSTEM',
  `actor_id`   BIGINT UNSIGNED NULL COMMENT '触发者，系统通知为空',
  `post_id`    BIGINT UNSIGNED NULL COMMENT '关联题解/讨论',
  `comment_id` BIGINT UNSIGNED NULL COMMENT '关联评论',
  `contest_id` BIGINT UNSIGNED NULL COMMENT '关联比赛',
  `title`      VARCHAR(160) NOT NULL,
  `content`    VARCHAR(500) NOT NULL DEFAULT '',
  `link`       VARCHAR(255) NULL COMMENT '前端跳转地址',
  `is_read`    TINYINT(1) NOT NULL DEFAULT 0,
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_notifications_user_read` (`user_id`, `is_read`, `created_at`),
  KEY `idx_notifications_user_time` (`user_id`, `created_at`),
  KEY `idx_notifications_contest` (`contest_id`, `type`),
  CONSTRAINT `chk_notifications_type` CHECK (`type` IN ('REPLY','POST_LIKE','COMMENT_LIKE','CONTEST','SYSTEM'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='站内消息通知';
