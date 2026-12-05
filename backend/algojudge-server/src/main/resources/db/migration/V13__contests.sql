-- ============================================================
-- V13：比赛模块 - 比赛 / 赛题 / 报名
-- 赛制：ACM 罚时制，榜单实时计算（submissions.contest_id 已存在）
-- 约定：自增 BIGINT 主键、不建物理外键、状态字段 VARCHAR + CHECK
-- ============================================================

CREATE TABLE `contests` (
  `id`               BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `title`            VARCHAR(120) NOT NULL,
  `description`      TEXT NULL COMMENT '比赛说明（Markdown）',
  `rule_type`        VARCHAR(16)  NOT NULL DEFAULT 'ACM' COMMENT 'ACM（罚时制）',
  `start_at`         DATETIME(3)  NOT NULL COMMENT '比赛开始时间（本地时间）',
  `end_at`           DATETIME(3)  NOT NULL COMMENT '比赛结束时间（本地时间）',
  `status`           VARCHAR(16)  NOT NULL DEFAULT 'DRAFT' COMMENT 'DRAFT/PUBLISHED',
  `registered_count` INT UNSIGNED NOT NULL DEFAULT 0,
  `created_by`       BIGINT UNSIGNED NOT NULL,
  `created_at`       DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  `updated_at`       DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_contests_status_start` (`status`, `start_at`),
  KEY `idx_contests_start` (`start_at`),
  CONSTRAINT `chk_contests_status` CHECK (`status` IN ('DRAFT','PUBLISHED')),
  CONSTRAINT `chk_contests_rule` CHECK (`rule_type` IN ('ACM')),
  CONSTRAINT `chk_contests_time` CHECK (`end_at` > `start_at`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='比赛';

CREATE TABLE `contest_problems` (
  `id`          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `contest_id`  BIGINT UNSIGNED NOT NULL,
  `problem_id`  BIGINT UNSIGNED NOT NULL,
  `label`       VARCHAR(8) NOT NULL COMMENT '赛内题号 A/B/C',
  `sort_order`  INT NOT NULL DEFAULT 0,
  `created_at`  DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_contest_problems_problem` (`contest_id`, `problem_id`),
  UNIQUE KEY `uk_contest_problems_label` (`contest_id`, `label`),
  KEY `idx_contest_problems_problem` (`problem_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='比赛题目';

CREATE TABLE `contest_registrations` (
  `id`          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `contest_id`  BIGINT UNSIGNED NOT NULL,
  `user_id`     BIGINT UNSIGNED NOT NULL,
  `created_at`  DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_contest_registrations` (`contest_id`, `user_id`),
  KEY `idx_contest_registrations_user` (`user_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='比赛报名';
