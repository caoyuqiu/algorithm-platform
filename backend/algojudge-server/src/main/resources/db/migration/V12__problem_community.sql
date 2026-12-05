-- ============================================================
-- V12：题目社区 - 题解 / 讨论 / 评论 / 投票
-- 约定：自增 BIGINT 主键、不建物理外键、状态字段 VARCHAR + CHECK
-- ============================================================

CREATE TABLE `problem_posts` (
  `id`            BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `problem_id`    BIGINT UNSIGNED NOT NULL,
  `user_id`       BIGINT UNSIGNED NOT NULL,
  `type`          VARCHAR(16)  NOT NULL COMMENT 'SOLUTION/DISCUSSION',
  `title`         VARCHAR(120) NOT NULL,
  `content`       MEDIUMTEXT   NOT NULL COMMENT 'Markdown 正文',
  `language`      VARCHAR(16)  NULL     COMMENT '题解涉及的语言',
  `view_count`    INT UNSIGNED NOT NULL DEFAULT 0,
  `like_count`    INT UNSIGNED NOT NULL DEFAULT 0,
  `dislike_count` INT UNSIGNED NOT NULL DEFAULT 0,
  `comment_count` INT UNSIGNED NOT NULL DEFAULT 0,
  `pinned`        TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '管理员置顶',
  `featured`      TINYINT(1)   NOT NULL DEFAULT 0 COMMENT '管理员加精',
  `status`        VARCHAR(16)  NOT NULL DEFAULT 'PUBLISHED' COMMENT 'PUBLISHED/HIDDEN',
  `created_at`    DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  `updated_at`    DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_posts_problem` (`problem_id`, `type`, `status`, `pinned`, `created_at`),
  KEY `idx_posts_user` (`user_id`),
  CONSTRAINT `chk_posts_type` CHECK (`type` IN ('SOLUTION','DISCUSSION')),
  CONSTRAINT `chk_posts_status` CHECK (`status` IN ('PUBLISHED','HIDDEN'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题目题解与讨论';

CREATE TABLE `problem_post_votes` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `post_id`    BIGINT UNSIGNED NOT NULL,
  `user_id`    BIGINT UNSIGNED NOT NULL,
  `value`      TINYINT NOT NULL COMMENT '1 赞 / -1 踩',
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_post_votes` (`post_id`, `user_id`),
  KEY `idx_post_votes_user` (`user_id`),
  CONSTRAINT `chk_post_votes_value` CHECK (`value` IN (1, -1))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题解/讨论投票';

CREATE TABLE `problem_comments` (
  `id`               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `post_id`          BIGINT UNSIGNED NOT NULL,
  `user_id`          BIGINT UNSIGNED NOT NULL,
  `parent_id`        BIGINT UNSIGNED NULL COMMENT '顶级评论为 NULL，回复统一挂到顶级评论',
  `reply_to_user_id` BIGINT UNSIGNED NULL COMMENT '回复对象，用于展示“回复 @某人”',
  `content`          TEXT NOT NULL,
  `like_count`       INT UNSIGNED NOT NULL DEFAULT 0,
  `status`           VARCHAR(16) NOT NULL DEFAULT 'PUBLISHED' COMMENT 'PUBLISHED/HIDDEN',
  `created_at`       DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_comments_post` (`post_id`, `status`, `parent_id`, `created_at`),
  KEY `idx_comments_user` (`user_id`),
  CONSTRAINT `chk_comments_status` CHECK (`status` IN ('PUBLISHED','HIDDEN'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题解/讨论评论与回复';

CREATE TABLE `problem_comment_votes` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `comment_id` BIGINT UNSIGNED NOT NULL,
  `user_id`    BIGINT UNSIGNED NOT NULL,
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_comment_votes` (`comment_id`, `user_id`),
  KEY `idx_comment_votes_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='评论点赞';
