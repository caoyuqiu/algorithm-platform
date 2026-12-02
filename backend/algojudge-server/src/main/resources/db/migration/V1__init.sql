-- ============================================================
-- algojudge V1：MVP 核心表（11 张）
-- MySQL 8.0+ / utf8mb4_0900_ai_ci / 时间统一 UTC
-- 约定：自增 BIGINT 主键、不建物理外键、状态字段 VARCHAR + CHECK
-- ============================================================

-- ------------------------------------------------------------
-- 1. 用户
-- ------------------------------------------------------------
CREATE TABLE `users` (
  `id`             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `username`       VARCHAR(32)  NOT NULL COMMENT '登录名，唯一',
  `email`          VARCHAR(128) NULL     COMMENT '邮箱，可空但唯一',
  `password_hash`  VARCHAR(255) NOT NULL COMMENT 'BCrypt 哈希',
  `nickname`       VARCHAR(50)  NOT NULL,
  `avatar_url`     VARCHAR(512) NULL,
  `role`           VARCHAR(16)  NOT NULL DEFAULT 'USER' COMMENT 'USER/ADMIN',
  `status`         VARCHAR(16)  NOT NULL DEFAULT 'ACTIVE' COMMENT 'ACTIVE/BANNED',
  `solved_count`   INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '通过题目数冗余',
  `submit_count`   INT UNSIGNED NOT NULL DEFAULT 0 COMMENT '总提交数冗余',
  `accepted_count` INT UNSIGNED NOT NULL DEFAULT 0 COMMENT 'AC 次数冗余',
  `last_login_at`  DATETIME(3)  NULL,
  `created_at`     DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  `updated_at`     DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_users_username` (`username`),
  UNIQUE KEY `uk_users_email` (`email`),
  KEY `idx_users_solved_count` (`solved_count`),
  CONSTRAINT `chk_users_role` CHECK (`role` IN ('USER','ADMIN')),
  CONSTRAINT `chk_users_status` CHECK (`status` IN ('ACTIVE','BANNED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户';

-- ------------------------------------------------------------
-- 2. 题目
-- ------------------------------------------------------------
CREATE TABLE `problems` (
  `id`              BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `problem_no`      INT UNSIGNED NOT NULL COMMENT '对外展示编号，如 1001',
  `title`           VARCHAR(128) NOT NULL,
  `difficulty`      VARCHAR(16)  NOT NULL COMMENT 'EASY/MEDIUM/HARD',
  `description`     LONGTEXT     NOT NULL COMMENT 'Markdown 题面',
  `input_format`    TEXT         NULL,
  `output_format`   TEXT         NULL,
  `constraints`     TEXT         NULL COMMENT '数据范围/提示',
  `time_limit_ms`   INT UNSIGNED NOT NULL DEFAULT 1000,
  `memory_limit_mb` INT UNSIGNED NOT NULL DEFAULT 256,
  `judge_mode`      VARCHAR(16)  NOT NULL DEFAULT 'STANDARD' COMMENT 'STANDARD/SPECIAL',
  `checker_source`  TEXT         NULL COMMENT '特殊判题代码，V1.1',
  `source`          VARCHAR(128) NULL COMMENT '题目来源',
  `status`          VARCHAR(16)  NOT NULL DEFAULT 'DRAFT' COMMENT 'DRAFT/PUBLISHED/ARCHIVED',
  `created_by`      BIGINT UNSIGNED NOT NULL,
  `created_at`      DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  `updated_at`      DATETIME(3)  NOT NULL DEFAULT CURRENT_TIMESTAMP(3) ON UPDATE CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_problems_no` (`problem_no`),
  KEY `idx_problems_status_difficulty` (`status`, `difficulty`),
  KEY `idx_problems_created_at` (`created_at`),
  CONSTRAINT `chk_problems_difficulty` CHECK (`difficulty` IN ('EASY','MEDIUM','HARD')),
  CONSTRAINT `chk_problems_status` CHECK (`status` IN ('DRAFT','PUBLISHED','ARCHIVED')),
  CONSTRAINT `chk_problems_limits` CHECK (`time_limit_ms` BETWEEN 100 AND 10000 AND `memory_limit_mb` BETWEEN 16 AND 1024)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题目';

-- ------------------------------------------------------------
-- 3. 公开样例
-- ------------------------------------------------------------
CREATE TABLE `problem_samples` (
  `id`          BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `problem_id`  BIGINT UNSIGNED NOT NULL,
  `input`       TEXT NOT NULL,
  `output`      TEXT NOT NULL,
  `explanation` TEXT NULL,
  `sort_order`  INT  NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`),
  KEY `idx_samples_problem` (`problem_id`, `sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='公开样例';

-- ------------------------------------------------------------
-- 4. 语言模板
-- ------------------------------------------------------------
CREATE TABLE `problem_code_templates` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `problem_id` BIGINT UNSIGNED NOT NULL,
  `language`   VARCHAR(16) NOT NULL COMMENT 'C/CPP/JAVA/PYTHON',
  `template`   TEXT NOT NULL COMMENT '初始代码，含 main 骨架',
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_template_problem_lang` (`problem_id`, `language`),
  CONSTRAINT `chk_templates_language` CHECK (`language` IN ('C','CPP','JAVA','PYTHON'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='语言模板';

-- ------------------------------------------------------------
-- 5. 隐藏测试用例（仅元数据，内容存私有卷）
-- ------------------------------------------------------------
CREATE TABLE `problem_testcases` (
  `id`           BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `problem_id`   BIGINT UNSIGNED NOT NULL,
  `input_path`   VARCHAR(512) NOT NULL COMMENT '相对存储根路径',
  `output_path`  VARCHAR(512) NOT NULL,
  `input_size`   INT UNSIGNED NOT NULL DEFAULT 0,
  `output_size`  INT UNSIGNED NOT NULL DEFAULT 0,
  `score`        INT UNSIGNED NOT NULL DEFAULT 10,
  `sort_order`   INT UNSIGNED NOT NULL DEFAULT 0,
  `created_at`   DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_testcases_problem` (`problem_id`, `sort_order`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='隐藏测试用例（仅元数据）';

-- ------------------------------------------------------------
-- 6. 标签
-- ------------------------------------------------------------
CREATE TABLE `tags` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `name`       VARCHAR(32) NOT NULL,
  `color`      VARCHAR(16) NULL COMMENT '前端标签色',
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_tags_name` (`name`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='标签';

-- ------------------------------------------------------------
-- 7. 题目-标签
-- ------------------------------------------------------------
CREATE TABLE `problem_tags` (
  `problem_id` BIGINT UNSIGNED NOT NULL,
  `tag_id`     BIGINT UNSIGNED NOT NULL,
  PRIMARY KEY (`problem_id`, `tag_id`),
  KEY `idx_problem_tags_tag` (`tag_id`, `problem_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='题目-标签';

-- ------------------------------------------------------------
-- 8. 提交
-- ------------------------------------------------------------
CREATE TABLE `submissions` (
  `id`             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id`        BIGINT UNSIGNED NOT NULL,
  `problem_id`     BIGINT UNSIGNED NOT NULL,
  `contest_id`     BIGINT UNSIGNED NULL COMMENT '非比赛提交为空',
  `language`       VARCHAR(16) NOT NULL DEFAULT 'JAVA' COMMENT 'C/CPP/JAVA/PYTHON',
  `source_code`    LONGTEXT NOT NULL,
  `status`         VARCHAR(32) NOT NULL DEFAULT 'PENDING'
                   COMMENT 'PENDING/QUEUED/JUDGING/ACCEPTED/WRONG_ANSWER/TIME_LIMIT_EXCEEDED/MEMORY_LIMIT_EXCEEDED/RUNTIME_ERROR/COMPILE_ERROR/OUTPUT_LIMIT_EXCEEDED/SYSTEM_ERROR',
  `score`          INT UNSIGNED NOT NULL DEFAULT 0,
  `time_used_ms`   INT UNSIGNED NULL,
  `memory_used_kb` INT UNSIGNED NULL,
  `compile_message` TEXT NULL,
  `error_message`  TEXT NULL,
  `judge_worker`   VARCHAR(64) NULL,
  `judged_at`      DATETIME(3) NULL,
  `created_at`     DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_submissions_user_time` (`user_id`, `created_at`),
  KEY `idx_submissions_problem_status` (`problem_id`, `status`),
  KEY `idx_submissions_contest_user` (`contest_id`, `user_id`),
  KEY `idx_submissions_status_created` (`status`, `created_at`),
  CONSTRAINT `chk_submissions_language` CHECK (`language` IN ('C','CPP','JAVA','PYTHON')),
  CONSTRAINT `chk_submissions_status` CHECK (`status` IN (
    'PENDING','QUEUED','JUDGING','ACCEPTED','WRONG_ANSWER','TIME_LIMIT_EXCEEDED',
    'MEMORY_LIMIT_EXCEEDED','RUNTIME_ERROR','COMPILE_ERROR','OUTPUT_LIMIT_EXCEEDED','SYSTEM_ERROR'
  ))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='提交';

-- ------------------------------------------------------------
-- 9. 逐用例判题结果
-- ------------------------------------------------------------
CREATE TABLE `submission_case_results` (
  `id`             BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `submission_id`  BIGINT UNSIGNED NOT NULL,
  `testcase_id`    BIGINT UNSIGNED NOT NULL,
  `status`         VARCHAR(32) NOT NULL,
  `time_used_ms`   INT UNSIGNED NULL,
  `memory_used_kb` INT UNSIGNED NULL,
  `message`        VARCHAR(512) NULL COMMENT '截断后的错误摘要，不含用例内容',
  `created_at`     DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  KEY `idx_case_results_submission` (`submission_id`, `id`),
  CONSTRAINT `chk_case_results_status` CHECK (`status` IN (
    'PENDING','QUEUED','JUDGING','ACCEPTED','WRONG_ANSWER','TIME_LIMIT_EXCEEDED',
    'MEMORY_LIMIT_EXCEEDED','RUNTIME_ERROR','COMPILE_ERROR','OUTPUT_LIMIT_EXCEEDED','SYSTEM_ERROR'
  ))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='逐用例结果';

-- ------------------------------------------------------------
-- 10. 用户-题目状态
-- ------------------------------------------------------------
CREATE TABLE `user_problem_status` (
  `id`                BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id`           BIGINT UNSIGNED NOT NULL,
  `problem_id`        BIGINT UNSIGNED NOT NULL,
  `status`            VARCHAR(16) NOT NULL DEFAULT 'ATTEMPTED' COMMENT 'ATTEMPTED/SOLVED',
  `first_solved_at`   DATETIME(3) NULL,
  `last_submitted_at` DATETIME(3) NOT NULL,
  `best_time_ms`      INT UNSIGNED NULL,
  `best_memory_kb`    INT UNSIGNED NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_ups_user_problem` (`user_id`, `problem_id`),
  KEY `idx_ups_user_status` (`user_id`, `status`),
  CONSTRAINT `chk_ups_status` CHECK (`status` IN ('ATTEMPTED','SOLVED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='用户题目状态';

-- ------------------------------------------------------------
-- 11. 收藏
-- ------------------------------------------------------------
CREATE TABLE `favorites` (
  `id`         BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  `user_id`    BIGINT UNSIGNED NOT NULL,
  `problem_id` BIGINT UNSIGNED NOT NULL,
  `created_at` DATETIME(3) NOT NULL DEFAULT CURRENT_TIMESTAMP(3),
  PRIMARY KEY (`id`),
  UNIQUE KEY `uk_favorites_user_problem` (`user_id`, `problem_id`),
  KEY `idx_favorites_problem` (`problem_id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci COMMENT='收藏';
