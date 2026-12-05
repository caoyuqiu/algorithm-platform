-- ============================================================
-- V9：个人中心 - 收藏题目
-- ============================================================

CREATE TABLE `user_favorites` (
  `user_id`    BIGINT UNSIGNED NOT NULL,
  `problem_id` BIGINT UNSIGNED NOT NULL,
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`user_id`, `problem_id`),
  KEY `idx_favorites_problem` (`problem_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户收藏的题目';
